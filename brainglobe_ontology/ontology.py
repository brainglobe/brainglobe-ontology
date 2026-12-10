"""The structures of a brain atlas terminology and their hierarchy.

This is a skeleton for API review: signatures and docstrings describe the
intended behaviour, and bodies are stubs. ``TODO(review)`` marks a question
for reviewers.
"""

from __future__ import annotations

from collections.abc import Iterable, Iterator
from os import PathLike
from typing import TYPE_CHECKING, Any, Self, TextIO

from brainglobe_ontology.structure import Structure

if TYPE_CHECKING:
    import pandas as pd


class Ontology:
    """A hierarchy of brain structures.

    Wherever a method takes a ``structure``, pass its id (int) or its exact,
    case-sensitive acronym (str). An unknown structure raises ``KeyError``.

    Parameters
    ----------
    structures : iterable of Structure
        The structures, in the order they should be kept. Those with no path
        to the root are left out of the hierarchy with a warning.
    """

    # TODO(review): should loading warn when an acronym is repeated?
    # StructuresDict silently keeps the last one.
    def __init__(self, structures: Iterable[Structure]) -> None:
        pass

    # --- Loading ---

    # TODO(review): add `from_url`, a single download with no caching?
    @classmethod
    def from_csv(cls, source: str | PathLike[str] | TextIO) -> Self:
        """Load a ``terminology.csv``, from a path or an open text file.

        Raises
        ------
        KeyError
            If a path or parent refers to an identifier that has no row.
        """
        raise NotImplementedError

    # --- Lookup ---

    # TODO(review): StructuresDict also accepts an id as a string ("997").
    # Here a string is always an acronym.
    def __getitem__(self, structure: int | str) -> Structure:
        """Return a structure by id or exact acronym."""
        raise NotImplementedError

    def __contains__(self, structure: object) -> bool:
        """Return whether an id or exact acronym is in the ontology."""
        raise NotImplementedError

    # TODO(review): iterate over structures, or over ids as StructuresDict
    # does?
    def __iter__(self) -> Iterator[Structure]:
        """Iterate over the structures, in their original order."""
        raise NotImplementedError

    def __len__(self) -> int:
        """Return the number of structures."""
        raise NotImplementedError

    def find(self, text: str) -> list[Structure]:
        """Return every structure whose acronym or name is ``text``.

        Case is ignored, which often makes acronyms ambiguous, so the result
        is a list. It is empty if nothing matches.
        """
        raise NotImplementedError

    # --- Hierarchy ---

    @property
    def root(self) -> Structure:
        """The structure at the top of the hierarchy."""
        raise NotImplementedError

    def parent(self, structure: int | str) -> Structure | None:
        """Return the parent of a structure, or None for the root."""
        raise NotImplementedError

    def children(self, structure: int | str) -> list[Structure]:
        """Return the direct children of a structure."""
        raise NotImplementedError

    def ancestors(self, structure: int | str) -> list[Structure]:
        """Return the ancestors of a structure, root first.

        The structure itself is not included.
        """
        raise NotImplementedError

    def descendants(self, structure: int | str) -> list[Structure]:
        """Return all descendants of a structure, in pre-order.

        The structure itself is not included.
        """
        raise NotImplementedError

    # TODO(review): atlasapi raises if any branch ends above `level`, so
    # ("root", 3) fails for the Allen mouse terminology. Keep that, or skip
    # the short branches and raise only when none reaches `level`?
    def at_level(self, structure: int | str, level: int) -> list[Structure]:
        """Return the structures at a level, on the paths through a structure.

        Levels count from the root of the ontology, which is 0. A level above
        ``structure`` therefore gives one of its ancestors.

        Raises
        ------
        ValueError
            If ``level`` is negative or too deep.
        """
        raise NotImplementedError

    # --- Derived ontologies ---

    # TODO(review): should `structure_id_path` and `parent_structure_id` be
    # rewritten to start at the new root, or keep their original values?
    def subtree(self, structure: int | str) -> Self:
        """Return a new ontology with this structure as its root."""
        raise NotImplementedError

    def restrict(self, values: Iterable[int]) -> Self:
        """Return a new ontology limited to the given annotation values.

        A structure is kept if it, or any of its descendants, has its id in
        ``values``.
        """
        raise NotImplementedError

    # --- Output ---

    def tree(
        self,
        structure: int | str | None = None,
        max_depth: int | None = None,
    ) -> str:
        """Return the hierarchy as printable text.

        Parameters
        ----------
        structure : int or str, optional
            Where to start. Defaults to the root.
        max_depth : int, optional
            Number of levels to show below ``structure``. Defaults to all.
        """
        raise NotImplementedError

    def to_records(self) -> list[dict[str, Any]]:
        """Return the list of dicts that atlasapi builds from a terminology.

        The keys are ``id``, ``parent_structure_id``, ``annotation_value``,
        ``name``, ``acronym``, ``rgb_triplet`` and ``structure_id_path``.
        """
        raise NotImplementedError

    def to_dataframe(self) -> pd.DataFrame:
        """Return a dataframe with one row per structure.

        Needs the ``pandas`` extra. pandas must be imported here, not at the
        top of the module.
        """
        raise NotImplementedError

    # TODO(review): are these two exports wanted in 0.1?
    def write_slicer_color_table(self, path: str | PathLike[str]) -> None:
        """Write a 3D Slicer colour table."""
        raise NotImplementedError

    def write_itksnap_labels(self, path: str | PathLike[str]) -> None:
        """Write an ITK-SNAP label description file."""
        raise NotImplementedError
