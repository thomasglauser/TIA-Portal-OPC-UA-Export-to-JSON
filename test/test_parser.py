import json
import os
from pathlib import Path

import xml.etree.ElementTree as ET
import sys
from pathlib import Path

# Ensure repository root is on sys.path so tests can import the package when
# pytest is run from the project root.
repo_root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(repo_root))

from src import parser as ua_parser


def load_expected(path: str):
    with open(path, "r", encoding="utf-8") as fh:
        return json.load(fh)


def test_extract_variables_matches_expected():
    """Run the parser on the sample test XML and compare with expected JSON.

    The test uses the files shipped in the `test/` directory:
    - `test_import.xml` (input)
    - `expected_export.json` (expected output list)
    """
    repo_root = Path(__file__).resolve().parents[1]
    xml_path = repo_root / "test" / "test_import.xml"
    expected_path = repo_root / "test" / "expected_export.json"

    assert xml_path.exists(), f"missing test xml: {xml_path}"
    assert expected_path.exists(), f"missing expected json: {expected_path}"

    tree = ET.parse(str(xml_path))
    root = tree.getroot()

    results = ua_parser.extract_variables(root, "MES_DATA")

    # normalize ordering by sorting on 'name' because XML iteration order
    # should match but be defensive
    results_sorted = sorted(results, key=lambda x: x["name"])
    expected = load_expected(str(expected_path))
    expected_sorted = sorted(expected, key=lambda x: x["name"])

    assert results_sorted == expected_sorted
