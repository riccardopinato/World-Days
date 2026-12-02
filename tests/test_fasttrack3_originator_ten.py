#!/usr/bin/env python3
"""FastTrack 3 NGO 10 source-bound admissions and one held PDF originator."""
import json
import sys
import unittest
from copy import deepcopy
from datetime import date, timedelta
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"tool"))
from fasttrack3_originator_ten import transform, validate_source, LANGS, article, canonical
S=json.loads((ROOT/"data/intake/fasttrack3_originator_ngo11_20261201.json").read_text(encoding="utf-8"))
L=json.loads((ROOT/"data/editorial/admissions/fasttrack3_originator_ten_20261201.json").read_text(encoding="utf-8"))

def fake_docs():
    records=[{"id":f"legacy-{n}","canonicalTitleEn":f"Legacy {n}",
              "aliases":[],"localizedTitles":{}} for n in range(954)]
    dates=[date(2026,1,1)+timedelta(days=k) for k in range(365)]
    return {"official_core.json":{"datasetVersion":"2026.12.01.2","records":records},
      "occurrences_2026.json":{"dateIndex":[{"date":d.isoformat(),
           "observanceIds":[]} for d in dates],"occurrences":[]},
      "origin_review_index.json":{"records":[{"observanceId":r["id"],
          "originResearchStatus":"LEGACY","sourceTiers":[]} for r in records]},
      **{f"editorial_{l}.json":{"entryCount":954,"entries":[
          {"observanceId":r["id"]} for r in records]} for l in LANGS}}

class OriginatorCohortTests(unittest.TestCase):
    def test_exact_pinned_10_admissions_and_one_hold(self):
        rows=validate_source(S,L)
        self.assertEqual(len(rows),10)
        self.assertEqual(L["heldIds"],["international-cat-day"])
        self.assertEqual(len({r["id"] for r in rows}),10)
        for row in rows:
            self.assertEqual(set(row["localizedTitles"]),set(LANGS))
            self.assertEqual(set(row["editorialDrafts"]),set(LANGS))
            self.assertIn(row["authority"]["officiality"],
                          {"RECOGNIZED_NGO","RECOGNIZED_INSTITUTIONAL"})
            for lang in LANGS:
                self.assertEqual(article(row,lang)["origin"],row["editorialDrafts"][lang])
                self.assertEqual(canonical(row)["sources"][0]["tier"],"D_ORIGINATOR")

    def test_additive_954_to_964_preserves_every_legacy_id(self):
        original=fake_docs()
        oldcopy=deepcopy(original)
        output,inserted=transform(original,S,L)
        self.assertEqual(original,oldcopy)
        self.assertEqual(inserted,10)
        self.assertEqual(len(output["official_core.json"]["records"]),964)
        self.assertEqual(output["official_core.json"]["datasetVersion"],"2026.12.01.3")
        self.assertEqual(len(output["origin_review_index.json"]["records"]),964)
        self.assertEqual(len(output["occurrences_2026.json"]["occurrences"]),10)
        for lang in LANGS:
            self.assertEqual(output[f"editorial_{lang}.json"]["entryCount"],964)
        again,count=transform(output,S,L)
        self.assertEqual(count,0)
        self.assertEqual(again,output)
        self.assertNotIn("international-cat-day",
              [r["id"] for r in output["official_core.json"]["records"]])

    def test_wrong_date_or_authority_fails_closed(self):
        changed=deepcopy(S)
        next(r for r in changed["records"] if r["id"]=="world-kidney-day")["dateVectors"]["2027"]="2027-03-12"
        with self.assertRaisesRegex(ValueError,"annual vectors wrong"):
            validate_source(changed,L)
        changed=deepcopy(S)
        next(r for r in changed["records"] if r["id"]=="world-rhino-day")["authority"]["officiality"]="OFFICIAL_UN"
        with self.assertRaisesRegex(ValueError,"officiality falsely claimed"):
            validate_source(changed,L)

    def test_ledger_disallows_unreviewed_cat_and_mismatched_sha(self):
        changed=deepcopy(L);changed["heldIds"]=[]
        with self.assertRaisesRegex(ValueError,"partition mismatch"):
            validate_source(S,changed)
        changed=deepcopy(L);changed["sourceGitBlobSha"]="0"*40
        with self.assertRaisesRegex(ValueError,"blob changed"):
            validate_source(S,changed)

    def test_semantic_duplicate_detection(self):
        original=fake_docs()
        original["official_core.json"]["records"][0]["localizedTitles"]={"it":"Giornata mondiale del rene"}
        with self.assertRaisesRegex(ValueError,"translated alias already in catalog"):
            transform(original,S,L)

if __name__=="__main__":
    unittest.main()
