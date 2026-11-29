#!/usr/bin/env python3
"""Dependency-free unit tests for World Days 173-ID mass candidate pipeline."""
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

SCRIPT = Path(__file__).resolve().parents[1] / "tool" / "fasttrack_local_llm_candidates.py"
spec = importlib.util.spec_from_file_location("mass_editorial", SCRIPT)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

class FakeModel:
    def create_chat_completion(self, **kwargs):
        return {"choices": [{"message": {"content": "The historical context can be interpreted through the provided account. " * 4}}]}

class CandidateTests(unittest.TestCase):
    def queue(self):
        return {"pendingCount": 173, "records": [
            {"id": f"test-{n:03d}", "original": ("Already original" if n < 36 else None)}
            for n in range(173)
        ]}

    def test_batch_is_durable_and_continues_after_hold(self):
        with tempfile.TemporaryDirectory() as td, patch.object(mod, "OUT", Path(td) / "candidates.json"), patch.object(mod, "title_index", return_value={}):
            q = self.queue()
            def research(title):
                if "036" in title:
                    return []
                return [{"url": "https://en.wikipedia.org/wiki/Test", "title": title, "excerpt": "Testing facts " * 24}]
            self.assertEqual(mod.process(q, 4, FakeModel(), research), 4)
            self.assertEqual(mod.process(q, 4, FakeModel(), research), 4)
            records = json.loads(mod.OUT.read_text())["records"]
            self.assertEqual(len(records), 8)
            self.assertEqual(len({x["id"] for x in records}), 8)
            self.assertEqual(records[0]["status"], "HOLD_NO_RELEVANT_SECONDARY_LEADS")
            self.assertEqual(records[1]["status"], "DRAFT_REQUIRES_INSTITUTIONAL_FACT_CHECK_AND_NATIVE_LANGUAGE")
            self.assertTrue(all(x["runtimePublished"] is False for x in records))

    def test_rejects_bad_queue(self):
        bad = self.queue()
        bad["pendingCount"] = 172
        with self.assertRaises(AssertionError):
            mod.process(bad, 4, FakeModel())

    def test_no_claim_of_institutional_sources(self):
        result = [{"title": "test", "excerpt": "test " * 20,
                   "url": "https://en.wikipedia.org/wiki/Test"}]
        self.assertTrue(mod.eligible(result, "test"))
        self.assertFalse(mod.eligible(result, "unrelated specialized observance"))

if __name__ == "__main__":
    unittest.main()
