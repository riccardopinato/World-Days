#!/usr/bin/env python3
"""FastTrack IA 3.0 admission: two identities; fail-closed on duplicate/date/locales."""
import json
import sys
import unittest
from copy import deepcopy
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tool"))
from publish_admitted_institutional_delta import plan, apply, LANGS, verify_replay, fingerprint

SOURCE = json.loads((ROOT / "data/intake/fasttrack_ia3_unesco_new_two_20261201.json").read_text(encoding="utf-8"))
LEDGER = json.loads((ROOT / "data/editorial/admissions/fasttrack_ia3_unesco_two_admission_20261201.json").read_text(encoding="utf-8"))


def base():
    """Minimal complete historical shape with 947 stable placeholder IDs."""
    records = [{
        "id": f"legacy-{n}", "canonicalTitleEn": f"Legacy {n}",
        "aliases": [], "localizedTitles": {}, "sources": []
    } for n in range(947)]
    idx = {"2026-02-09": ["legacy-0"], "2026-03-21": ["legacy-1"]}
    cal = {"occurrences": [], "dateIndex": [
        {"date": dt, "observanceIds": owners} for dt, owners in idx.items()]}
    locales = {x: {"entryCount":947, "entries": [
        {"observanceId": rec["id"]} for rec in records]} for x in LANGS}
    origin = {"recordCount":947, "sourceCatalogCount":947,
        "records":[{"observanceId": rec["id"], "originResearchStatus":
                    "SOURCE_INDEX_ONLY_ORIGIN_NOT_RESEARCHED",
                    "sourceTiers":[]} for rec in records]}
    return {"records": records, "datasetVersion":"2026.11.30.62"}, cal, locales, origin


class AdmissionTests(unittest.TestCase):
    def test_explicit_two_unesco_records_have_complete_locales_and_dates(self):
        accepted = plan(base()[0], SOURCE, LEDGER)
        self.assertEqual(len(accepted), 2)
        self.assertEqual({x["id"] for x in accepted}, set(LEDGER["acceptedIds"]))
        for row in accepted:
            self.assertEqual(set(row["localizedTitles"]), set(LANGS))
            self.assertEqual(set(row["editorialDrafts"]), set(LANGS))
            self.assertEqual(row["introducedYear"], 2025)

    def test_original_947_never_mutated_and_new_origin_is_source_labeled(self):
        cat, occurrence, locales, origin = base()
        original = deepcopy(cat)
        cat2, occ2, ed2, origin2, receipt = apply(
            cat, occurrence, locales, origin, SOURCE, LEDGER)
        self.assertEqual(cat, original)
        self.assertEqual(len(cat2["records"]), 949)
        self.assertEqual(len(origin2["records"]), 949)
        self.assertEqual(len(occ2["occurrences"]), 2)
        self.assertEqual(receipt["visibleAfterScopeExclusion"], 945)
        self.assertEqual(receipt["newAdmitted"], 2)
        self.assertFalse(receipt["storePublished"])
        for lang in LANGS:
            self.assertEqual(len(ed2[lang]["entries"]), 949)
            self.assertEqual(ed2[lang]["entries"][:947], locales[lang]["entries"])
            self.assertEqual({x["status"] for x in ed2[lang]["entries"][947:]},
                             {"AI_SOURCE_REVIEWED_SIX_LOCALE"})

    def test_fail_closed_duplicate_identity(self):
        cat = base()[0]
        cat["records"][0]["id"] = "world-greek-language-day"
        with self.assertRaisesRegex(ValueError, "duplicate canonical ID"):
            plan(cat, SOURCE, LEDGER)

    def test_fail_closed_wrong_date_and_missing_locale(self):
        changed = deepcopy(SOURCE)
        changed["records"][0]["dateVectors"]["2027"] = "2027-02-10"
        with self.assertRaisesRegex(ValueError, "date rule conflict"):
            plan(base()[0], changed, LEDGER)
        changed = deepcopy(SOURCE)
        del changed["records"][0]["editorialDrafts"]["pt"]
        with self.assertRaisesRegex(ValueError, "missing localized content"):
            plan(base()[0], changed, LEDGER)

    def test_fail_closed_when_research_input_tries_to_authorize_itself(self):
        changed = deepcopy(SOURCE)
        changed["publicationAuthorized"] = True
        with self.assertRaisesRegex(ValueError, "untrusted or altered"):
            plan(base()[0], changed, LEDGER)
        ledger = deepcopy(LEDGER)
        ledger["appCatalogAdmissionAuthorized"] = False
        with self.assertRaisesRegex(ValueError, "explicit admission"):
            plan(base()[0], SOURCE, ledger)


    def test_strict_replay_idempotence_and_corpus_drift_block(self):
        cat, occ, locale, origin, receipt = apply(*base(), SOURCE, LEDGER)
        receipt["researchSha256"] = fingerprint(SOURCE)
        receipt["admissionSha256"] = fingerprint(LEDGER)
        self.assertEqual(verify_replay(cat, occ, locale, origin, SOURCE, LEDGER, receipt),
                         receipt)
        broken = deepcopy(locale)
        broken["fr"]["entries"][-1]["origin"] = "DRIFT"
        with self.assertRaisesRegex(ValueError, "text drift"):
            verify_replay(cat, occ, broken, origin, SOURCE, LEDGER, receipt)
        tampered = deepcopy(SOURCE)
        tampered["records"][0]["editorialDrafts"]["it"] += " Nuova modifica."
        with self.assertRaisesRegex(ValueError, "fingerprint/count drift"):
            verify_replay(cat, occ, locale, origin, tampered, LEDGER, receipt)



if __name__ == "__main__":
    unittest.main()
