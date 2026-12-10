"""Fixtures shared by all tests."""

import pytest

from brainglobe_ontology import Ontology

HEADER = (
    "identifier,parent_identifier,annotation_value,name,abbreviation,"
    "color_hex_triplet,root_identifier_path\n"
)

# root ─┬─ grey ─┬─ CH ── CTX
#       │        └─ BS
#       └─ NA
ROWS = """\
1,,1,root,root,#FFFFFF,[1]
2,1,2,Grey matter,grey,#BFDAE3,"[1, 2]"
3,2,3,Cerebrum,CH,#B0F0FF,"[1, 2, 3]"
4,3,4,Cerebral cortex,CTX,#19399,"[1, 2, 3, 4]"
5,2,5,Brain stem,BS,#FF7080,"[1, 2, 5]"
6,1,6,Nucleus ambiguus,NA,#CCCCCC,"[1, 6]"
"""


@pytest.fixture
def write_csv(tmp_path):
    """Return a function that writes rows to a terminology file."""

    def _write_csv(rows=ROWS):
        path = tmp_path / "terminology.csv"
        path.write_text(HEADER + rows, encoding="utf-8")
        return path

    return _write_csv


@pytest.fixture
def onto(write_csv):
    """Load the example terminology."""
    return Ontology.from_csv(write_csv())
