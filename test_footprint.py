import json
import unittest
from pathlib import Path

from footprint import summarize


class TestSnapshot(unittest.TestCase):
    def test_mixed(self):
        result = summarize(json.loads(Path("sample.json").read_text()))
        self.assertEqual(result["total_bytes"], 8 * 2**30)
        self.assertEqual(result["models"][0]["non_vram_bytes"], 2 * 2**30)

    def test_empty(self):
        self.assertEqual(summarize({"models": []})["total_bytes"], 0)

    def test_invalid(self):
        for payload in [{}, {"models": [{"name": "a", "size": 1, "size_vram": 2}]}]:
            with self.assertRaises(ValueError):
                summarize(payload)
