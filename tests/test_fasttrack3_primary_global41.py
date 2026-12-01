#!/usr/bin/env python3
"""FastTrack 3 full +41 originator cohort: stable identity, replay, semantics."""
import json
import sys
import unittest
from copy import deepcopy
from datetime import date, timedelta
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"tool"))
from fasttrack3_primary_global41 import transform, validate_source, LANGS, article, canonical
S=json.loads((ROOT/"data/intake/fasttrack3_primary_global41_20261201.json").read_text(encoding="utf-8"))
L=json.loads((ROOT/"data/editorial/admissions/fasttrack3_primary_global41_admission_20261201.json").read_text(encoding="utf-8"))

def fake_docs():
    records=[{"id":f"legacy-{n}","canonicalTitleEn":f"Historical {n}",
              "aliases":[],"localizedTitles":{}} for n in range(964)]
    dates=[date(2026,1,1)+timedelta(days=n) for n in range(365)]
    return {"official_core.json":{"datasetVersion":"2026.12.01.3","records":records},
      "occurrences_2026.json":{"dateIndex":[{"date":d.isoformat(),
           "observanceIds":[]} for d in dates],"occurrences":[]},
      "origin_review_index.json":{"records":[{"observanceId":r["id"],
          "originResearchStatus":"LEGACY","sourceTiers":[]} for r in records]},
      **{f"editorial_{l}.json":{"entryCount":964,"entries":[
          {"observanceId":r["id"]} for r in records]} for l in LANGS}}

class Global41AdmissionTests(unittest.TestCase):
    def test_exact_pinned_41_new_admissions(self):
        rows=validate_source(S,L)
        self.assertEqual(len(rows),41)
        self.assertEqual(L["heldIds"],[])
        self.assertEqual(len({r["id"] for r in rows}),41)
        self.assertEqual(set(r["id"] for r in rows),set(L["acceptedIds"]))
        for row in rows:
            self.assertEqual(set(row["localizedTitles"]),set(LANGS))
            self.assertEqual(set(row["editorialDrafts"]),set(LANGS))
            self.assertIn(row["authority"]["officiality"],
                          {"RECOGNIZED_NGO","RECOGNIZED_INSTITUTIONAL"})
            for lang in LANGS:
                self.assertEqual(article(row,lang)["origin"],row["editorialDrafts"][lang])
                self.assertEqual(canonical(row)["sources"][0]["tier"],"D_ORIGINATOR")

    def test_additive_964_to_1005_preserves_legacy_and_replays_idempotently(self):
        original=fake_docs()
        oldcopy=deepcopy(original)
        output,inserted=transform(original,S,L)
        self.assertEqual(original,oldcopy)
        self.assertEqual(inserted,41)
        self.assertEqual(len(output["official_core.json"]["records"]),1005)
        self.assertEqual(output["official_core.json"]["datasetVersion"],"2026.12.01.4")
        self.assertEqual(len(output["origin_review_index.json"]["records"]),1005)
        self.assertEqual(len(output["occurrences_2026.json"]["occurrences"]),41)
        for lang in LANGS:
            self.assertEqual(output[f"editorial_{lang}.json"]["entryCount"],1005)
        replay,n=transform(output,S,L)
        self.assertEqual(n,0)
        self.assertEqual(replay,output)

    def test_wrong_date_rule_and_fabricated_un_authority_fail_closed(self):
        wrong=deepcopy(S)
        next(x for x in wrong["records"] if x["id"]=="world-veterinary-day")["dateVectors"]["2027"]="2027-04-25"
        with self.assertRaisesRegex(ValueError,"annual vectors wrong"):
            validate_source(wrong,L)
        wrong=deepcopy(S)
        next(x for x in wrong["records"] if x["id"]=="world-brain-day")["authority"]["officiality"]="OFFICIAL_UN"
        with self.assertRaisesRegex(ValueError,"officiality falsely claimed"):
            validate_source(wrong,L)

    def test_untrusted_or_changed_source_blob_rejected(self):
        wrong=deepcopy(L);wrong["sourceGitBlobSha"]="f"*40
        with self.assertRaisesRegex(ValueError,"blob changed"):
            validate_source(S,wrong)
        wrong=deepcopy(L);wrong["heldIds"]=["world-ranger-day"]
        with self.assertRaisesRegex(ValueError,"partition mismatch"):
            validate_source(S,wrong)

    def test_multilingual_title_and_prior_id_collisions_are_blocked(self):
        docs=fake_docs()
        docs["official_core.json"]["records"][0]["localizedTitles"]={"it":"Giornata mondiale della vista"}
        with self.assertRaisesRegex(ValueError,"translated alias already in catalog"):
            transform(docs,S,L)
        docs=fake_docs()
        docs["official_core.json"]["records"][0]["id"]="world-gorilla-day"
        with self.assertRaisesRegex(ValueError,"partial prior campaign import"):
            transform(docs,S,L)

if __name__=="__main__":
    unittest.main()
