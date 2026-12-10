"""Intended behaviour of `Ontology`, carried over from atlasapi's tests.

Nothing here is implemented yet, so every test is expected to fail with
`NotImplementedError`. The marker is strict: once a method works, its tests
fail until they are no longer marked.
"""

import pytest

from brainglobe_ontology import Ontology

pytestmark = pytest.mark.xfail(
    raises=NotImplementedError, strict=True, reason="API skeleton"
)


def acronyms(structures):
    """Return the acronym of each structure."""
    return [s.acronym for s in structures]


# --- Loading ---


def test_from_open_file(write_csv):
    """Test loading from an open text file."""
    with open(write_csv(), encoding="utf-8", newline="") as f:
        assert len(Ontology.from_csv(f)) == 6


def test_acronym_na_is_not_a_missing_value(onto):
    """Test that the acronym "NA" survives loading."""
    assert onto["NA"].id == 6


def test_short_colour_is_padded(onto):
    """Test that a colour missing its leading zero is padded."""
    assert onto["CTX"].rgb_triplet == (0x01, 0x93, 0x99)


def test_identifier_can_differ_from_id(write_csv):
    """Test a file whose identifiers are not annotation values."""
    rows = (
        "X:a,,10,root,root,#FFFFFF,['X:a']\n"
        "X:b,X:a,20,Grey matter,grey,#BFDAE3,\"['X:a', 'X:b']\"\n"
    )
    grey = Ontology.from_csv(write_csv(rows))["grey"]
    assert grey.identifier == "X:b"
    assert grey.parent_structure_id == 10
    assert grey.structure_id_path == (10, 20)


def test_unknown_identifier_in_path_raises(write_csv):
    """Test that a path to a missing row is an error."""
    rows = '1,,1,root,root,#FFFFFF,[1]\n2,1,2,Grey,grey,#FFFFFF,"[1, 9, 2]"\n'
    with pytest.raises(KeyError, match="9"):
        Ontology.from_csv(write_csv(rows))


def test_structure_without_path_to_root_warns(write_csv, recwarn):
    """Test that a stray top-level structure gives a warning."""
    rows = "1,,1,root,root,#FFFFFF,[1]\n2,,2,Stray,stray,#FFFFFF,[2]\n"
    Ontology.from_csv(write_csv(rows))
    assert "stray" in str(recwarn.pop(UserWarning).message)


# --- Lookup ---


def test_lookup_by_id_and_acronym(onto):
    """Test that ids and acronyms give the same structure."""
    assert onto[4] == onto["CTX"]


@pytest.mark.parametrize("unknown", [99, "unknown", "ctx"])
def test_unknown_structure_raises(onto, unknown):
    """Test lookup of unknown ids and acronyms, including wrong case."""
    assert unknown not in onto
    with pytest.raises(KeyError):
        onto[unknown]


def test_find_ignores_case(onto):
    """Test finding by acronym or name, ignoring case."""
    assert acronyms(onto.find("ctx")) == ["CTX"]
    assert acronyms(onto.find("cerebral CORTEX")) == ["CTX"]
    assert onto.find("unknown") == []


# --- Hierarchy ---


def test_root(onto):
    """Test the root when its acronym is "root"."""
    assert onto.root.acronym == "root"


def test_root_without_root_acronym(write_csv):
    """Test the root when no acronym is "root"."""
    rows = '1,,1,Mouse,mouse,#FFFFFF,[1]\n2,1,2,Grey,grey,#FFFFFF,"[1, 2]"\n'
    assert Ontology.from_csv(write_csv(rows)).root.acronym == "mouse"


def test_parent_and_children(onto):
    """Test moving one level up or down."""
    assert onto.parent("root") is None
    assert onto.parent("CTX") == onto["CH"]
    assert acronyms(onto.children("grey")) == ["CH", "BS"]


def test_ancestors_are_root_first(onto):
    """Test the order of ancestors."""
    assert acronyms(onto.ancestors("CTX")) == ["root", "grey", "CH"]


def test_descendants_are_in_pre_order(onto):
    """Test the order of descendants."""
    assert acronyms(onto.descendants("root")) == [
        "grey",
        "CH",
        "CTX",
        "BS",
        "NA",
    ]


def test_at_level(onto):
    """Test levels below and above the structure."""
    assert acronyms(onto.at_level("grey", 2)) == ["CH", "BS"]
    assert acronyms(onto.at_level("CTX", 0)) == ["root"]


@pytest.mark.parametrize("level", [-1, 10])
def test_at_level_out_of_range_raises(onto, level):
    """Test negative and too deep levels."""
    with pytest.raises(ValueError):
        onto.at_level("root", level)


# --- Derived ontologies ---


def test_subtree(onto):
    """Test that a subtree holds the structure and its descendants."""
    assert acronyms(onto.subtree("grey")) == ["grey", "CH", "CTX", "BS"]


def test_restrict_keeps_ancestors(onto):
    """Test that ancestors of a present value are kept."""
    assert acronyms(onto.restrict([3])) == ["root", "grey", "CH"]


# --- Output ---


def test_tree(onto):
    """Test the printed hierarchy and its depth limit."""
    assert onto.tree("grey", max_depth=1) == (
        "grey (2)\n├── CH (3)\n└── BS (5)"
    )


def test_to_records(onto):
    """Test that records match those built by atlasapi."""
    assert onto.to_records()[1] == {
        "id": 2,
        "parent_structure_id": 1,
        "annotation_value": 2,
        "name": "Grey matter",
        "acronym": "grey",
        "rgb_triplet": [0xBF, 0xDA, 0xE3],
        "structure_id_path": [1, 2],
    }


def test_to_dataframe(onto):
    """Test that the dataframe has one row per structure."""
    assert list(onto.to_dataframe()["acronym"]) == acronyms(onto)


@pytest.mark.parametrize(
    "method", ["write_slicer_color_table", "write_itksnap_labels"]
)
def test_exports_write_a_file(onto, tmp_path, method):
    """Test that label exports contain the structures."""
    path = tmp_path / "export.txt"
    getattr(onto, method)(path)
    assert "CTX" in path.read_text()
