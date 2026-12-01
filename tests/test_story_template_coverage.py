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
        self.assertEqual(queue["workLanes"]["RESEARCH_NEW_SOURCE_HISTORY"],1001)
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


    def test_existing_six_locale_source_fields_are_counted_only_when_pinned(self):
        def source_row(permitted):
            return {"observanceId": "day-0",
                    "originResearchStatus": "PRIMARY_RESEARCHED_ORIGIN_IT_EN",
                    "runtimeResearchPreviewAllowed": True,
                    "sourceStructuredLocaleCodes": permitted,
                    "primaryResearch": {
                        "sourceUrls": ["https://example.org/source"],
                        "locale": {loc: {
                            "origin": f"Individually documented historical origin {loc}",
                            "promoter": f"Source-named founding institution {loc}",
                            "purpose": f"Source-specific purpose {loc}",
                            "facts": [f"Documented fact {loc}"],
                        } for loc in LOCALES},
                    }}
        published = docs()
        for loc in LOCALES:
            published[loc]["entries"][0].update({
                "status": "AI_SOURCE_REVIEWED_SIX_LOCALE",
                "hook": "A unique origin",
                "summary": "Detailed story",
                "quickFacts": ["Source fact"],
            })
        without_gate, _ = audit(
            {"records": input_records(), "datasetVersion": "test"},
            published, {"records": [source_row(["en","it"])]}, EXCLUDED
        )
        self.assertFalse(without_gate["records"][0]["editorialCompleteAllSix"])
        self.assertFalse(without_gate["records"][0]["locales"]["es"]["founderSourceResearched"])
        with_gate, queue = audit(
            {"records": input_records(), "datasetVersion": "test"},
            published, {"records": [source_row(list(LOCALES))]}, EXCLUDED
        )
        self.assertTrue(with_gate["records"][0]["editorialCompleteAllSix"])
        self.assertEqual(with_gate["allSixEditorialComplete"], 1)
        self.assertEqual(with_gate["allSixSourceLinkedHistoricalOrigins"], 1)
        self.assertEqual(queue["totalResearchLeads"], 1000)
        self.assertEqual(queue["workLanes"]["RESEARCH_NEW_SOURCE_HISTORY"], 1000)

    def test_researched_bilingual_origins_are_prioritized_before_unknown_origins(self):
        ledger = {"records": [{
            "observanceId": "day-899",
            "originResearchStatus": "PRIMARY_RESEARCHED_ORIGIN_IT_EN",
            "runtimeResearchPreviewAllowed": True,
            "sourceStructuredLocaleCodes": ["en", "it"],
            "primaryResearch": {
                "sourceUrls": ["https://example.org/source"],
                "locale": {
                    lang: {"origin": "Historical", "promoter": "Founder",
                           "purpose": "Purpose", "facts": ["Fact"]}
                    for lang in ("en", "it")
                },
            },
        }]}
        _, queue = audit({"records": input_records(), "datasetVersion": "test"},
                         docs(), ledger, EXCLUDED)
        self.assertEqual(queue["batches"][0]["records"][0]["observanceId"], "day-899")
        self.assertEqual(queue["batches"][0]["records"][0]["workLane"],
                         "TRANSLATE_EXISTING_SOURCE_HISTORY")
        self.assertEqual(queue["workLanes"]["TRANSLATE_EXISTING_SOURCE_HISTORY"], 1)

    def test_duplicate_locale_ids_fail_closed(self):
        localized = docs()
        localized["en"]["entries"].append(localized["en"]["entries"][0])
        with self.assertRaises(ValueError):
            audit({"records": input_records(), "datasetVersion": "test"},
                  localized, {"records": []}, EXCLUDED)


if __name__ == "__main__":
    unittest.main()
