from __future__ import annotations

import json
from pathlib import Path

from ..models.scan_result import ScanResult


class JsonReporter:
    def write(self, result: ScanResult, output_path: Path) -> None:
        output_path.write_text(json.dumps(result.to_dict(), indent=2), encoding="utf-8")
