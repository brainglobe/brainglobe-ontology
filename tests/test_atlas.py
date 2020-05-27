import pytest
from brainatlas_api.bg_atlas import TestAtlas


@pytest.fixture()
def atlas():
    return TestAtlas()


def test_initialization(atlas):
    assert atlas.metadata == {"name": "test",
                              "citation": "Wang et al 2020, https://doi.org/10.1016/j.cell.2020.04.007",
                              "atlas_link": "www.brain-map.org.com",
                              "species": "Mus musculus",
                              "symmetric": True,
                              "resolution": [100, 100, 100],
                              "shape": [132, 80, 114]}
