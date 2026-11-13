import contextlib
import warnings
from io import StringIO
import pandas as pd
import pytest
from brainglobe_atlasapi import core


def test_initialization(atlas):
    """Test Atlas class initialization."""
    assert atlas.metadata["name"] == "example_mouse"
    assert (
        atlas.metadata["citation"]
        == "Wang et al 2020, https://doi.org/10.1016/j.cell.2020.04.007"
    )
    assert atlas.metadata["atlas_link"] == "http://www.brain-map.org"
    assert atlas.metadata["species"] == "Mus musculus"
    assert atlas.metadata["symmetric"] is True
    assert atlas.metadata["resolution"] == [100.0, 100.0, 100.0]
    assert atlas.metadata["orientation"] == "asr"
    assert atlas.metadata["shape"] == [132, 80, 114]
    assert atlas.metadata["additional_references"] == []

    assert atlas.orientation == "asr"
    assert atlas.shape == (132, 80, 114)
    assert atlas.resolution == (100.0, 100.0, 100.0)
    assert atlas.shape_um == (13200.0, 8000.0, 11400.0)


def test_structures(atlas):
    """Test the structures dictionary and retrieval methods.

    Parameters
    ----------
    atlas : brainglobe_atlasapi.core.Atlas
        The atlas fixture.
    """
    assert {s["acronym"]: k for k, s in atlas.structures.items()} == {
        "root": 997,
        "grey": 8,
        "CH": 567,
        "CTX": 688,
        "CTXpl": 695,
        "Isocortex": 315,
        "FRP": 184,
        "FRP1": 68,
    }
    assert atlas._get_from_structure([997, 8, 567], "acronym") == [
        "root",
        "grey",
        "CH",
    ]


def test_lookup_df(atlas):
    """Test the lookup DataFrame property.

    Parameters
    ----------
    atlas : brainglobe_atlasapi.core.Atlas
        The atlas fixture.
    """
    df_lookup = atlas.lookup_df
    df = pd.DataFrame(
        dict(
            acronym=[
                "root",
                "grey",
                "CH",
                "CTX",
                "CTXpl",
                "Isocortex",
                "FRP",
                "FRP1",
            ],
            id=[997, 8, 567, 688, 695, 315, 184, 68],
            name=[
                "root",
                "Basic cell groups and regions",
                "Cerebrum",
                "Cerebral cortex",
                "Cortical plate",
                "Isocortex",
                "Frontal pole, cerebral cortex",
                "Frontal pole, layer 1",
            ],
        )
    )

    assert all(df_lookup == df)


def test_hierarchy(atlas):
    """Test the hierarchy property and its string representation.

    Parameters
    ----------
    atlas : brainglobe_atlasapi.core.Atlas
        The atlas fixture.
    """
    hier = atlas.hierarchy
    temp_stdout = StringIO()
    with contextlib.redirect_stdout(temp_stdout):
        print(hier)
    output = temp_stdout.getvalue().strip()
    assert output == (
        "root (997)\n└── grey (8)\n    └── CH (567)\n        "
        "└── CTX (688)\n            └── CTXpl (695)\n                "
        "└── Isocortex (315)\n                    └── FRP (184)\n"
        "                        └── FRP1 (68)"
    )

    assert {k: v.tag for k, v in hier.nodes.items()} == {
        997: "root (997)",
        8: "grey (8)",
        567: "CH (567)",
        688: "CTX (688)",
        695: "CTXpl (695)",
        315: "Isocortex (315)",
        184: "FRP (184)",
        68: "FRP1 (68)",
    }


def test_descendants(atlas):
    """Test retrieving ancestors and descendants of a structure.

    Parameters
    ----------
    atlas : brainglobe_atlasapi.core.Atlas
        The atlas fixture.
    """
    anc = atlas.get_structure_ancestors("CH")
    assert anc == ["root", "grey"]

    desc = atlas.get_structure_descendants("root")
    assert desc == ["grey", "CH", "CTX", "CTXpl", "Isocortex", "FRP", "FRP1"]


def test_get_structures_at_hierarchy_level_as_acronym(atlas):
    """Test basic usage returning acronyms."""
    result = atlas.get_structures_at_hierarchy_level(
        "root", 1, as_acronym=True
    )
    assert result == ["grey"]


def test_get_structures_at_hierarchy_level_as_id(atlas):
    """Test basic usage returning IDs."""
    result = atlas.get_structures_at_hierarchy_level("root", 1)
    assert result == [8]


def test_get_structures_at_hierarchy_level_numeric_input(atlas):
    """Test that numeric structure IDs work."""
    result = atlas.get_structures_at_hierarchy_level(997, 1)
    assert result == [8]


def test_get_structures_at_hierarchy_level_zero(atlas):
    """Test that level 0 returns root."""
    result = atlas.get_structures_at_hierarchy_level(
        "root", 0, as_acronym=True
    )
    assert result == ["root"]


def test_get_structures_at_hierarchy_level_multiple_levels(atlas):
    """Test querying at different hierarchy levels."""
    result = atlas.get_structures_at_hierarchy_level(
        "root", 2, as_acronym=True
    )
    assert result == ["CH"]


def test_get_structures_at_hierarchy_level_none(atlas):
    """Test that hierarchy_level=None returns all structures in BFS order."""
    result = atlas.get_structures_at_hierarchy_level(
        "root", None, as_acronym=True
    )
    assert result == [
        "root",
        "grey",
        "CH",
        "CTX",
        "CTXpl",
        "Isocortex",
        "FRP",
        "FRP1",
    ]


def test_get_structures_at_hierarchy_level_invalid_structure(atlas):
    """Test error handling for invalid structure."""
    with pytest.raises(KeyError, match=r"not found"):
        atlas.get_structures_at_hierarchy_level("INVALID", 1)


def test_get_structures_at_hierarchy_level_negative_level(atlas):
    """Test error handling for negative hierarchy level."""
    with pytest.raises(ValueError, match=r"must be non-negative"):
        atlas.get_structures_at_hierarchy_level("root", -1)


def test_get_structures_at_hierarchy_level_wrong_type(atlas):
    """Test error handling for wrong hierarchy_level type."""
    with pytest.raises(ValueError, match=r"must be an int or None"):
        atlas.get_structures_at_hierarchy_level("root", "2")


def test_get_structures_at_hierarchy_level_too_deep(atlas):
    """Test error handling when hierarchy level exceeds structure depth."""
    with pytest.raises(ValueError, match=r"no descendants at hierarchy level"):
        atlas.get_structures_at_hierarchy_level("root", 10)


def test_get_structures_at_hierarchy_level_leaf_node(atlas):
    """Test that querying a leaf node with hierarchy_level=0 returns root."""
    # CH is the deepest node in the test atlas
    result = atlas.get_structures_at_hierarchy_level("CH", 0)
    assert result == [997]  # root ID


def test_orientation_read_from_metadata(atlas, monkeypatch):
    """Orientation comes from metadata, not a hardcoded constant.

    Parameters
    ----------
    atlas : BrainGlobeAtlas
        Default test atlas fixture.
    monkeypatch : pytest.MonkeyPatch
        Fixture used to set a non-default orientation.
    """
    assert atlas.orientation == "asr"
    monkeypatch.setitem(atlas.metadata, "orientation", "asl")
    assert atlas.orientation == "asl"


def test_non_asr_orientation_warns(atlas_assets_atlas):
    """Loading an atlas not stored in 'asr' warns, naming its orientation.

    Parameters
    ----------
    atlas_assets_atlas : BrainGlobeAtlas
        Allen atlas-assets atlas, stored as 'asl'.
    """
    manifest = (
        atlas_assets_atlas.brainglobe_dir / atlas_assets_atlas.local_full_name
    )
    with pytest.warns(UserWarning, match="stored in 'asl' orientation"):
        core.Atlas(manifest, resolution=100)


def test_asr_orientation_does_not_warn(atlas):
    """Loading an atlas stored in 'asr' raises no orientation warning.

    Parameters
    ----------
    atlas : BrainGlobeAtlas
        Default test atlas fixture.
    """
    manifest = atlas.brainglobe_dir / atlas.local_full_name
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        core.Atlas(manifest)
    assert not [w for w in caught if "orientation" in str(w.message)]
