#!/usr/bin/env python3
"""Check that source-first recovery is bulk, incremental and never auto-publishes."""
import importlib.util
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "tool" / "fasttrack_qwen_recover_originals.py"
sys.path.insert(0, str(SCRIPT.parent))
spec = importlib.util.spec_from_file_location("recover_originals", SCRIPT)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

BASE_EVIDENCE = {
    "url": "https://parliament.gov.gy/about-parliament/history-of-parliament",
    "claim": "Parliament documents the 23 February 1970 legal transition to a republican constitutional order in Guyana.",
    "verificationStatus": "PRIMARY_INSTITUTIONAL_WEB_REVIEW",
    "documentLocale": "en",
    "sourceRelation": "DIRECT_NATIVE_LANGUAGE_DOCUMENT",
}
ORIGINAL = ("Guyana became a republic on 23 February 1970, replacing the monarchy "
            "with a republican head of state. The change followed an earlier "
            "achievement of independence, and it remains distinct from the "
            "constitutional transition. National observances recall that "
            "republican milestone rather than confusing the two dates. " * 3)
TRANSLATIONS = {
    "it": "La Guyana divenne una repubblica il 23 febbraio 1970, e durante quella fase cambiò il suo ordinamento costituzionale in una data diversa dall'indipendenza. " * 3,
    "es": "Durante la transformación constitucional de Guyana, el 23 de febrero de 1970 se estableció una república. Esta fecha recuerda un momento distinto de la independencia anterior. " * 3,
    "fr": "Cette transformation constitutionnelle de la Guyane s'est produite le 23 février 1970 et elle rappelle une étape différente de l'indépendance du pays. " * 3,
    "de": "Die Republik Guyana wurde am 23. Februar 1970 gegründet und ersetzte die Monarchie als Staatsform. Die historische Feier erinnert an eine andere Entwicklung als die Unabhängigkeit. " * 3,
    "pt": "A Guiana tornou-se uma república em 23 de fevereiro de 1970, quando esta mudança constitucional ocorreu. A data recorda um marco diferente da independência anterior. " * 3,
}


def row(id="gy-dfat-national-day"):
    return {"id": id, "originalKind": "ORIGINAL_EDITORIAL_SYNTHESIS",
            "country": "Guyana", "date": "02-23", "originalLocale": "en",
            "original": ORIGINAL, "translations": {}, "runtimePublished": False,
            "sourceEvidence": [dict(BASE_EVIDENCE)]}


def catalog():
    return {"records": [{"id": "gy-dfat-national-day", "country": "GY",
                         "canonicalTitleEn": "Republic Day — Guyana",
                         "recurrenceRules": [{"kind": "FIXED_DATE", "month": 2, "day": 23}]}]}


def queue():
    return {"pendingCount": 1, "records": [{"id": "gy-dfat-national-day", "original": ORIGINAL}]}


def pilot():
    # 36 distinct IDs mimics the immutable source-original pilot's canonical count.
    a = [row()]
    for i in range(35):
        q = row(f"example-{i:02d}")
        q["sourceEvidence"] = [dict(BASE_EVIDENCE)]
        a.append(q)
    return {"records": a}


class BulkRecovery(unittest.TestCase):
    def test_exact_36_source_originals_have_not_been_translated(self):
        actual = mod.load(mod.PILOT)["records"]
        self.assertEqual(len(actual), 36)
        self.assertEqual(len({x["id"] for x in actual}), 36)
        self.assertTrue(all(x["translations"] == {} for x in actual))
        self.assertTrue(all(not x["runtimePublished"] for x in actual))
        self.assertTrue(all(x["sourceEvidence"] for x in actual))

    def test_prepared_source_uses_canonical_title_dates_and_claim_evidence(self):
        status, evidence = mod.inspect_source(row(), mod.canonical_index(catalog()),
                                              {"gy-dfat-national-day"})
        self.assertTrue(status.startswith("ELIGIBLE_SOURCE_ORIGINAL"))
        self.assertEqual(evidence[0]["url"], BASE_EVIDENCE["url"])
        self.assertFalse(mod.inspect_source(row(), mod.canonical_index(catalog()), set())[0].startswith("ELIGIBLE"))
        bad = row()
        bad["date"] = "04-15"
        self.assertEqual(mod.inspect_source(bad, mod.canonical_index(catalog()),
                         {"gy-dfat-national-day"})[0], "HOLD_CANONICAL_DATE_CONFLICT")

    def test_unsupported_secondary_fake_source_goes_hold(self):
        bad = row()
        bad["sourceEvidence"][0]["url"] = "https://en.wikipedia.org/wiki/Guyana"
        self.assertEqual(mod.inspect_source(bad, mod.canonical_index(catalog()),
                         {"gy-dfat-national-day"})[0], "HOLD_INVALID_INSTITUTIONAL_SOURCE")

    def test_source_pilot_36_is_gated_as_one_unique_canonical_batch(self):
        all_rows = mod.load(mod.PILOT)["records"]
        index = mod.load(mod.INDEX)
        authentic = {x["id"] for x in all_rows}
        batch = mod.prepare({"records": all_rows}, index,
                            {"pendingCount": 36, "records": [{"id": x} for x in authentic]},
                            None, 36)
        self.assertEqual(batch["batchSize"], 36)
        self.assertEqual(len(batch["eligible"]), 36)
        self.assertEqual(len(batch["holds"]), 0)
        self.assertEqual(len({x["id"] for x in batch["eligible"] + batch["holds"]}), 36)
        self.assertTrue(all(x["runtimePublished"] is False for x in batch["eligible"]))

    def test_recovery_reuses_previous_locale_and_skips_duplicate_work(self):
        base = pilot()
        records = mod.canonical_index(catalog())
        gate = mod.prepare(base, catalog(), queue(), None, 2)
        self.assertEqual(gate["batchSize"], 2)
        self.assertEqual(len(gate["eligible"]), 1)
        packets = {
            loc: {"locale": loc, "records": [{
                "id": gate["eligible"][0]["id"],
                "fingerprint": gate["eligible"][0]["fingerprint"],
                "status": mod.quality(ORIGINAL, TRANSLATIONS[loc], loc),
                "text": TRANSLATIONS[loc],
            }]} for loc in mod.TARGETS
        }
        ledger = mod.finish(gate, packets, None)
        self.assertEqual(next(x for x in ledger["records"] if x["id"] == "gy-dfat-national-day")["status"], mod.READY)
        self.assertFalse(ledger["publicationAuthorized"])
        same = mod.prepare(base, catalog(), queue(), ledger, 2)
        self.assertEqual(len(same["eligible"]), 0)

    def test_factual_year_absent_from_primary_claim_is_kept_on_export_hold(self):
        batch = mod.prepare(pilot(), catalog(), queue(), None, 2)
        packets = {
            loc: {"locale": loc, "records": [{
                "id": batch["eligible"][0]["id"],
                "fingerprint": batch["eligible"][0]["fingerprint"],
                "status": mod.quality(ORIGINAL, TRANSLATIONS[loc], loc),
                "text": TRANSLATIONS[loc],
            }]} for loc in mod.TARGETS
        }
        ledger = mod.finish(batch, packets, None)
        # 1970 is supported, so it is eligible for export but not certified.
        with tempfile.TemporaryDirectory(dir=mod.ROOT) as td:
            old_dir = mod.EXPORT_DIR
            mod.EXPORT_DIR = Path(td)
            try:
                result = mod.export(ledger, catalog(), {"gy-dfat-national-day": 3})
                self.assertEqual(len(result["records"]), 1)
                record = mod.load(mod.EXPORT_DIR / "fasttrack_bulk_gy-dfat-national-day.json")
                self.assertEqual(set(record["narratives"]), set(mod.LOCALES))
                self.assertFalse(record["runtimeRichEditorialApproved"])
                self.assertEqual(record["scopeDecision"]["state"], "HOLD")
                self.assertFalse(record["qwenRecovery"]["autoApproved"])
            finally:
                mod.EXPORT_DIR = old_dir
        extra = dict(row(), original=ORIGINAL + " The year 1999 was not discussed.")
        batch2 = mod.prepare({"records": [extra] + [dict(row(), id=f"sample-{i}") for i in range(35)]},
                             catalog(), queue(), None, 1)
        self.assertEqual(len(batch2["eligible"]), 1)
        self.assertIn("1999", batch2["eligible"][0]["draft"])

    def test_non_ready_retranslation_does_not_preempt_source_integrity(self):
        batch = mod.prepare(pilot(), catalog(), queue(), None, 1)
        bad = {loc: {"locale": loc, "records": []} for loc in mod.TARGETS}
        report = mod.finish(batch, bad, None)
        self.assertEqual(next(x for x in report["records"] if x["id"] == "gy-dfat-national-day")["status"], "HOLD_TRANSLATION_QA")
        self.assertEqual(mod.prepare(pilot(), catalog(), queue(), report, 1)["batchSize"], 1)


    def test_native_source_locales_are_preserved_for_all_36(self):
        actual = mod.load(mod.PILOT)["records"]
        source_counts = {}
        for r in actual:
            lang = r["originalLocale"]
            source_counts[lang] = source_counts.get(lang, 0) + 1
            self.assertEqual(r["sourceEvidence"][0]["documentLocale"], lang)
        self.assertEqual(source_counts, {
            "en": 22, "es": 3, "fr": 4, "ar": 5, "sr": 1, "pt": 1,
        })
        prepared = mod.prepare(
            {"records": actual}, mod.load(mod.INDEX),
            {"pendingCount": 36, "records": [{"id": x["id"]} for x in actual]},
            None, 36)
        self.assertEqual(len(prepared["eligible"]), 36)
        self.assertFalse(prepared["holds"])
        for entry in prepared["eligible"]:
            if entry["sourceLocale"] == "en":
                self.assertFalse(mod.locale_needs_model({"eligible": [entry]}, "en"))
            else:
                self.assertTrue(mod.locale_needs_model({"eligible": [entry]}, "en"))
            self.assertFalse(mod.locale_needs_model(
                {"eligible": [entry]}, entry["sourceLocale"])
                if entry["sourceLocale"] in mod.LOCALES else False)

    def test_unmodified_french_original_and_new_english_translation(self):
        french = row()
        french["originalLocale"] = "fr"
        french["sourceEvidence"][0]["documentLocale"] = "fr"
        french["original"] = (
            "La Guyane est devenue une république en 1970, et cette étape "
            "constitutionnelle est distincte de son indépendance antérieure. "
            "La fête nationale rappelle un changement institutionnel historique. " * 3)
        source = mod.canonical_index(catalog())
        verdict, _ = mod.inspect_source(french, source, {"gy-dfat-national-day"})
        self.assertTrue(verdict.startswith("ELIGIBLE_SOURCE_ORIGINAL"))
        gate = mod.prepare({"records": [french] + [
            dict(row(), id=f"sample-{i}") for i in range(35)]},
            catalog(), queue(), None, 1)
        self.assertEqual(len(gate["eligible"]), 1)
        self.assertEqual(gate["eligible"][0]["sourceLocale"], "fr")
        self.assertFalse(mod.locale_needs_model(gate, "fr"))
        self.assertTrue(mod.locale_needs_model(gate, "en"))
        with tempfile.TemporaryDirectory(dir=mod.ROOT) as td:
            out = Path(td) / "translation_fr.json"
            mod.translate_native(gate, "fr", None, out)
            kept = mod.load(out)["records"][0]
            self.assertEqual(kept["text"], french["original"])
            self.assertEqual(kept["attempts"], 0)

            class EnglishModel:
                def create_chat_completion(self, **kw):
                    return {"choices": [{"message": {"content":
                        "Guyana became a republic in 1970. The independence of the "
                        "country and the change to a republic are distinct historical "
                        "events. This national observance recalls its constitution. " * 3}}]}
            english = mod.translate_native(
                gate, "en", EnglishModel(), Path(td) / "translation_en.json")[0]
            self.assertEqual(english["status"], mod.QA_PASS)
            self.assertEqual(english["attempts"], 1)
            en = {l: {"locale": l, "records": [{
                "id": gate["eligible"][0]["id"],
                "fingerprint": gate["eligible"][0]["fingerprint"],
                "status": mod.QA_PASS,
                "text": ("The country became a republic in 1970, and the "
                         "constitution marked a later historical event. " * 3
                         if l == "en" else french["original"] if l == "fr"
                         else "La historia de la república en 1970 sigue siendo importante. " * 4)
            }]} for l in mod.LOCALES}
            en["en"]["records"][0] = english
            merged = mod.finish(gate, en, None)
            rec = next(x for x in merged["records"] if x["id"] == "gy-dfat-national-day")
            self.assertEqual(rec["translations"]["fr"], french["original"])
            self.assertEqual(rec["status"], mod.READY)
            self.assertFalse(merged["publicationAuthorized"])

    def test_arabic_indic_year_digits_have_same_historical_year(self):
        self.assertEqual(mod.historical_years("سنة ١٩٥٦"), {"1956"})
        self.assertEqual(mod.historical_years("عام ٢٠٢٦"), {"2026"})
        self.assertEqual(mod.historical_years("1999"), {"1999"})
        self.assertEqual(mod.quality_native(
            "شهد عام ١٩٥٦ الاستقلال " * 12,
            "The country became independent in 1956 and its national day "
            "is a major celebration of political sovereignty. " * 3,
            "en", "ar"), mod.QA_PASS)

    def test_previous_english_ledger_without_en_packet_is_still_supported(self):
        gate = mod.prepare(pilot(), catalog(), queue(), None, 1)
        packets = {loc: {"locale": loc, "records": [{
            "id": gate["eligible"][0]["id"],
            "fingerprint": gate["eligible"][0]["fingerprint"],
            "status": mod.QA_PASS, "text": TRANSLATIONS[loc]}]}
            for loc in mod.TARGETS}
        report = mod.finish(gate, packets, None)
        value = next(x for x in report["records"] if x["id"] == "gy-dfat-national-day")
        self.assertEqual(value["translations"]["en"], ORIGINAL)
        self.assertEqual(value["status"], mod.READY)



if __name__ == "__main__":
    unittest.main()
