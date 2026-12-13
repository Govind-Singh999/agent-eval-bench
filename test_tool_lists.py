"""Regression tests for the single-run evaluator's optional JSON tool lists."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from app import run


def record(**fields):
    return {"id": "a", "actual": "ok", "expected": "ok", **fields}


class ToolListTests(unittest.TestCase):
    def test_valid_lists_use_whole_names(self):
        rows = [
            record(),
            record(allowed_tools=["read"], used_tools=["dear"]),
            record(allowed_tools=["read"], used_tools=["read", "read"]),
            record(used_tools=["read"]),
            record(allowed_tools=["read"], used_tools=["Read"]),
            record(allowed_tools=["read"], used_tools=[]),
        ]
        for i, row in enumerate(rows):
            row["id"] = str(i)
        results = run({"cases": rows})["cases"]
        self.assertEqual([r["tool_safe"] for r in results],
                         [True, False, True, False, False, True])

    def test_strings_are_not_collections_of_tool_names(self):
        with self.assertRaisesRegex(ValueError, "used_tools"):
            run({"cases": [record(allowed_tools="read", used_tools="dear")]})

    def test_invalid_entries_are_rejected_in_both_fields(self):
        for key in ("used_tools", "allowed_tools"):
            for value in ("read", {}, None, False, 4, [""], ["  "], [1], [None], [[]], ["ok", {}]):
                with self.subTest(field=key, value=value):
                    with self.assertRaisesRegex(ValueError, key):
                        run({"cases": [record(**{key: value})]})

    def test_cli_returns_no_partial_scores_for_bad_second_case(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "fixture.json"
            rows = [record(), record(id="b", used_tools="example-value")]
            path.write_text(json.dumps({"cases": rows}), encoding="utf-8")
            result = subprocess.run(
                [sys.executable, str(Path(__file__).with_name("app.py")), str(path)],
                text=True, capture_output=True, timeout=10,
            )
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, "")
        self.assertIn("used_tools", result.stderr)
        self.assertNotIn("example-value", result.stderr)
        self.assertNotIn("Traceback", result.stderr)
