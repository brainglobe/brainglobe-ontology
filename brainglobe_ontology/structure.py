"""A single structure of a brain atlas terminology."""

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Structure:
    """One row of a terminology.

    Attributes
    ----------
    id : int
        Value of the structure in annotation volumes. The primary key.
    identifier : str
        Identifier in the source terminology, such as ``"997"`` (BrainGlobe)
        or ``"DMBA:15564"`` (atlas-assets).
    acronym : str
        Short name, from the ``abbreviation`` column. Not always unique.
    name : str
        Full name. Not always unique.
    rgb_triplet : tuple of int
        Red, green and blue, each from 0 to 255.
    parent_structure_id : int or None
        Id of the parent, or None for a structure without one.
    structure_id_path : tuple of int
        Ids from the root to this structure, both included.
    """

    id: int
    identifier: str
    acronym: str
    name: str
    rgb_triplet: tuple[int, int, int]
    parent_structure_id: int | None
    structure_id_path: tuple[int, ...]
