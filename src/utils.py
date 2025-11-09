"""Utility helpers for parsing UANodeSet XML files.

This module contains small helpers for working with XML element tags and
NodeId strings found in TIA Portal UANodeSet exports.
"""

from __future__ import annotations

import re
from typing import List


def normalize_nodeid(s: str) -> str:
    """Normalize a NodeId-like string from XML attributes.

    The XML often contains &quot; entities for double quotes; convert them back
    to literal double quotes and strip whitespace.

    Args:
        s: raw attribute string

    Returns:
        normalized string
    """
    if s is None:
        return ""
    return s.replace("&quot;", '"').strip()


def local_tag(elem) -> str:
    """Return the local tag name for an ElementTree element.

    ElementTree uses Clark notation for namespaced tags ("{ns}Tag"). This
    helper strips the namespace and returns just the tag name.
    """
    tag = elem.tag
    if "}" in tag:
        return tag.split("}", 1)[1]
    return tag


def extract_tokens_from_nodeid(nodeid: str) -> List[str]:
    """Extract a list of tokens (names and indices) from a NodeId string.

    For example, given:
        ns=3;s="MES_DATA"."StationValues"."PumpValues"[0]."historyVoltage"[0]

    this returns:
        ["MES_DATA", "StationValues", "PumpValues", "0", "historyVoltage", "0"]

    Args:
        nodeid: NodeId attribute value

    Returns:
        ordered list of tokens (strings)
    """
    tokens: List[str] = []
    for m in re.finditer(r'"([^\"]+)"|\[(\d+)\]', nodeid):
        name = m.group(1)
        idx = m.group(2)
        if name is not None:
            tokens.append(name)
        elif idx is not None:
            tokens.append(idx)
    return tokens
