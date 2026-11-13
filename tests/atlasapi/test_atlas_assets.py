from brainglobe_atlasapi import core, descriptors, manifest
from brainglobe_atlasapi.utils import read_json


def test_load_atlas_assets_atlas(atlas_assets_atlas):
    """A spec-conformant atlas loads at a requested resolution."""
    atlas = atlas_assets_atlas

    assert atlas.resolution == (100.0, 100.0, 100.0)
    assert atlas.orientation == "asl"
    assert len(atlas.shape) == 3
    assert atlas.metadata["species"] == "Mus musculus"
    assert atlas.metadata["citation"] is None
    assert atlas.structures["root"]["id"] == 997


def test_core_atlas_loads_atlas_assets_manifest(atlas_assets_atlas):
    """core.Atlas normalizes an atlas-assets manifest without the subclass."""
    cached = atlas_assets_atlas

    atlas = core.Atlas(
        cached.brainglobe_dir / cached.local_full_name, resolution=100
    )

    assert atlas.metadata["format"] == "atlas-assets"
    assert atlas.resolution == (100.0, 100.0, 100.0)
    assert atlas.shape == cached.shape


def test_atlas_assets_cache_is_namespaced(atlas_assets_atlas):
    """Downloads land under the configured root's directory."""
    atlas = atlas_assets_atlas
    assert atlas.brainglobe_dir.name == "allen-atlas-assets"


def test_orientation_is_consistent_across_an_atlas_assets_atlas(
    atlas_assets_atlas,
):
    """Every spatial asset of one atlas declares the same axis directions.

    An atlas is returned in the orientation it is stored in, so the only
    orientation requirement is internal: the annotation and the template
    must agree, because normalisation derives the atlas-wide orientation
    from the annotation alone and `core.Atlas` then applies it to both.
    """
    atlas = atlas_assets_atlas
    annotation_set = atlas.metadata["annotation_set"]
    annotation = atlas.root_dir / annotation_set["location"][1:]
    template = atlas.root_dir / annotation_set["template"]["location"][1:]
    assets = [
        annotation / descriptors.V3_ANNOTATION_NAME,
        annotation / descriptors.V3_ANNOTATION_MASKS_NAME,
        template / descriptors.V3_TEMPLATE_NAME,
    ]

    origins = {
        asset.name: manifest._orientation_from_axes(
            read_json(asset / "zarr.json")["attributes"]["ome"]
        )
        for asset in assets
    }

    assert set(origins.values()) == {"asl"}, origins
