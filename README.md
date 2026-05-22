# Leftover Cleanup

Leftover Cleanup is a read-only Windows CLI tool for finding files, folders, registry entries, scheduled tasks, and services that may remain after an application is removed.

The goal is not to uninstall software. The goal is to detect likely leftovers with a modular scanning flow and confidence-based reporting.

## Tech Stack

- Python 3.11+
- Standard library only
- `argparse` for the CLI
- `pathlib` and filesystem utilities for path scanning
- `winreg` for Windows registry access
- `unittest` for tests

## Run

From PowerShell:

```powershell
$env:PYTHONPATH = "src"
python -m leftover_cleanup "App Name"
```

Example with optional hints:

```powershell
$env:PYTHONPATH = "src"
python -m leftover_cleanup "App Name" --publisher "Vendor Name" --exe-name "app.exe" --install-path "C:\Program Files\App Name"
```

Extended scan example:

```powershell
$env:PYTHONPATH = "src"
python -m leftover_cleanup "App Name" --include-extended --include-user-data --json-output report.json
```

## Tests

```powershell
$env:PYTHONPATH = "src"
python -m unittest discover -s tests -v
```
