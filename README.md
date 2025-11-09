# TIA Portal OPC UA Export to JSON

[![CI](https://github.com/thomasglauser/Tia-Portal-OPC-UA-Export-to-JSON/actions/workflows/ci.yml/badge.svg)](https://github.com/thomasglauser/Tia-Portal-OPC-UA-Export-to-JSON/actions/workflows/ci.yml)
[![Dependabot Updates](https://github.com/thomasglauser/Tia-Portal-OPC-UA-Export-to-JSON/actions/workflows/dependabot/dependabot-updates/badge.svg)](https://github.com/thomasglauser/Tia-Portal-OPC-UA-Export-to-JSON/actions/workflows/dependabot/dependabot-updates)

A Python tool to parse Siemens TIA Portal OPC UA XML exports and convert them into a flattened JSON list format. This tool helps in extracting variable information from PLC datablocks for easier integration with other systems like MES or SCADA systems.

## Features

-   Parses TIA Portal UANodeSet XML exports
-   Extracts variables from specified datablocks
-   Resolves complex data types to human-readable names
-   Creates flattened variable list with:

    -   Readable underscore-separated names
    -   Original OPC UA paths

## TIA Portal Export Tutorial

This section walks through the common steps in TIA Portal to create a UANodeSet (OPC UA) XML
export that this tool expects, and highlights the export options that affect the produced
JSON.

Follow these three main steps in TIA Portal:

1. Enable the SIMATIC Server interface

In your TIA Portal project enable the standard SIMATIC Server so OPC UA nodes are available
for export.

![Server Settings](docs/images/serversettings.png)

Ensure the "Enable standard SIMATIC Server interface" option is checked.

2. Choose or create the Global Data Block (DB)

Identify the Global DB that contains the variables you want to export (for example
`MES_DATA`). The parser flattens nested structures and arrays into underscore-separated
variable names, so organize your DB for readable flattened paths.

![Global Data Block](docs/images/gdb.png)

Key notes:

-   Arrays become indexed entries in the generated `name` (e.g. `PumpValues_0_measuredVoltage`).
-   User-defined complex types are resolved to the most meaningful base type where possible.

3. Export the OPC UA UANodeSet XML

In the OPC UA Server settings use the "Export OPC UA XML file" action. Make sure to enable
the option to "Export array elements as separate nodes" when available:

![Export Settings](docs/images/export.png)

Exporting array elements as separate nodes makes it straightforward for the parser to map
array entries to indexed names in the JSON output.

Quick start (try the included demo files)

This repository includes a small demo XML at `import/demo.xml` and an example JSON at
`test/expected_export.json`. To convert the demo file and inspect the output (PowerShell):

```powershell
# Convert demo import to JSON (writes to export/demo.json)
python export_xml_to_json.py .\import\demo.xml .\export\demo.json MES_DATA

# Preview generated JSON
Get-Content .\export\demo.json -Raw
```

If successful, compare `export/demo.json` with `test/expected_export.json` to verify results.

CLI usage

The CLI accepts three positional arguments:

```powershell
python export_xml_to_json.py <input_xml> <output_json> <datablock_name>
```

-   `input_xml`: Path to the TIA Portal UANodeSet XML export (for example `import/demo.xml`)
-   `output_json`: Path to write the JSON output (directories will be created if needed)
-   `datablock_name`: Exact DB name to extract (e.g., `MES_DATA`)

Example using the repo demo files:

```powershell
python export_xml_to_json.py .\import\demo.xml .\export\result.json MES_DATA
```

Expected output shape

Each item in the output JSON represents one exported variable and includes:

-   `name`: Flattened underscore-separated path (e.g. `MES_DATA_StationValues_PumpValues_0_measuredVoltage`)
-   `opc_path`: Original OPC UA node path (e.g. `ns=3;s=\"MES_DATA\".\"StationValues\".\"PumpValues\"[0].\"measuredVoltage\"`)
-   `datatype`: Resolved data type name (e.g. `REAL`, `BOOL`, `DT`)

Short example:

```json
[
    {
        "name": "MES_DATA_StationValues_PumpValues_0_measuredVoltage",
        "opc_path": "ns=3;s=\"MES_DATA\".\"StationValues\".\"PumpValues\"[0].\"measuredVoltage\"",
        "datatype": "REAL"
    }
]
```

Troubleshooting

-   Empty or few variables: verify you exported the correct project and DB, and confirm the
    "Export array elements as separate nodes" option was enabled. Without it arrays may be
    represented differently which can reduce the number of exported nodes.
-   Wrong datablock name: the third CLI parameter must match the DB name in the XML exactly.
-   Encoding issues: TIA usually exports UTF-8; if you see decoding errors ensure the file
    wasn't re-saved with a different encoding.
-   Inspecting the XML: if results look unexpected, open the XML in a text editor and search
    for the DB name to confirm node names and namespaces.

If you're still stuck, open an issue and attach the export XML (remove any sensitive data)
along with the exact command you ran.

## Installation

No installation required - the script uses only Python standard library modules.

Requirements:

-   Python 3.8 or newer

Optional development dependencies can be installed with:

```bash
pip install -r requirements-dev.txt
```

## Development

### Project Structure

```
 src/                 # Main package (local package directory)
   __init__.py       # Package initialization
   cli.py            # Command-line interface (entrypoint module)
   parser.py         # XML parsing logic
   utils.py          # Helper utilities
 test/                # Test files
   test_parser.py    # Unit tests
   test_import.xml   # Test input
   expected_export.json  # Test output
 export_xml_to_json.py  # Main entry point (delegates to `src.cli`)
 requirements-dev.txt # Development dependencies
```

### Running Tests

```bash
# Install development dependencies
pip install -r requirements-dev.txt

# Run tests
pytest
```

### Type Checking

```bash
mypy src
```

### Code Formatting

```bash
# Check formatting
python -m black --check src

# Apply formatting
python -m black src
```

## License

See the LICENSE file for details.
