import pytest
from brainatlas_api.bg_atlas import TestAtlas


@pytest.fixture()
def atlas():
    return TestAtlas()


def test_initialization(atlas):
    assert atlas.metadata == {
        "name": "test_allen_100um",
        "citation": "Wang et al 2020, https://doi.org/10.1016/j.cell.2020.04.007",
        "atlas_link": "http://www.brain-map.org.com",
        "symmetric": True,
        "resolution": [100, 100, 100],
        "species": "mouse (Mus musculus)",
        "version": "0.1",
        "shape": [132, 80, 114],
    }
