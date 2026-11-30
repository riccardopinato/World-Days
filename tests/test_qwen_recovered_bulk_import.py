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
        self.assertEqual(len(review["records"]), 26)
        self.assertEqual(len(review["holds"]), 5)
        self.assertEqual({x["id"] for x in review["holds"]}, gate.KNOWN_BAD)

    def test_exact_pin_gate_is_fail_closed(self):
        _, items = bulk.manifest_records()
        reviewed = [x for x in items if x["sourceReview"] == "AI_REVIEWED_RECOVERED_PRIMARY_SOURCE_BULK"]
        self.assertEqual(len(reviewed), 26)
        for item in reviewed:
            doc = bulk.inspect_source(item)
            self.assertTrue(bulk.source_recovery_approved(item, doc), item["id"])
            damaged = dict(item, sourceBlobSha="0" * 40)
            self.assertFalse(bulk.source_recovery_approved(damaged, doc))
            changed = dict(doc, scopeDecision={"state": "EXCLUDE", "reason": "UNRELATED"})
            self.assertFalse(bulk.source_recovery_approved(item, changed))

    def test_institutional_timeline_five_are_eligible_without_generic_url_false_positive(self):
        _, items = bulk.manifest_records()
        ids = {"ki-dfat-national-day", "lc-dfat-national-day",
               "sb-dfat-national-day", "tv-dfat-national-day",
               "vu-dfat-national-day"}
        selected = [item for item in items if item["id"] in ids]
        self.assertEqual(len(selected), 5)
        for item in selected:
            row = bulk.inspect_source(item)
            month, day = map(int, row["date"].split("-"))
            catalog = {item["id"]: {
                "countries": [row["country"]],
                "recurrenceRules": [{"kind": "FIXED_DATE", "month": month, "day": day}],
            }}
            self.assertTrue(bulk.source_recovery_approved(item, row))
            self.assertNotIn("SOURCE_TOO_GENERIC",
                             bulk.audit_row(row, catalog)["reviews"], item["id"])
            locale_lookup = {loc: {item["id"]: {"status": bulk.CONTEXT}}
                             for loc in bulk.LANGS}
            state, details = bulk.decisions_for_record(
                row, item, catalog, locale_lookup, {item["id"]: row["cohort"]})
            self.assertEqual(state, "AI_EDITORIAL_REVIEWED_READY_FOR_APP_IMPORT",
                             (item["id"], details))

            # A different institution with an equally short /history path
            # never inherits the exception.
            other = dict(row, sourceEvidence=[dict(row["sourceEvidence"][0],
                                                 url="https://unrelated.example/history")])
            self.assertIn("SOURCE_TOO_GENERIC",
                          bulk.audit_row(other, catalog)["reviews"])

    def test_five_source_revisions_preserve_institutions_geography_and_dates(self):
        # Regression for factual/linguistic corruption found by PR #241 review.
        expected = {
            "ki": ("1979", "Commonwealth"),
            "lc": ("1979", "Commonwealth"),
            "sb": ("1978", "Commonwealth"),
            "tv": ("1978", "Commonwealth"),
            "vu": ("1980", "Commonwealth"),
        }
        prohibited = (
            "Association des Nations d'Australie", "Konföderation",
            "Islas Neves", "Nuove Isole Havane", "Ilhas Neves",
            "arcoíris de muchas islas", "um arrecife pacífico",
            "Pazifikkönigreich", "British-Malay",
        )
        for country, (year, institution) in expected.items():
            src = bulk.load(ROOT / "data/editorial/waves/curated_428_wave02_sources" /
                            f"fasttrack_bulk_{country}-dfat-national-day.json")
            self.assertEqual(set(src["narratives"]), set(bulk.LANGS))
            self.assertEqual({year}, set(bulk.YEAR.findall(src["narratives"]["en"])))
            for locale, body in src["narratives"].items():
                with self.subTest(country=country, locale=locale):
                    self.assertIn(year, body)
                    self.assertIn(institution, body)
                    self.assertFalse(any(bad.casefold() in body.casefold()
                                         for bad in prohibited))
            if country == "vu":
                expected_terms = {"en": "condominium", "it": "condominio",
                                  "es": "condominio", "fr": "condominium",
                                  "de": "Kondominium", "pt": "condomínio"}
                for locale, word in expected_terms.items():
                    self.assertIn(word.casefold(),
                                  src["narratives"][locale].casefold())


    def test_equatorial_guinea_and_guatemala_no_country_or_year_drift(self):
        expected = {
            "gq": {
                "year": {"1968"},
                "country": {
                    "en": "Equatorial Guinea", "it": "Guinea Equatoriale",
                    "es": "Guinea Ecuatorial", "fr": "Guinée équatoriale",
                    "de": "Äquatorialguinea", "pt": "Guiné Equatorial",
                },
            },
            "gt": {
                "year": {"1821", "1823"},
                "country": {lang: "Guatemala" for lang in bulk.LANGS},
            },
        }
        for country, requirements in expected.items():
            src = bulk.load(ROOT / "data/editorial/waves/curated_428_wave02_sources" /
                            f"fasttrack_bulk_{country}-dfat-national-day.json")
            for locale, body in src["narratives"].items():
                with self.subTest(country=country, locale=locale):
                    self.assertIn(requirements["country"][locale].casefold(),
                                  body.casefold())
                    self.assertEqual(set(bulk.YEAR.findall(body)),
                                     requirements["year"])
                    self.assertNotIn("Ecuador", body)
                    if country == "gt" and locale == "fr":
                        self.assertNotIn("la Guinée", body)
            self.assertEqual(len(src["sourceEvidence"]), 2)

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
