"""World Days Fast Track 4.3 real-source adapter fail-closed regression."""
from __future__ import annotations

import copy
import unittest

from tool.fasttrack43_world_days_gold_adapter import adapt, sha, MODE, CORE_SHA, source_index_id
from tool.fasttrack_qwen_gold_history import QA, fingerprint
from test_gold_history_qwen_contract import sample, ES


def fixture_review(source):
    entries = []
    for i, row in enumerate(source["records"]):
        entries.append({
            "observanceId": row["observanceId"],
            "sourceSha256": row["researchInputSha256"],
            "sources": row["research"]["sourceUrls"],
            "runtimePublished": False,
            "locales": {"es": {"status": QA, "translation": ES}}
            if i == 0 else {},
        })
    return {
        "schemaVersion": 1,
        "mode": "GOLD_HISTORICAL_STORY_QWEN_100_REVIEW_ONLY",
        "sourceMainSha": "0f343468d99d5f37f8741d9ee839d82189922769",
        "sourceCatalogVersion": "2026.12.01.4",
        "eligibleSourceIds": 100,
        "fourLocaleReadyIds": 0,
        "localePairsPassingQa": 1,
        "runtimePublished": False,
        "publicationAuthorized": False,
        "humanCertified": False,
        "records": entries,
    }


class FastTrack43GoldAdapterTests(unittest.TestCase):
    def test_overlong_app_ids_get_stable_core_keys_without_losing_identity(self):
        raw = ("international-day-of-" + "observance-" * 12)
        key = source_index_id(raw)
        self.assertEqual(len(key), 120)
        self.assertEqual(key, source_index_id(raw))
        self.assertNotEqual(key, source_index_id(raw + "other"))
        self.assertEqual(source_index_id("world-braille-day"), "days.world-braille-day")

    def test_exact_100_source_ids_and_600_locale_slots(self):
        source = sample()
        rows, audit = adapt(source, fixture_review(source))
        self.assertEqual(len(rows), 100)
        self.assertEqual(len({r["id"] for r in rows}), 100)
        self.assertEqual(audit["mode"], MODE)
        self.assertEqual(audit["factoryBaselineSha"], CORE_SHA)
        self.assertEqual(audit["normalizedLocaleSlots"], 600)
        self.assertEqual(audit["originalSourceSlots"], 200)
        self.assertEqual(audit["candidateTranslatedLocaleSlots"], 1)
        self.assertEqual(audit["untranslatedFallbackSlots"], 399)
        self.assertFalse(audit["runtimePublished"])
        self.assertFalse(audit["publicationAuthorized"])
        for row in rows:
            self.assertEqual(set(row["locales"]), {"en", "it", "es", "fr", "de", "pt"})
            self.assertEqual(row["status"], "RESEARCH_ONLY")
            self.assertFalse(row["approvedForRuntime"])
            self.assertTrue(row["rights"]["aiTranslationNotHumanCertified"])

    def test_only_es_pass_is_a_translation_every_other_missing_locale_hold(self):
        source = sample()
        rows, _ = adapt(source, fixture_review(source))
        self.assertEqual(rows[0]["locales"]["es"]["displayState"],
                         "QWEN_STRUCTURAL_QA_NOT_HUMAN_CERTIFIED")
        for lang in ("fr", "de", "pt"):
            self.assertEqual(rows[0]["locales"][lang]["displayState"],
                             "SOURCE_EN_FALLBACK_HOLD")
            self.assertEqual(rows[0]["locales"][lang]["origin"],
                             source["records"][0]["research"]["source"]["en"]["origin"])
        self.assertTrue(rows[0]["rights"]["aiTranslationNotHumanCertified"])

    def test_one_locale_change_reuses_other_five_structural_slots(self):
        source = sample()
        rows, _ = adapt(source, fixture_review(source))
        edited = copy.deepcopy(rows)
        edited[0]["locales"]["es"]["origin"] += " Texto adicional de prueba."
        affected = [(a["id"], locale) for a, b in zip(rows, edited)
                    for locale in ("en", "it", "es", "fr", "de", "pt")
                    if a["locales"][locale] != b["locales"][locale]]
        self.assertEqual(affected, [(rows[0]["id"], "es")])
        self.assertEqual(rows[0]["canonical"], edited[0]["canonical"])
        self.assertNotEqual(sha(rows), sha(edited))

    def test_anniversary_and_wrong_founder_are_not_candidates(self):
        source = sample()
        a = source["records"][1]
        a["observanceId"] += "-anniversary"
        a["research"]["id"] = a["observanceId"]
        a["researchInputSha256"] = fingerprint(a["research"])
        review = fixture_review(source)
        review["records"][1]["locales"]["es"] = {"status": QA, "translation": ES}
        review["records"][2]["locales"]["es"] = {
            "status": QA,
            "translation": dict(ES, promoter=ES["promoter"].replace(
                "La Asamblea General", "La Secretaría General")),
        }
        review["localePairsPassingQa"] = 3
        pinned = copy.deepcopy(review)

        rows, audit = adapt(source, review)
        by_id = {row["canonical"]["observanceId"]: row for row in rows}

        self.assertEqual(audit["archivedStructuralQaLocaleSlots"], 3)
        self.assertEqual(audit["excludedAnniversaryLocaleSlots"], 4)
        self.assertEqual(audit["candidateTranslatedLocaleSlots"], 1)
        self.assertEqual(audit["untranslatedFallbackSlots"], 399)
        self.assertEqual(review, pinned)
        self.assertEqual(by_id["day-000"]["locales"]["es"]["origin"], ES["origin"])
        for rid in (a["observanceId"], "day-002"):
            self.assertEqual(by_id[rid]["locales"]["es"]["displayState"],
                             "SOURCE_EN_FALLBACK_HOLD")
            self.assertFalse(by_id[rid]["approvedForRuntime"])

    def test_rejects_mixed_source_and_forged_pass(self):
        source = sample()
        review = fixture_review(source)
        review["records"][0]["sourceSha256"] = "0"*64
        with self.assertRaisesRegex(ValueError, "mutated founding evidence"):
            adapt(source, review)
        review = fixture_review(source)
        bad = dict(ES, origin=ES["origin"].replace("2018", "2019"))
        review["records"][0]["locales"]["es"]["translation"] = bad
        with self.assertRaisesRegex(ValueError, "FORGED_TRANSLATION_QA"):
            adapt(source, review)


if __name__ == "__main__":
    unittest.main()
