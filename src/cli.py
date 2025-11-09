"""Command line interface for the exporter.

This module contains a small CLI entrypoint that can be used from the
top-level script or by importing and calling `main()` programmatically.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import xml.etree.ElementTree as ET
from typing import List

from . import parser as ua_parser


def _write_json(path: str, data: List[dict]) -> None:
    """Write JSON to disk creating parent directories if needed."""
    out_dir = os.path.dirname(os.path.abspath(path))
    if out_dir and not os.path.exists(out_dir):
        os.makedirs(out_dir, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)


def main(argv=None) -> int:
    """CLI entrypoint.

    Args:
        argv: optional list of arguments (defaults to sys.argv[1:])

    Returns:
        exit code integer
    """
    description = "Parse TIA Portal UANodeSet XML and export variables to JSON"
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument("input_xml", help="Input UANodeSet XML file")
    parser.add_argument(
        "output_json",
        help=("Output JSON file (path will be created if missing)"),
    )
    parser.add_argument(
        "datablock_filter",
        help="Datablock filter, e.g. MES_DATA",
    )
    args = parser.parse_args(argv)

    if not os.path.isfile(args.input_xml):
        msg = f"ERROR: input file does not exist: {args.input_xml}"
        print(msg, file=sys.stderr)
        return 2

    # Parse XML and extract variables
    tree = ET.parse(args.input_xml)
    root = tree.getroot()

    results = ua_parser.extract_variables(root, args.datablock_filter)

    _write_json(args.output_json, results)

    msg = f"Wrote {len(results)} entries to {args.output_json}"
    print(msg)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
