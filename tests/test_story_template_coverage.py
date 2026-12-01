"""The gold-standard story template audit must not certify generic content."""
import unittest
from tool.report_story_template_coverage import audit, LOCALES

EXCLUDED = ['not-public-' + str(i) for i in range(4)]


def input_records():
    return [
        {
            "id": f"day-{i}" if i < 1001 else EXCLUDED[i - 1001],
            "canonicalTitleEn": f"Day {i}",
            "sources": [{"url": "https://example.org/source"}],
            "authority": {"name": "Originator"},
            "introducedYear": None,
        }
        for i in range(1005)
    ]


def docs():
    return {
        lang: {"entries": [
            {
                "observanceId": r["id"], "status": "AI_CONTEXTUAL_SIX_LOCALE",
                "summary": "Generic overview", "origin": "",
                "whyItMatters": "The topic matters.",
                "waysToTakePart": ["Read source"], "quickFacts": [],
                "hook": "",
            } for r in input_records()
        ]} for lang in LOCALES
    }


class GoldTemplateAuditTests(unittest.TestCase):
    def test_generic_copy_does_not_count_as_historical_founder(self):
        report, queue = audit(
            {"records": input_records(), "datasetVersion": "test"},
            docs(), {"records": []}, EXCLUDED
        )
        self.assertEqual(report["visibleCount"], 1001)
        self.assertEqual(report["allSixEditorialComplete"], 0)
        self.assertEqual(queue["totalResearchLeads"], 1001)
        self.assertEqual(queue["batchCount"], 11)
        self.assertFalse(queue["publicationAuthorized"])
        self.assertEqual(
            report["coverageByLocale"]["it"].get("founderSourceResearched", 0), 0
        )

    def test_original_it_en_research_does_not_imply_six_locale_certification(self):
        ledger = {"records": [{
            "observanceId": "day-0",
            "originResearchStatus": "PRIMARY_RESEARCHED_ORIGIN_IT_EN",
            "runtimeResearchPreviewAllowed": True,
            "primaryResearch": {
                "sourceUrls": ["https://example.org/source"],
                "locale": {loc: {
                    "origin": "Specific origin", "promoter": "Source-backed founder",
                    "purpose": "Historical purpose", "facts": ["Fact from source"],
                } for loc in ("en", "it")},
            },
        }]}
        report, queue = audit(
            {"records": input_records(), "datasetVersion": "test"},
            docs(), ledger, EXCLUDED
        )
        day = report["records"][0]
        self.assertTrue(day["locales"]["it"]["founderSourceResearched"])
        self.assertFalse(day["locales"]["fr"]["founderSourceResearched"])
        self.assertFalse(day["editorialCompleteAllSix"])
        self.assertEqual(queue["totalResearchLeads"], 1001)

    def test_duplicate_locale_ids_fail_closed(self):
        localized = docs()
        localized["en"]["entries"].append(localized["en"]["entries"][0])
        with self.assertRaises(ValueError):
            audit({"records": input_records(), "datasetVersion": "test"},
                  localized, {"records": []}, EXCLUDED)


if __name__ == "__main__":
    unittest.main()
