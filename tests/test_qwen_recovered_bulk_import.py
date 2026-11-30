#!/usr/bin/env python3
"""Do not let generic scope HOLD be waived outside exact source-review pins."""
import importlib.util
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tool"))
spec = importlib.util.spec_from_file_location("bulk", ROOT / "tool/promote_curated_428_fasttrack_bulk_v1.py")
bulk = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bulk)
spec2 = importlib.util.spec_from_file_location("gate", ROOT / "tool/validate_qwen_recovered_bulk.py")
gate = importlib.util.module_from_spec(spec2)
spec2.loader.exec_module(gate)


class ScopeGateTests(unittest.TestCase):
    def test_exact_pins_and_bad_ids(self):
        review = gate.source_check()
        self.assertEqual(len(review["records"]), 20)
        self.assertEqual(len(review["holds"]), 10)
        self.assertEqual({x["id"] for x in review["holds"]}, gate.KNOWN_BAD)

    def test_exact_pin_gate_is_fail_closed(self):
        _, items = bulk.manifest_records()
        reviewed = [x for x in items if x["sourceReview"] == "AI_REVIEWED_RECOVERED_PRIMARY_SOURCE_BULK"]
        self.assertEqual(len(reviewed), 20)
        for item in reviewed:
            doc = bulk.inspect_source(item)
            self.assertTrue(bulk.source_recovery_approved(item, doc), item["id"])
            damaged = dict(item, sourceBlobSha="0" * 40)
            self.assertFalse(bulk.source_recovery_approved(damaged, doc))
            changed = dict(doc, scopeDecision={"state": "EXCLUDE", "reason": "UNRELATED"})
            self.assertFalse(bulk.source_recovery_approved(item, changed))

    def test_uganda_portuguese_is_not_a_false_english_copy(self):
        from fasttrack_qwen_recover_originals import quality_native, QA_PASS
        original = ("Uganda celebrates Independence Day on 9 October, remembering "
                    "its independence from British colonial rule in 1962. ") * 4
        pt = ("Uganda comemora o Dia da Independência em 9 de outubro de 1962. "
              "A Assembleia reconhece a soberania nacional e o governo do país. ") * 4
        self.assertEqual(quality_native(original, pt, "pt", "en"), QA_PASS)
        self.assertEqual(quality_native(original, original, "pt", "en"),
                         "HOLD_UNTRANSLATED_SOURCE_COPY")


if __name__ == "__main__":
    unittest.main()
