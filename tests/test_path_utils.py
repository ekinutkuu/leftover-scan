from __future__ import annotations

import unittest

from leftover_cleanup.utils.path_utils import extract_executable_path, is_path_within, to_install_root


class PathUtilsTests(unittest.TestCase):
    def test_extract_executable_path_handles_quoted_command(self) -> None:
        raw = '"C:\\Program Files\\Example App\\uninstall.exe" /quiet'
        self.assertEqual(
            "C:\\Program Files\\Example App\\uninstall.exe",
            extract_executable_path(raw),
        )

    def test_to_install_root_returns_parent_for_files(self) -> None:
        self.assertEqual(
            "C:\\Program Files\\Example App",
            to_install_root("C:\\Program Files\\Example App\\example.exe"),
        )

    def test_is_path_within_matches_nested_path(self) -> None:
        roots = ["C:\\Program Files\\Example App"]
        self.assertTrue(is_path_within("C:\\Program Files\\Example App\\data\\cache", roots))
        self.assertFalse(is_path_within("C:\\Program Files\\Other App", roots))


if __name__ == "__main__":
    unittest.main()
