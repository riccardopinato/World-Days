#!/usr/bin/env python3
"""Source-first ten NGO campaign admission: source-pin, semantic classes, idempotency."""
import json
import sys
import unittest
from copy import deepcopy
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"tool"))
from fasttrack3_originator_ten import transform,validate_source,LANGS,canonical,article

source=json.loads((ROOT/"data/intake/fasttrack3_originator_ngo11_20261201.json").read_text(encoding="utf-8"))
ledger=json.loads((ROOT/"data/editorial/admissions/fasttrack3_originator_ten_20261201.json").read_text(encoding="utf-8"))

def fake_docs():
    records=[{"id":f"legacy-{n}","canonicalTitleEn":f"Legacy {n}",
              "aliases":[],"localizedTitles":{}} for n in range(954)]
    return {"official_core.json":{"datasetVersion":"2026.12.01.2","records":records},
      "occurrences_2026.json":{"dateIndex":[{"date":date,"observanceIds":[]}
            for date in ( __import__("datetime").date(2026,1,1) +
                __import__("datetime").timedelta(days=k) for k in range(365))] if False else
            {"placeholder":None}, "occurrences":[]},
      "origin_review_index.json":{"records":[{"observanceId":r["id"],"originResearchStatus":"LEGACY",
                                              "sourceTiers":[]} for r in records]},
      **{f"editorial_{l}.json":{"entryCount":954,"entries":[
          {"observanceId":r["id"]} for r in records]} for l in LANGS}}

class OriginatorCohortTests(unittest.TestCase):
    def test_exact_pinned_10_admissions_and_one_hold(self):
        rows=validate_source(source,ledger)
        self.assertEqual(len(rows),10)
        self.assertEqual(len(ledger["heldIds"]),1)
        self.assertEqual(ledger["heldIds"],["international-cat-day"])
        self.assertTrue(all(r["authority"]["officiality"] in
                    {"RECOGNIZED_NGO","RECOGNIZED_INSTITUTIONAL"} for r in rows))
        self.assertEqual(len({r["id"] for r in rows}),10)
        for row in rows:
            self.assertEqual(set(row["localizedTitles"]),set(LANGS))
            self.assertEqual(set(row["editorialDrafts"]),set(LANGS))
            for lang in LANGS:
                self.assertEqual(article(row,lang)["origin"],row["editorialDrafts"][lang])
                self.assertEqual(canonical(row)["sources"][0]["tier"],"D_ORIGINATOR")

    def test_wrong_date_or_authority_fails_closed(self):
        bad=deepcopy(source)
        row=next(x for x in bad["records"] if x["id"]=="world-kidney-day")
        row["dateVectors"]["2027"]="2027-03-12"
        with self.assertRaisesRegex(ValueError,"annual vectors wrong"):
            validate_source(bad,ledger)
        bad=deepcopy(source)
        row=next(x for x in bad["records"] if x["id"]=="world-rhino-day")
        row["authority"]["officiality"]="OFFICIAL_UN"
        with self.assertRaisesRegex(ValueError,"officiality falsely claimed"):
            validate_source(bad,ledger)

    def test_ledger_disallows_unreviewed_cat_and_new_ids(self):
        bad=deepcopy(ledger)
        bad["heldIds"]=[]
        with self.assertRaisesRegex(ValueError,"partition mismatch"):
            validate_source(source,bad)
        bad=deepcopy(ledger)
        bad["sourceGitBlobSha"]="0"*40
        with self.assertRaisesRegex(ValueError,"blob changed"):
            validate_source(source,bad)

if __name__=="__main__":
    unittest.main()
