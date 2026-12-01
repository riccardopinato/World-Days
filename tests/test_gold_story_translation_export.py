"""Translation source export: never auto-author original founding information."""
import unittest
from tool.export_gold_story_translation_wave import export


def stub(i, ready=True):
    id_ = f"day-{i}"
    research = {
        "reviewedAt": "2026-11-12",
        "sourceUrls": ["https://www.un.org/en/test"],
        "introducedYear": None,
        "firstObservedYear": None,
        "locale": {language: {
            "heading": "A verified historical milestone",
            "origin": "Specific founding act recorded by the source.",
            "promoter": "The founding organization is named by the source.",
            "purpose": "A documented goal of this annual observance.",
            "facts": ["Documented fact one", "Documented fact two"],
        } for language in ("en", "it")}
    }
    return {
        "observanceId": id_, "originResearchStatus": "PRIMARY_RESEARCHED_ORIGIN_IT_EN",
        "sourceStructuredLocaleCodes": ["en", "it"] if ready else ["en", "it", "es", "fr", "de", "pt"],
        "primaryResearch": research
    }


class GoldTranslationExportTests(unittest.TestCase):
    def fixtures(self):
        ledger = {"records": [stub(i) for i in range(110)]}
        queue = {"batches": [{
            "records": [{"observanceId": f"day-{i}",
                         "workLane": "TRANSLATE_EXISTING_SOURCE_HISTORY"}
                        for i in range(110)]
        }]}
        core = {"datasetVersion": "test", "records": [
            {"id": f"day-{i}", "canonicalTitleEn": f"Test Day {i}"}
            for i in range(110)
        ]}
        return ledger, queue, core

    def test_exact_100_source_researched_400_language_tasks_no_publication(self):
        a,b,c = self.fixtures()
        doc = export(a,b,c)
        self.assertEqual(doc["recordCount"], 100)
        self.assertEqual(doc["localeTasks"], 400)
        self.assertFalse(doc["publicationAuthorized"])
        self.assertFalse(doc["modelAlreadyExecuted"])
        self.assertEqual(len({x["observanceId"] for x in doc["records"]}), 100)
        self.assertTrue(all(not x["translationDrafts"] for x in doc["records"]))
        self.assertEqual(doc, export(a,b,c))

    def test_pretranslated_or_missing_source_is_rejected(self):
        a,b,c = self.fixtures()
        a["records"][0] = stub(0, ready=False)
        with self.assertRaisesRegex(ValueError, "already translated"):
            export(a,b,c)
        a,b,c = self.fixtures()
        a["records"][0]["primaryResearch"] = None
        with self.assertRaisesRegex(ValueError, "missing research evidence"):
            export(a,b,c)

    def test_duplicates_block(self):
        a,b,c = self.fixtures()
        b["batches"][0]["records"][1]["observanceId"] = "day-0"
        with self.assertRaisesRegex(ValueError, "duplicate research eligibility"):
            export(a,b,c)


if __name__ == "__main__":
    unittest.main()
