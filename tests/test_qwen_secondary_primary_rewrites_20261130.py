#!/usr/bin/env python3
"""Verify primary-origin rewrites never bypass source SHA pin or Qwen HOLD."""
import json
import re
import sys
import unittest
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tool"))
import promote_curated_428_fasttrack_bulk_v1 as bulk

YEAR = re.compile(r"(?<!\d)[1-9]\d{2,3}(?!\d)")
EXPECTED = {
    "kz-dfat-national-day": ({"1990", "1991"}, "10-25", "KZ", 4),
    "lk-dfat-national-day": ({"1948"}, "02-04", "LK", 4),
    "mc-dfat-national-day": ({"1949", "1951", "1952"}, "11-19", "MC", 4),
    "mk-dfat-national-day": ({"1991"}, "09-08", "MK", 4),
    "ye-dfat-national-day": ({"1990"}, "05-22", "YE", 5),
}


class SecondaryPrimaryRewriteTest(unittest.TestCase):
    def test_exact_pins_semantic_years_and_canonical_date(self):
        manifest, items = bulk.manifest_records()
        picked = {x["id"]: x for x in items if x["id"] in EXPECTED}
        self.assertEqual(len(picked), 5)
        self.assertNotIn("tl-dfat-national-day", {x["id"] for x in items})
        for id, (years, date, country, cohort) in EXPECTED.items():
            row = bulk.inspect_source(picked[id])
            self.assertTrue(bulk.secondary_qwen_source_rewrite_approved(picked[id], row), id)
            self.assertEqual((row["country"], row["date"], row["cohort"]), (country, date, cohort))
            self.assertEqual(set(row["narratives"]), set(bulk.LANGS))
            self.assertFalse(row["qwenSecondaryDiscovery"]["automaticQwenDraftPublished"])
            for loc, content in row["narratives"].items():
                with self.subTest(id=id, locale=loc):
                    self.assertGreaterEqual(len(content), 165)
                    self.assertEqual(set(YEAR.findall(content)), years)
            self.assertIsNone(row["documentedIntroductionYear"])
            for source in row["sourceEvidence"]:
                self.assertEqual(urlsplit(source["url"]).scheme, "https")

    def test_original_qwen_stays_hold_and_sha_substitution_fails(self):
        _, items = bulk.manifest_records()
        for item in items:
            if item["id"] not in EXPECTED:
                continue
            doc = bulk.inspect_source(item)
            altered = dict(item, sourceBlobSha="0" * 40)
            self.assertFalse(bulk.secondary_qwen_source_rewrite_approved(altered, doc))
            changed = dict(doc, qwenSecondaryDiscovery={})
            self.assertFalse(bulk.secondary_qwen_source_rewrite_approved(item, changed))
            unreviewed = dict(item, sourceReview="AI_SOURCE_SCOPED_PENDING_PER_ID_QA")
            self.assertFalse(bulk.secondary_qwen_source_rewrite_approved(unreviewed, doc))

    def test_gambia_failed_generic_source_is_replaced_and_recovery_pins_sync(self):
        _, items = bulk.manifest_records()
        gm = next(x for x in items if x["id"] == "gm-dfat-national-day")
        src = bulk.inspect_source(gm)
        self.assertTrue(bulk.source_recovery_approved(gm, src))
        self.assertEqual(len(src["sourceEvidence"]), 2)
        self.assertEqual(
            src["sourceEvidence"][1]["url"],
            "https://gambia.gov.gm/gambia-app/about-gambia/country-profile/")
        self.assertNotIn("SOURCE_TOO_GENERIC",
                         bulk.audit_row(src, {"gm-dfat-national-day": {
                             "countries": ["GM"], "recurrenceRules": [
                                 {"kind": "FIXED_DATE", "month": 2, "day": 18}]
                         }})["reviews"])


if __name__ == "__main__":
    unittest.main()
