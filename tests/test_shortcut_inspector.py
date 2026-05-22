from __future__ import annotations

from pathlib import Path
import unittest

from leftover_cleanup.discovery.shortcut_inspector import _build_shortcut_resolution_command


class ShortcutInspectorTests(unittest.TestCase):
    def test_build_shortcut_resolution_command_embeds_quoted_path(self) -> None:
        command = _build_shortcut_resolution_command(
            Path(r"C:\ProgramData\Microsoft\Windows\Start Menu\Programs\Example App\Launch Example App.lnk")
        )

        self.assertIn("CreateShortcut('C:\\ProgramData\\Microsoft\\Windows\\Start Menu\\Programs\\Example App\\Launch Example App.lnk')", command)

    def test_build_shortcut_resolution_command_escapes_single_quotes(self) -> None:
        command = _build_shortcut_resolution_command(
            Path(r"C:\Users\test\Desktop\Bob's App.lnk")
        )

        self.assertIn("Bob''s App.lnk", command)


if __name__ == "__main__":
    unittest.main()
