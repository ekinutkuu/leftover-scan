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

Useful flags:

- `--include-extended`: scan additional Windows locations such as service profile AppData paths and the `Packages` directory.
- `--include-user-data`: include riskier user data locations like `Documents`, `Pictures`, and `Downloads`.
- `--json-output report.json`: write the scan result to a JSON file.
- `--verbose-warnings`: show individual warning lines instead of only summarized warning counts.
- `--no-input`: disable interactive prompts and rely only on CLI arguments.

## Tests

```powershell
$env:PYTHONPATH = "src"
python -m unittest discover -s tests -v
```

## Sample Output

Sample log:

```text
PS C:\Users\username\Desktop\leftover-cleanup> python -m leftover_cleanup "Visual Studio Code" --publisher "Microsoft Corporation" --exe-name "Code.exe" --install-path "C:\Users\username\AppData\Local\Programs\Microsoft VS Code" --no-input
Scan target: Visual Studio Code
Publisher hint: Microsoft Corporation
Executable hint: Code.exe

Discovered install roots:
  - C:\Users\username\AppData\Local\Programs\Microsoft VS Code

Warnings:
  - Skipped 18 protected filesystem locations due to access restrictions.
  - Skipped 9 protected registry keys due to access restrictions.
  - Skipped 3 missing registry keys that were unavailable during scan.

MEDIUM confidence findings (3):
  - [filesystem] C:\Users\username\AppData\Roaming\Code
    scope: roaming_appdata
    reasons: executable name match, matched in multiple fields
  - [filesystem] C:\Users\username\Desktop\Visual Studio Code.lnk
    scope: user_desktop
    reasons: exact app name match, matched in multiple fields
  - [registry] HKCU\Software\Microsoft\Windows\CurrentVersion\Uninstall\{VSCode}
    scope: hkcu_uninstall
    reasons: app name match, executable name match

LOW confidence findings (2):
  - [filesystem] C:\ProgramData\Microsoft\Windows\Start Menu\Programs\Visual Studio Code\Visual Studio Code.lnk
    scope: common_start_menu
    reasons: app name match, matched in multiple fields
  - [registry] HKCU\Software\Classes\vscode
    scope: hkcu_classes
    reasons: app name match
```

This is a sample output only. Actual results depend on the application, its install method, and the current state of the system.
