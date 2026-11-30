#!/usr/bin/env python3
"""Dependency-free regression tests for Qwen editorial stage 2."""
import importlib.util
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "tool" / "fasttrack_qwen_editorial_v2.py"
spec = importlib.util.spec_from_file_location("editorial", SCRIPT)
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

TITLE = "Independence Day — Afghanistan"
YEAR_DRAFT = ("Afghan Independence Day celebrates the establishment of independence in "
              "1919 after the Third Anglo-Afghan War. The treaty changed the country's "
              "diplomatic relationships and helped establish sovereignty. " * 3)
LEAD = {"sourceType": "SECONDARY_DISCOVERY_NOT_INSTITUTIONAL",
        "url": "https://en.wikipedia.org/wiki/Afghan_Independence_Day",
        "title": "Afghan Independence Day",
        "excerpt": "Afghan Independence Day is observed in Afghanistan after 1919. " * 4}
BAD_LEAD = {"sourceType": "SECONDARY_DISCOVERY_NOT_INSTITUTIONAL",
            "url": "https://en.wikipedia.org/wiki/INS_Khukri_(F149)",
            "title": "INS Khukri (F149)",
            "excerpt": "A ship named after the naval designation is described here. " * 4}


def row(id="af-dfat-national-day", title=TITLE, leads=None, draft=YEAR_DRAFT):
    return {"id": id, "queryTitle": title, "titleProvisional": False,
            "status": m.DRAFT_STATUS, "draft": draft, "draftLocale": "en",
            "researchLeads": [LEAD] if leads is None else leads}


def packet_for(batch, locale, text, status=None):
    if status is None:
        status = m.quality(batch["eligible"][0]["draft"], text, locale)
    return {"locale": locale,
            "records": [{"id": batch["eligible"][0]["id"],
                         "fingerprint": batch["eligible"][0]["fingerprint"],
                         "locale": locale, "status": status, "text": text}]}


TRANSLATIONS = {
    "it": "Nel corso della storia della nazione afghana, la data del 1919 viene ricordata come simbolo di indipendenza e cambiamenti diplomatici. " * 3,
    "es": "Durante la historia de la independencia de Afganistan, esta fecha de 1919 fue recordada como un hito importante de las relaciones internacionales. " * 3,
    "fr": "Cette journee de 1919 represente un moment important pour les relations diplomatiques et pour l'independance afghane dans toute la region. " * 3,
    "de": "Die Unabhangigkeit von Afghanistan wurde im Jahr 1919 nach dem Krieg anerkannt und ist ein wichtiges Ereignis der Geschichte und der Diplomatie. " * 3,
    "pt": "A independencia do Afeganistao foi reconhecida em 1919 e esta foi uma etapa importante para a soberania nacional e para as relacoes diplomaticas. " * 3,
}


class GateTest(unittest.TestCase):
    def test_valid_country_day_is_review_candidate_only(self):
        verdict, evidence = m.inspect(row())
        self.assertEqual(verdict, "ELIGIBLE_FOR_TRANSLATION_SECONDARY_ONLY")
        self.assertEqual(evidence[0]["url"], LEAD["url"])

    def test_unrelated_ship_does_not_pass_for_person_remembrance(self):
        wrong = row("ar-manuel-belgrano-remembrance", "Manuel Belgrano Remembrance",
                    [BAD_LEAD], YEAR_DRAFT)
        verdict, _ = m.inspect(wrong)
        self.assertEqual(verdict, "HOLD_UNRELATED_SECONDARY_SOURCES")

    def test_year_unbacked_by_relevant_excerpt_is_hold(self):
        r = row(draft=YEAR_DRAFT + " The year 1877 is not in the source.")
        verdict, _ = m.inspect(r)
        self.assertEqual(verdict, "HOLD_UNSUPPORTED_HISTORICAL_YEARS")

    def test_only_secondary_leads_and_exact_https_are_allowed(self):
        for bad in [{**LEAD, "url": "http://example.test/a"},
                    {**LEAD, "sourceType": "CLAIMED_INSTITUTIONAL"}]:
            verdict, _ = m.inspect(row(leads=[bad]))
            self.assertEqual(verdict, "HOLD_UNRELATED_SECONDARY_SOURCES")

    def test_incremental_reconciliation_and_exact_source_hash(self):
        source = {"records": [row(), row("ar-remembrance", "Manuel Belgrano Remembrance", [BAD_LEAD])]}
        first = m.gate(source, None, 2)
        self.assertEqual(len(first["eligible"]), 1)
        self.assertEqual(len(first["holds"]), 1)
        self.assertEqual(first["holds"][0]["status"], "HOLD_UNRELATED_SECONDARY_SOURCES")
        empty = {loc: {"locale": loc, "records": []} for loc in m.TARGETS}
        ledger = m.finalize(first, empty, None)
        self.assertFalse(ledger["publicationAuthorized"])
        self.assertTrue(all(not r["runtimePublished"] for r in ledger["records"]))
        # A failed five-locale packet is requeued for a bounded repair.
        self.assertEqual(m.gate(source, ledger, 2)["batchSize"], 1)
        source["records"][0]["draft"] += " The institutional sources were not verified."
        self.assertEqual(m.gate(source, ledger, 2)["batchSize"], 1)

    def test_duplicate_ids_fail_closed(self):
        with self.assertRaisesRegex(ValueError, "duplicate|invalid"):
            m.gate({"records": [row(), row()]}, None, 2)

    def test_source_data_never_marked_verified(self):
        selected = m.gate({"records": [row()]}, None, 2)["eligible"][0]
        self.assertFalse(selected["primarySourceVerified"])
        self.assertFalse(selected["humanCertified"])


    def test_one_keyword_national_day_needs_explicit_observance_title(self):
        title = "National Day — Sudan"
        prose = ("Sudan observes its national independence day in 1956 and remembers "
                 "the history of its sovereignty and civic institutions. " * 4)
        evidence = {**LEAD, "title": "Sudan National Day",
                    "excerpt": "Sudan National Day is observed in 1956. " * 5}
        result, lead = m.inspect(row("sd-dfat-national-day", title, [evidence], prose))
        self.assertEqual(result, "ELIGIBLE_FOR_TRANSLATION_SECONDARY_ONLY")
        self.assertEqual(len(lead), 1)
        generic = {**evidence, "title": "Sudan"}
        result, _ = m.inspect(row("sd-dfat-national-day", title, [generic], prose))
        self.assertEqual(result, "HOLD_UNRELATED_SECONDARY_SOURCES")

    def test_duplicate_prose_caught_across_batch_restart(self):
        first = m.gate({"records": [row()]}, None, 1)
        packets = {loc: {"locale": loc, "records": []} for loc in m.TARGETS}
        ledger = m.finalize(first, packets, None)
        ledger["records"][0]["repairRounds"] = 2  # Exhausted source-unchanged repair.
        later = m.gate({"records": [row(), row("af-duplicate-but-other-id")]}, ledger, 1)
        self.assertEqual(len(later["eligible"]), 0)
        self.assertEqual(later["holds"][0]["status"], "HOLD_DUPLICATE_PROSE")

    def test_years_before_1500_are_checked_in_drafts_and_translations(self):
        old = row(draft=YEAR_DRAFT + " The year 1291 was also important.")
        self.assertEqual(m.inspect(old)[0], "HOLD_UNSUPPORTED_HISTORICAL_YEARS")
        english = "The event occurred in 1291 during the medieval era. " * 5
        italian = "La giornata della storia avvenne nel 1292 e viene ancora ricordata. " * 5
        self.assertEqual(m.quality(english, italian, "it"), "HOLD_TRANSLATION_YEAR_MISMATCH")


    def test_primary_published_candidate_is_retained_in_history_but_not_translated(self):
        already = row()
        already["retiredFromQueue"] = True
        existing = m.gate({"records": [row()]}, None, 1)
        packets = {loc: {"locale": loc, "records": []} for loc in m.TARGETS}
        previous = m.finalize(existing, packets, None)
        report = m.gate({"records": [already, row("ck-dfat-national-day",
                        "Constitution Day — Cook Islands")]}, previous, 2)
        self.assertEqual(report["batchSize"], 2)
        self.assertNotIn(already["id"],
                         [z["id"] for z in report["eligible"] + report["holds"]])
        self.assertEqual(report["retired"][0]["id"], already["id"])
        current = m.finalize(report, packets, previous)
        retired = next(z for z in current["records"] if z["id"] == already["id"])
        self.assertEqual(retired["status"], "SUPERSEDED_BY_INSTITUTIONAL_APP_IMPORT")
        self.assertFalse(retired["runtimePublished"])
        self.assertFalse(current["publicationAuthorized"])
        self.assertEqual(m.gate({"records": [already]}, current, 1)["batchSize"], 0)



class TranslationTest(unittest.TestCase):
    def test_all_five_languages_pass_basic_qa_but_are_not_certified(self):
        batch = m.gate({"records": [row()]}, None, 1)
        packets = {loc: packet_for(batch, loc, text) for loc, text in TRANSLATIONS.items()}
        for locale in m.TARGETS:
            self.assertEqual(packets[locale]["records"][0]["status"],
                             "QA_STRUCTURAL_PASS_NOT_HISTORICALLY_VERIFIED")
        result = m.finalize(batch, packets, None)
        self.assertEqual(result["records"][0]["status"], m.READY)
        self.assertEqual(set(result["records"][0]["translations"]), set(m.LOCALES))
        self.assertFalse(result["publicationAuthorized"])
        self.assertFalse(result["records"][0]["primarySourceVerified"])

    def test_year_mismatch_fails_one_record_without_blocking_others(self):
        batch = m.gate({"records": [row()]}, None, 1)
        bad = TRANSLATIONS["it"].replace("1919", "1920")
        packets = {loc: packet_for(batch, loc, bad if loc == "it" else text)
                   for loc, text in TRANSLATIONS.items()}
        report = m.finalize(batch, packets, None)
        self.assertEqual(report["records"][0]["status"], "HOLD_TRANSLATION_QA")
        self.assertTrue(any("it:HOLD_TRANSLATION_YEAR_MISMATCH" in x
                            for x in report["records"][0]["localeIssues"]))

    def test_source_fingerprint_mismatch_is_rejected(self):
        batch = m.gate({"records": [row()]}, None, 1)
        packets = {loc: packet_for(batch, loc, text) for loc, text in TRANSLATIONS.items()}
        packets["fr"]["records"][0]["fingerprint"] = "stale"
        report = m.finalize(batch, packets, None)
        self.assertEqual(report["records"][0]["status"], "HOLD_TRANSLATION_QA")

    def test_failed_language_keeps_other_languages_for_repair(self):
        batch = m.gate({"records": [row()]}, None, 1)
        packs = {loc: packet_for(batch, loc, text) for loc, text in TRANSLATIONS.items()}
        packs["es"]["records"] = []
        report = m.finalize(batch, packs, None)
        self.assertIn("it", report["records"][0]["translations"])
        self.assertNotIn("es", report["records"][0]["translations"])
        self.assertEqual(report["records"][0]["status"], "HOLD_TRANSLATION_QA")

    def test_checkpoint_output_is_persistent_and_exact_id(self):
        batch = m.gate({"records": [row()]}, None, 1)

        class FakeModel:
            def create_chat_completion(self, **kw):
                return {"choices": [{"message": {"content": TRANSLATIONS["it"]}}]}
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "translation_it.json"
            m.translate(batch, "it", FakeModel(), out)
            doc = m.load(out)
            self.assertEqual(doc["records"][0]["id"], "af-dfat-national-day")
            self.assertEqual(doc["records"][0]["status"], "QA_STRUCTURAL_PASS_NOT_HISTORICALLY_VERIFIED")


    def test_bad_german_can_be_repaired_without_rerunning_four_good_languages(self):
        batch = m.gate({"records": [row()]}, None, 1)
        packets = {loc: packet_for(batch, loc, text) for loc, text in TRANSLATIONS.items()}
        packets["de"] = packet_for(batch, "de", YEAR_DRAFT)
        ledger = m.finalize(batch, packets, None)
        self.assertEqual(ledger["records"][0]["status"], "HOLD_TRANSLATION_QA")
        repair = m.gate({"records": [row()]}, ledger, 1)
        self.assertEqual(len(repair["eligible"]), 1)
        self.assertEqual(repair["eligible"][0]["retryLocales"], ["de"])
        self.assertFalse(m.locale_needs_model(repair, "it"))
        self.assertTrue(m.locale_needs_model(repair, "de"))
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "translation_it.json"
            m.translate(repair, "it", None, out)
            self.assertEqual(m.load(out)["records"][0]["attempts"], 0)

            class GermanModel:
                def create_chat_completion(self, **kwargs):
                    return {"choices": [{"message": {"content": TRANSLATIONS["de"]}}]}
            repaired = m.translate(repair, "de", GermanModel(), Path(td) / "translation_de.json")
            self.assertEqual(repaired[0]["status"],
                             "QA_STRUCTURAL_PASS_NOT_HISTORICALLY_VERIFIED")
            all_packs = {
                loc: m.load(out) if loc == "it" else packet_for(repair, loc, TRANSLATIONS[loc])
                for loc in m.TARGETS
            }
            all_packs["de"] = m.load(Path(td) / "translation_de.json")
            done = m.finalize(repair, all_packs, ledger)
            self.assertEqual(done["records"][0]["status"], m.READY)
            self.assertFalse(done["records"][0]["primarySourceVerified"])

    def test_retry_english_echo_then_german_translation(self):
        batch = m.gate({"records": [row()]}, None, 1)
        class EchoThenTranslate:
            calls = 0
            def create_chat_completion(self, **kwargs):
                self.calls += 1
                return {"choices": [{"message": {
                    "content": YEAR_DRAFT if self.calls == 1 else TRANSLATIONS["de"]}}]}
        model = EchoThenTranslate()
        with tempfile.TemporaryDirectory() as td:
            rec = m.translate(batch, "de", model, Path(td) / "translation_de.json")[0]
            self.assertEqual(rec["attempts"], 2)
            self.assertEqual(rec["status"], "QA_STRUCTURAL_PASS_NOT_HISTORICALLY_VERIFIED")
            self.assertEqual(model.calls, 2)

    def test_repair_rounds_stop_after_bounded_failures(self):
        batch = m.gate({"records": [row()]}, None, 1)
        failed = {loc: packet_for(batch, loc, YEAR_DRAFT)
                  for loc in m.TARGETS}
        ledger = m.finalize(batch, failed, None)
        self.assertEqual(ledger["records"][0]["repairRounds"], 1)
        again = m.gate({"records": [row()]}, ledger, 1)
        self.assertEqual(again["batchSize"], 1)
        failed_again = {loc: packet_for(again, loc, YEAR_DRAFT) for loc in m.TARGETS}
        ledger = m.finalize(again, failed_again, ledger)
        self.assertEqual(ledger["records"][0]["repairRounds"], 2)
        self.assertEqual(m.gate({"records": [row()]}, ledger, 1)["batchSize"], 0)


    def test_revision_resets_exhausted_locale_repair_budget(self):
        original = {"records": [row()]}
        first = m.gate(original, None, 1)
        packets = {loc: packet_for(first, loc, YEAR_DRAFT) for loc in m.TARGETS}
        ledger = m.finalize(first, packets, None)
        ledger["records"][0]["repairRounds"] = 2
        self.assertEqual(m.gate(original, ledger, 1)["batchSize"], 0)
        changed = {"records": [row(draft=YEAR_DRAFT + " Sources need further review.")]}
        new_batch = m.gate(changed, ledger, 1)
        self.assertEqual(new_batch["batchSize"], 1)
        packets = {loc: packet_for(new_batch, loc, YEAR_DRAFT) for loc in m.TARGETS}
        new_ledger = m.finalize(new_batch, packets, ledger)
        self.assertEqual(new_ledger["records"][0]["repairRounds"], 1)
        self.assertEqual(m.gate(changed, new_ledger, 1)["batchSize"], 1)



if __name__ == "__main__":
    unittest.main()
