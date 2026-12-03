"""Negative controls for the indexed report-integrity tool (no governance run)."""
from __future__ import annotations
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

BASE = Path(__file__).resolve().parent
MOD = BASE.parent / 'src/reflex_review.py'
SPEC = importlib.util.spec_from_file_location('reflex_review_tool', MOD)
assert SPEC and SPEC.loader
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)
SOURCE = BASE / 'fixture/synthetic-review.md'
RECORD = BASE / 'fixture/synthetic-review.json'


class ReviewIntegrity(unittest.TestCase):
    def test_frozen_pair_is_integral_but_not_authoritative(self):
        result = MODULE.checked(str(SOURCE), str(RECORD))
        self.assertEqual('valid_report_integrity_only', result['status'])
        self.assertEqual(1, result['findings'])
        self.assertFalse(result['source_authenticated'])
        self.assertFalse(result['action_authorized'])

    def test_modified_markdown_fails(self):
        with tempfile.TemporaryDirectory() as base:
            p = Path(base)
            (p / SOURCE.name).write_bytes(SOURCE.read_bytes().replace(b'P3', b'P2', 1))
            (p / RECORD.name).write_bytes(RECORD.read_bytes())
            with self.assertRaisesRegex(ValueError, 'REVIEW_MARKDOWN_DRIFT'):
                MODULE.checked(str(p / SOURCE.name), str(p / RECORD.name))

    def test_unapproved_disposition_fails(self):
        with tempfile.TemporaryDirectory() as base:
            p = Path(base)
            (p / SOURCE.name).write_bytes(SOURCE.read_bytes())
            doc = json.loads(RECORD.read_text())
            doc['findings'][0]['owner_disposition'] = 'accepted'
            (p / RECORD.name).write_text(json.dumps(doc))
            with self.assertRaisesRegex(ValueError, 'REVIEW_ROW_DRIFT_OR_DISPOSITION'):
                MODULE.checked(str(p / SOURCE.name), str(p / RECORD.name))

    def test_missing_anchor_fails(self):
        with tempfile.TemporaryDirectory() as base:
            p = Path(base)
            (p / SOURCE.name).write_bytes(SOURCE.read_bytes())
            doc = json.loads(RECORD.read_text())
            doc['findings'][0]['anchors'] = []
            (p / RECORD.name).write_text(json.dumps(doc))
            with self.assertRaisesRegex(ValueError, 'REVIEW_UNANCHORED'):
                MODULE.checked(str(p / SOURCE.name), str(p / RECORD.name))

    def test_symlink_input_fails(self):
        with tempfile.TemporaryDirectory() as base:
            link = Path(base) / SOURCE.name
            link.symlink_to(SOURCE)
            with self.assertRaisesRegex(ValueError, 'INPUT_PATH_POLICY'):
                MODULE.checked(str(link), str(RECORD))


if __name__ == '__main__':
    unittest.main()
