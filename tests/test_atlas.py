import pytest
from brainatlas_api.bg_atlas import ExampleAtlas


@pytest.fixture()
def atlas():
    return ExampleAtlas()


def test_initialization(atlas):
    assert atlas.metadata == {
        "name": "example_mouse",
        "citation": "Wang et al 2020, https://doi.org/10.1016/j.cell.2020.04.007",
        "atlas_link": "http://www.brain-map.org.com",
        "symmetric": True,
        "resolution": [100, 100, 100],
        "species": "Mus musculus",
        "version": "0.2",
        "shape": [132, 80, 114],
        "trasform_to_bg": [
            [1.0, 0.0, 0.0, 0.0],
            [0.0, 1.0, 0.0, 0.0],
            [0.0, 0.0, 1.0, 0.0],
            [0.0, 0.0, 0.0, 1.0],
        ],
    }


def test_structures(atlas):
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
