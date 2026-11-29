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

    def test_queue_size_tracks_current_runtime_not_historical_173(self):
        with tempfile.TemporaryDirectory() as td, patch.object(mod, "OUT", Path(td) / "candidates.json"), patch.object(mod, "title_index", return_value={}):
            q = self.queue()
            q["records"].pop()
            q["pendingCount"] = 172
            self.assertEqual(mod.process(q, 1, FakeModel(), lambda _: []), 1)
            self.assertEqual(len(json.loads(mod.OUT.read_text())["records"]), 1)

    def test_transient_research_failure_is_retryable_without_duplicate_records(self):
        with tempfile.TemporaryDirectory() as td, patch.object(mod, "OUT", Path(td) / "candidates.json"), patch.object(mod, "title_index", return_value={}):
            q = self.queue()
            def offline(_):
                raise ConnectionError("temporary source outage")
            self.assertEqual(mod.process(q, 1, FakeModel(), offline), 1)
            first = json.loads(mod.OUT.read_text())["records"]
            self.assertEqual(first[0]["status"], "HOLD_RESEARCH_OR_MODEL_ERROR")
            self.assertEqual(first[0]["attempts"], 1)
            def online(title):
                return [{"url": "https://en.wikipedia.org/wiki/Test", "title": title,
                         "excerpt": "Testing facts " * 24}]
            self.assertEqual(mod.process(q, 1, FakeModel(), online), 1)
            rows = json.loads(mod.OUT.read_text())["records"]
            self.assertEqual(len(rows), 1)
            self.assertEqual(rows[0]["attempts"], 2)
            self.assertEqual(rows[0]["status"], "DRAFT_REQUIRES_INSTITUTIONAL_FACT_CHECK_AND_NATIVE_LANGUAGE")
            self.assertEqual(mod.process(q, 1, FakeModel(), online), 1)
            self.assertEqual(len(json.loads(mod.OUT.read_text())["records"]), 2)

    def test_retry_exhaustion_does_not_infinite_loop(self):
        with tempfile.TemporaryDirectory() as td, patch.object(mod, "OUT", Path(td) / "candidates.json"), patch.object(mod, "title_index", return_value={}):
            q = self.queue()
            def offline(_):
                raise ConnectionError("persistent outage")
            for _ in range(3):
                self.assertEqual(mod.process(q, 1, FakeModel(), offline), 1)
            first = json.loads(mod.OUT.read_text())["records"][0]
            self.assertEqual(first["status"], "HOLD_RESEARCH_OR_MODEL_ERROR_RETRY_EXHAUSTED")
            self.assertEqual(first["attempts"], 3)
            self.assertEqual(mod.process(q, 1, FakeModel(), offline), 1)
            rows = json.loads(mod.OUT.read_text())["records"]
            self.assertEqual(len(rows), 2)
            self.assertEqual(rows[0]["attempts"], 3)

    def test_multi_item_batch_after_retry_keeps_title_index_mapping(self):
        with tempfile.TemporaryDirectory() as td, patch.object(mod, "OUT", Path(td) / "candidates.json"), patch.object(mod, "title_index", return_value={}):
            q = self.queue()
            def offline(_):
                raise ConnectionError("temporary network outage")
            self.assertEqual(mod.process(q, 1, FakeModel(), offline), 1)
            def online(title):
                return [{"url": "https://en.wikipedia.org/wiki/Test", "title": title,
                         "excerpt": "Testing facts " * 24}]
            self.assertEqual(mod.process(q, 3, FakeModel(), online), 3)
            rows = json.loads(mod.OUT.read_text())["records"]
            self.assertEqual(len(rows), 3)
            self.assertEqual(len({r["id"] for r in rows}), 3)
            self.assertEqual(rows[0]["attempts"], 2)
            self.assertTrue(all(r["status"] == "DRAFT_REQUIRES_INSTITUTIONAL_FACT_CHECK_AND_NATIVE_LANGUAGE" for r in rows))


    def test_published_id_is_retired_without_erasing_research_or_blocking_batches(self):
        with tempfile.TemporaryDirectory() as td, patch.object(mod, "OUT", Path(td) / "candidates.json"), patch.object(mod, "title_index", return_value={}):
            q = self.queue()
            def research(title):
                return [{"url": "https://en.wikipedia.org/wiki/Test", "title": title,
                         "excerpt": "Testing facts " * 24}]
            self.assertEqual(mod.process(q, 4, FakeModel(), research), 4)
            previous = json.loads(mod.OUT.read_text())["records"]
            retired_id = previous[0]["id"]
            # The published story no longer occurs in the authoritative queue.
            q["records"] = [r for r in q["records"] if r["id"] != retired_id]
            q["pendingCount"] = len(q["records"])
            self.assertEqual(mod.process(q, 1, FakeModel(), research), 1)
            rows = json.loads(mod.OUT.read_text())["records"]
            self.assertEqual(rows[0]["id"], retired_id)
            self.assertTrue(rows[0]["retiredFromQueue"])
            self.assertIn("draft", rows[0])
            self.assertEqual(len(rows), 5)
            self.assertEqual(mod.process(q, 1, FakeModel(), research), 1)
            final = json.loads(mod.OUT.read_text())["records"]
            self.assertEqual(sum(r.get("retiredFromQueue") is True for r in final), 1)


if __name__ == "__main__":
    unittest.main()
