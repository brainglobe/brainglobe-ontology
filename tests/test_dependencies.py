"""Tests that the package stays free of heavy dependencies."""

import subprocess
import sys


def test_import_is_standard_library_only():
    """Importing the package must not import any heavy dependency."""
    code = (
        "import sys, brainglobe_ontology; "
        "heavy = {'numpy', 'pandas', 'zarr', 'dask', 's3fs', 'fsspec', "
        "'botocore', 'treelib'}; "
        "print(*sorted(heavy & set(sys.modules)))"
    )
    result = subprocess.run(
        [sys.executable, "-c", code],
        capture_output=True,
        text=True,
        check=True,
    )
    assert result.stdout.strip() == ""
