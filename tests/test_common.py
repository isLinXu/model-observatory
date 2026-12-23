"""Focused tests for shared collector helpers in scripts._common."""
from __future__ import annotations

import datetime as dt
import pathlib
import tempfile
import unittest

from scripts import _common


class CommonHelpersTest(unittest.TestCase):
    def test_utc_and_timestamp_convert_aware_datetimes(self):
        eastern = dt.datetime(2026, 12, 23, 8, 5, 9, 456000, tzinfo=dt.timezone(dt.timedelta(hours=8)))
        converted = _common.utc(eastern)
        self.assertEqual(converted.tzinfo, dt.timezone.utc)
        self.assertEqual(converted.hour, 0)
        self.assertEqual(_common.timestamp(eastern), "2026-12-23T00:05:09Z")

    def test_utc_rejects_naive_datetime(self):
        with self.assertRaises(ValueError):
            _common.utc(dt.datetime(2026, 12, 23, 8, 0))

    def test_read_json_returns_none_for_missing_or_invalid_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            self.assertIsNone(_common.read_json(root / "missing.json"))
            bad = root / "bad.json"
            bad.write_text("{not json", encoding="utf-8")
            self.assertIsNone(_common.read_json(bad))
            good = root / "good.json"
            good.write_text('{"ok": true}', encoding="utf-8")
            self.assertEqual(_common.read_json(good), {"ok": True})

    def test_close_quietly_swallows_cleanup_errors(self):
        class BrokenClose:
            def __init__(self):
                self.called = False

            def close(self):
                self.called = True
                raise KeyError("file")

        target = BrokenClose()
        _common.close_quietly(target)
        self.assertTrue(target.called)


if __name__ == "__main__":
    unittest.main()
