"""Parsing logic for UANodeSet XML files.

This module exposes functions to build helper mappings from the XML and to
extract variable entries for a given datablock filter.
"""

from __future__ import annotations

import re
from typing import Dict, List
import xml.etree.ElementTree as ET

from . import utils


def build_nodeid_to_browse_map(root: ET.Element) -> Dict[str, str]:
    """Build a mapping from NodeId (e.g. ns=3;i=3011) to a short name.

    The function scans the XML tree for type declarations such as
    ``UADataType``, ``UAVariableType`` and ``UAObjectType`` and records
    a mapping from the element's NodeId attribute to the short name
    extracted from its BrowseName attribute.
    """
    mapping: Dict[str, str] = {}
    for elem in root.iter():
        tag = utils.local_tag(elem)
        if tag in ("UADataType", "UAVariableType", "UAObjectType"):
            nodeid = utils.normalize_nodeid(elem.get("NodeId") or "")
            browse = elem.get("BrowseName") or ""
            if nodeid and browse:
                short = browse.split(":", 1)[-1]
                mapping[nodeid] = short
    return mapping


def resolve_datatype(dt_raw: str, mapping: Dict[str, str]) -> str:
    """Resolve a DataType attribute value to a readable type name.

    This handles simple built-in names (for example ``REAL`` or ``BOOL``),
    NodeId references that match entries in ``mapping``, and quoted names.
    If no match is found the normalized raw string is returned.
    """
    if not dt_raw:
        return ""
    dt = utils.normalize_nodeid(dt_raw)
    # If it's a simple token like REAL, BOOL, DT etc., return it
    if re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", dt):
        return dt
    # Direct mapping
    if dt in mapping:
        return mapping[dt]
    # quoted name fallback
    m = re.search(r'"([^\"]+)"', dt)
    if m:
        return m.group(1)
    return dt


def extract_variables(
    root: ET.Element,
    datablock_filter: str,
) -> List[Dict[str, str]]:
    """Extract variable entries from the XML tree for a datablock filter.

    The returned list contains dicts with keys: name, opc_path, datatype.
    """
    mapping = build_nodeid_to_browse_map(root)
    results: List[Dict[str, str]] = []

    for elem in root.iter():
        tag = utils.local_tag(elem)
        if tag != "UAVariable":
            continue
        nodeid_raw = elem.get("NodeId")
        if not nodeid_raw:
            continue
        nodeid = utils.normalize_nodeid(nodeid_raw)

        tokens = utils.extract_tokens_from_nodeid(nodeid)
        if not tokens:
            continue
        # Only include variables that are children of the requested datablock
        if tokens[0] != datablock_filter:
            continue

        name = "_".join(tokens)
        opc_path = nodeid
        raw_dt = elem.get("DataType") or ""
        datatype = resolve_datatype(raw_dt, mapping)

        results.append(
            {
                "name": name,
                "opc_path": opc_path,
                "datatype": datatype,
            }
        )

    return results
