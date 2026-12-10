"""Tests for `Structure`."""

from dataclasses import FrozenInstanceError

import pytest

from brainglobe_ontology import Structure


def test_structure_is_immutable():
    """Test that fields cannot be reassigned."""
    root = Structure(
        id=997,
        identifier="997",
        acronym="root",
        name="root",
        rgb_triplet=(255, 255, 255),
        parent_structure_id=None,
        structure_id_path=(997,),
    )

    with pytest.raises(FrozenInstanceError):
        root.id = 1
