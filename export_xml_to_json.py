#!/usr/bin/env python3
"""Thin entrypoint for the TIA Portal UANodeSet XML -> JSON exporter.

This module delegates the CLI handling to :mod:`src.cli` so that the
actual parsing logic can be imported and tested independently.
"""
from __future__ import annotations

from src import cli


if __name__ == "__main__":
    # Delegate to the package CLI and exit with its return code
    raise SystemExit(cli.main())
