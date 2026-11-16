from __future__ import annotations
import warnings
from collections import deque
from pathlib import Path
from typing import List, Literal, Optional, TypeVar, Union, overload
import dask.array as da
import ngff_zarr as nz
import numpy as np
import numpy.typing as npt
import pandas as pd
import s3fs
import zarr
from brainglobe_space import AnatomicalSpace
from brainglobe_atlasapi import descriptors
from brainglobe_atlasapi.descriptors import V3_ANNOTATION_MAP_NAME, V3_ANNOTATION_NAME, V3_MESHES_DIRECTORY, V3_TEMPLATE_NAME, V3_TERMINOLOGY_NAME
from brainglobe_atlasapi.manifest import normalize_manifest
from brainglobe_atlasapi.structure_class import StructuresDict
from brainglobe_atlasapi.utils import load_structures_from_csv, read_json


AtlasArray = TypeVar(
    "AtlasArray", bound=Union[npt.NDArray[np.integer], da.Array]
)


class Atlas:
    @overload
    def __init__(
        self: Atlas[npt.NDArray[np.integer]],
        path: Union[str, Path],
        dask: Literal[False] = False,
        resolution: Optional[float] = None,
        remote: str = descriptors.DEFAULT_REMOTE,
    ) -> None: ...

    @overload
    def __init__(
        self: Atlas[da.Array],
        path: Union[str, Path],
        dask: Literal[True] = True,
        resolution: Optional[float] = None,
        remote: str = descriptors.DEFAULT_REMOTE,
    ) -> None: ...

    @overload
    def __init__(
        self: Atlas[AtlasArray],
        path: Union[str, Path],
        dask: bool = False,
        resolution: Optional[float] = None,
        remote: str = descriptors.DEFAULT_REMOTE,
    ) -> None: ...

    def __init__(
        self,
        path: Union[str, Path],
        dask: bool = False,
        resolution: Optional[float] = None,
        remote: str = descriptors.DEFAULT_REMOTE,
    ):
        self.dask = dask
        self._template_pyramid_level = 0
        self._annotation_pyramid_level = 0
        self.fs = s3fs.S3FileSystem(anon=True)
        self._remote = remote

        atlas_path = Path(path)
        self.root_dir = atlas_path.parents[3]
        self.metadata = normalize_manifest(
            read_json(atlas_path), resolution, self.root_dir
        )
        if self.orientation != descriptors.ATLAS_ORIENTATION:
            warnings.warn(
                f"{self.metadata['name']} is stored in '{self.orientation}' "
                "orientation, not BrainGlobe's standard "
                f"'{descriptors.ATLAS_ORIENTATION}'. It is returned as "
                "stored; use brainglobe_space.AnatomicalSpace to map between "
                "orientations."
            )
        structures_path = (
            self.root_dir
            / self.metadata["terminology"]["location"][1:]
            / V3_TERMINOLOGY_NAME
        )
        structures_list = load_structures_from_csv(structures_path)
        meshes_path = (
            self.root_dir
            / self.metadata["annotation_set"]["location"][1:]
            / V3_MESHES_DIRECTORY
        )

        template_location = self.metadata["annotation_set"]["template"][
            "location"
        ][1:]
        template_path = self.root_dir / template_location / V3_TEMPLATE_NAME

        multiscale = nz.from_ngff_zarr(template_path)
        self._template_pyramid_level = _determine_pyramid_level(
            multiscale, self.resolution
        )
        annotation_location = self.metadata["annotation_set"]["location"][1:]
        annotation_path = (
            self.root_dir / annotation_location / V3_ANNOTATION_NAME
        )
        multiscale = nz.from_ngff_zarr(annotation_path)
        self._annotation_pyramid_level = _determine_pyramid_level(
            multiscale, self.resolution
        )

        self._annotation_mapping = None
        self._annotation_masks_pyramid_level = None
        masks_path = self._annotation_masks_path
        if masks_path.exists():
            masks_multiscale = nz.from_ngff_zarr(masks_path)
            self._annotation_masks_pyramid_level = _determine_pyramid_level(
                masks_multiscale, self.resolution
            )
            root = zarr.open_group(str(masks_path), mode="r")
            raw_mapping = root[V3_ANNOTATION_MAP_NAME][:]

            self._annotation_mapping = {
                int(annotation_id): array_ind
                for array_ind, annotation_id in enumerate(raw_mapping)
            }

        # keep to generate tree and dataframe views when necessary
        self.structures_list = structures_list

        # Add entry for file paths:
        for struct in structures_list:
            struct["mesh_filename"] = meshes_path / f"{struct['id']}"

        self.structures = StructuresDict(
            structures_list,
            remote=self._remote,
            dequantize_meshes=self.metadata.get("format") == "atlas-assets",
        )

        # Instantiate SpaceConvention object describing the current atlas:
        self.space = AnatomicalSpace(
            origin=self.orientation,
            shape=self.shape,
            resolution=self.resolution,
        )

        try:
            additional_references = self.metadata.get(
                "additional_references", []
            )
            self.additional_references = AdditionalRefDict(
                references_list=additional_references,
                data_path=self.root_dir,
                resolution=self.resolution,
                remote=self._remote,
            )
        except KeyError:
            warnings.warn(
                "This atlas seems to be outdated as no "
                "additional_references list "
                "is found in metadata!"
            )

        self._annotation = None
        self._template = None
        self._hemispheres = None
        self._lookup = None

    @property
    def resolution(self):
        """Make resolution more accessible from class."""
        return tuple(self.metadata["resolution"])

    @property
    def orientation(self):
        """Origin of the atlas axes, in brainglobe-space letters."""
        return self.metadata["orientation"]

    @property
    def shape(self):
        """Make shape more accessible from class."""
        return tuple(self.metadata["shape"])

    @property
    def shape_um(self):
        """Make shape more accessible from class."""
        return tuple([s * r for s, r in zip(self.shape, self.resolution)])

    @property
    def hierarchy(self):
        """Returns a Treelib.tree object with structures hierarchy."""
        return self.structures.tree

    @property
    def lookup_df(self):
        """Returns a dataframe with id, acronym and name for each structure."""
        if self._lookup is None:
            self._lookup = pd.DataFrame(
                dict(
                    acronym=[r["acronym"] for r in self.structures_list],
                    id=[r["id"] for r in self.structures_list],
                    name=[r["name"] for r in self.structures_list],
                )
            )
        return self._lookup

    def _get_from_structure(self, structure, key):
        """Provide internal interface to the structure dict. It supports
        querying with a single structure id or a list of ids.

        Parameters
        ----------
        structure : int or str or list
            Valid id or acronym, or list if ids or acronyms.
        key : str
            Key for the Structure dictionary (eg "name" or "rgb_triplet").

        Returns
        -------
        value or list of values
            If structure is a list, returns list.

        """
        if isinstance(structure, list) or isinstance(structure, tuple):
            return [self._get_from_structure(s, key) for s in structure]
        else:
            return self.structures[structure][key]

    def get_structure_ancestors(self, structure: Union[str, int]) -> List[str]:
        """Return a list of acronyms for all ancestors of a given structure.

        Parameters
        ----------
        structure : str or int
            Structure id or acronym

        Returns
        -------
        list
            List of descendants acronyms

        """
        ancestors_id = self._get_from_structure(
            structure, "structure_id_path"
        )[:-1]

        return self._get_from_structure(ancestors_id, "acronym")

    def get_structure_descendants(
        self, structure: Union[str, int]
    ) -> List[str]:
        """Return a list of acronyms for all descendants of a given structure.

        Parameters
        ----------
        structure : str or int
            Structure id or acronym

        Returns
        -------
        list
            List of descendants acronyms

        """
        structure = self._get_from_structure(structure, "acronym")

        # For all structures check if given structure is ancestor
        descendants = []
        for struc in self.structures.keys():
            if structure in self.get_structure_ancestors(struc):
                descendants.append(self._get_from_structure(struc, "acronym"))

        return descendants

    def get_structures_at_hierarchy_level(
        self, structure, hierarchy_level=None, as_acronym=False
    ):
        """
        Get structures at a specific hierarchy level within the subgraph
        of nodes connected to the given structure.

        For a given brain structure, this method finds all leaf nodes
        (terminal structures with no children) in its subtree, then extracts
        the structures at the specified hierarchy level from their paths.

        Parameters
        ----------
        structure : str or int
            Structure ID or acronym to query.
        hierarchy_level : int or None, optional
            The hierarchy level to extract (0-indexed, where 0 is root).
            If None, returns all structures in the paths to all leaves
            in anatomical order (breadth-first traversal).
        as_acronym : bool, optional
            If True, return acronyms instead of IDs. Default is False.

        Returns
        -------
        list
            List of structure IDs (if as_acronym=False) or acronyms
            (if as_acronym=True) at the specified hierarchy level.

        Raises
        ------
        ValueError
            If hierarchy_level is not an integer or None.
            If the structure has no descendants at the specified level.

        Examples
        --------
        >>> atlas = BrainGlobeAtlas("allen_mouse_25um")
        >>> # Get all level-3 structures under cortex
        >>> ids = atlas.get_structures_at_hierarchy_level("CTX", 3)
        >>> # Get as acronyms instead
        >>> acronyms = atlas.get_structures_at_hierarchy_level(
        ...     "CTX", 3, as_acronym=True
        ... )
        """
        # Type validation
        if not (
            hierarchy_level is None
            or (
                isinstance(hierarchy_level, int)
                and not isinstance(hierarchy_level, bool)
            )
        ):
            raise ValueError(
                f"hierarchy_level must be an int or None, "
                f"got {type(hierarchy_level).__name__}"
            )

        # Validate non-negative hierarchy level
        if hierarchy_level is not None and hierarchy_level < 0:
            raise ValueError("hierarchy_level must be non-negative")

        # Validate structure exists
        try:
            input_id = self.structures[structure]["id"]
        except KeyError:
            raise KeyError(f"Structure '{structure}' not found in atlas")

        if hierarchy_level is None:
            # Return all ancestors + descendants in anatomical (BFS) order

            # Start with ancestors (already ordered root → input_id)
            ancestor_path = self.structures[input_id]["structure_id_path"]
            result = list(ancestor_path)
            seen = set(ancestor_path)

            # BFS through descendants
            queue = deque([input_id])
            while queue:
                current_id = queue.popleft()
                children = self.structures.tree.children(current_id)
                for child in children:
                    child_id = child.identifier
                    if child_id not in seen:
                        result.append(child_id)
                        seen.add(child_id)
                        queue.append(child_id)
        else:
            # Get structures at specific hierarchy level
            # Get all leaf nodes (terminal descendants) of this structure
            input_id_leaves = self.structures.tree.leaves(input_id)

            # If input_id is itself a leaf, use it as its own leaf
            if not input_id_leaves:
                input_id_leaves = [self.structures.tree.get_node(input_id)]

            try:
                result = list(
                    set(
                        self.structures[leaf.identifier]["structure_id_path"][
                            hierarchy_level
                        ]
                        for leaf in input_id_leaves
                    )
                )
            except IndexError:
                raise ValueError(
                    f"Structure {self.structures[structure]['acronym']} "
                    f"has no descendants at hierarchy level {hierarchy_level}"
                )

        if as_acronym:
            return [self.structures[sid]["acronym"] for sid in result]
        return result
