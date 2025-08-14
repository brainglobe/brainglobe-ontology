import contextlib
from io import StringIO
import pandas as pd


def test_initialization(atlas):
    """Test Atlas class initialization."""
    assert atlas.metadata == {
        "name": "example_mouse",
        "citation": (
            "Wang et al 2020, https://doi.org/10.1016/j.cell.2020.04.007"
        ),
        "atlas_link": "http://www.brain-map.org",
        "species": "Mus musculus",
        "symmetric": True,
        "resolution": [100.0, 100.0, 100.0],
        "orientation": "asr",
        "version": atlas.metadata["version"],  # no target value for version
        "shape": [132, 80, 114],
        "trasform_to_bg": [
            [1.0, 0.0, 0.0, 0.0],
            [0.0, 1.0, 0.0, 0.0],
            [0.0, 0.0, 1.0, 0.0],
            [0.0, 0.0, 0.0, 1.0],
        ],
        "additional_references": [],
    }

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
            acronym=["root", "grey", "CH"],
            id=[997, 8, 567],
            name=["root", "Basic cell groups and regions", "Cerebrum"],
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
    assert output == "root (997)\n└── grey (8)\n    └── CH (567)"

    assert {k: v.tag for k, v in hier.nodes.items()} == {
        997: "root (997)",
        8: "grey (8)",
        567: "CH (567)",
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
    assert desc == ["grey", "CH"]
