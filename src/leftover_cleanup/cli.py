from __future__ import annotations

import argparse
from pathlib import Path
import sys

from .engine import ScanEngine
from .models.app_identity import AppIdentity
from .models.scan_request import ScanRequest
from .reporting.json_reporter import JsonReporter
from .reporting.terminal_reporter import TerminalReporter


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="leftover-cleanup",
        description="Read-only Windows leftover detection CLI.",
    )
    parser.add_argument("app_name", nargs="?")
    parser.add_argument("--publisher")
    parser.add_argument("--exe-name")
    parser.add_argument("--install-path")
    parser.add_argument("--include-user-data", action="store_true")
    parser.add_argument("--include-extended", action="store_true")
    parser.add_argument("--max-filesystem-depth", type=int, default=4)
    parser.add_argument("--max-registry-depth", type=int, default=4)
    parser.add_argument("--json-output", type=Path)
    parser.add_argument(
        "--verbose-warnings",
        action="store_true",
        help="Show detailed warning lines instead of only summarized warning counts.",
    )
    parser.add_argument(
        "--no-input",
        action="store_true",
        help="Do not prompt for missing optional inputs.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    interactive = sys.stdin.isatty() and not args.no_input
    app_name = args.app_name or _prompt_required("Application name", interactive)
    if not app_name:
        parser.error("Application name is required.")

    publisher = _optional_value(args.publisher, "Publisher (optional)", interactive)
    exe_name = _optional_value(args.exe_name, "Executable name (optional)", interactive)
    install_path = _optional_value(args.install_path, "Install path (optional)", interactive)

    include_user_data = args.include_user_data
    if interactive and not args.include_user_data:
        include_user_data = _prompt_yes_no(
            "Include risky user data locations like Documents and Downloads? [y/N]: ",
            default=False,
        )

    request = ScanRequest(
        identity=AppIdentity(
            app_name=app_name,
            publisher=publisher,
            exe_name=exe_name,
            install_path=install_path,
        ),
        include_user_data=include_user_data,
        include_extended=args.include_extended,
        max_filesystem_depth=max(args.max_filesystem_depth, 1),
        max_registry_depth=max(args.max_registry_depth, 1),
    )

    result = ScanEngine().scan(request)
    print(TerminalReporter().render(result, verbose_warnings=args.verbose_warnings))

    if args.json_output is not None:
        JsonReporter().write(result, args.json_output)
        print(f"\nJSON report written to {args.json_output}")
    return 0


def _prompt_required(label: str, interactive: bool) -> str | None:
    if not interactive:
        return None
    value = input(f"{label}: ").strip()
    return value or None


def _optional_value(current: str | None, label: str, interactive: bool) -> str | None:
    if current is not None or not interactive:
        return current
    value = input(f"{label}: ").strip()
    return value or None


def _prompt_yes_no(prompt: str, *, default: bool) -> bool:
    raw = input(prompt).strip().casefold()
    if not raw:
        return default
    return raw in {"y", "yes"}
