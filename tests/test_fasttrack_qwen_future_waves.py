"""Verify all next source-locked Gold history cohorts, no inferred publication."""
import copy
from pathlib import Path
import tempfile
import unittest

from test_fasttrack43_plan_remaining_origins import fixtures
from tool.fasttrack43_plan_remaining_origins import prepare
from tool.fasttrack_qwen_future_waves import (
    validate, validate_cohorts, reconcile, EXCLUDED_ANNIVERSARY_IDS,
)


class Next320SourceHistoryTests(unittest.TestCase):
    def setUp(self):
        a,b,c,self.first=fixtures(n=320)
        self.packs,self.manifest=prepare(a,b,c,self.first)

    def test_exhaustive_disjoint_100_100_20_source_plan(self):
        self.assertEqual(validate_cohorts(self.packs,self.manifest,self.first),220)
        self.assertEqual([len(validate(p)) for p in self.packs],[100,100,20])
        self.assertEqual(sum(p["localeTasks"] for p in self.packs),880)
        self.assertTrue(all(not p["publicationAuthorized"] for p in self.packs))

    def test_source_data_changed_after_sha_is_rejected(self):
        packs=copy.deepcopy(self.packs)
        packs[0]["records"][0]["research"]["source"]["en"]["origin"]="TAMPERED"
        with self.assertRaisesRegex(ValueError,"CHANGED_SOURCE_WITNESS"):
            validate_cohorts(packs,self.manifest,self.first)

    def test_first_wave_overlap_rejected(self):
        packs=copy.deepcopy(self.packs)
        first_id=self.first["records"][0]["observanceId"]
        packs[0]["records"][0]["observanceId"]=first_id
        with self.assertRaisesRegex(ValueError,"CHANGED_SOURCE_WITNESS"):
            validate_cohorts(packs,self.manifest,self.first)

    def test_manifest_count_change_rejected(self):
        manifest=copy.deepcopy(self.manifest)
        manifest["remainingLocaleTasks"]=900
        with self.assertRaisesRegex(ValueError,"FUTURE_SOURCE_COUNTS_DRIFT"):
            validate_cohorts(self.packs,manifest,self.first)

    def test_spanish_italian_felicita_is_held_even_if_structurally_valid(self):
        from tool.qa_gold_history_review import semantic_outlier
        source = {
            "heading": "International Day of Happiness",
            "origin": "The day was established in 2012.",
            "promoter": "United Nations",
            "purpose": "Promote happiness and well-being.",
            "facts": ["Observed in March", "Global awareness"],
        }
        translated = {
            "heading": "Día Internacional de la felicità",
            "origin": "La jornada fue establecida en 2012.",
            "promoter": "Naciones Unidas",
            "purpose": "Promover la felicidad y el bienestar.",
            "facts": ["Se celebra en marzo", "Conciencia mundial"],
        }
        self.assertEqual(
            semantic_outlier(source, translated, "es"),
            "HOLD_CROSS_LANGUAGE_CONTAMINATION",
        )
        translated["heading"] = "Día Internacional de la Felicidad"
        self.assertIsNone(semantic_outlier(source, translated, "es"))

    def test_french_english_hope_contamination_is_held(self):
        from tool.qa_gold_history_review import semantic_outlier
        source = {
            "heading": "International Day of Hope",
            "origin": "The day recognizes the importance of hope.",
            "promoter": "Community organizations",
            "purpose": "Encourage collective action.",
            "facts": ["Observed internationally"],
        }
        translated = {
            "heading": "Journée internationale de l'espoir",
            "origin": "Cette journée célèbre la hope dans la société.",
            "promoter": "Organisations communautaires",
            "purpose": "Encourager l'action collective.",
            "facts": ["Célébrée à l'échelle internationale"],
        }
        self.assertEqual(
            semantic_outlier(source, translated, "fr"),
            "HOLD_CROSS_LANGUAGE_CONTAMINATION",
        )
        translated["origin"] = "Cette journée célèbre l'espoir dans la société."
        self.assertIsNone(semantic_outlier(source, translated, "fr"))

    def test_german_false_pass_hybrid_wording_is_held(self):
        from tool.qa_gold_history_review import semantic_outlier
        source = {
            "heading": "World Science Day for Peace and Development",
            "origin": "The day was established to recognize science.",
            "promoter": "UNESCO",
            "purpose": "Encourage cooperation in science.",
            "facts": ["Science contributes to peace"],
        }
        translated = {
            "heading": "Weltwissenschaftsday für Frieden und Entwicklung",
            "origin": "Der Tag wurde zur Anerkennung der Wissenschaft eingeführt.",
            "promoter": "UNESCO",
            "purpose": "Die Zusammenarbeit in der Wissenschaft fördern.",
            "facts": ["Wissenschaft trägt zum Frieden bei"],
        }
        self.assertEqual(semantic_outlier(source, translated, "de"),
                         "HOLD_CROSS_LANGUAGE_CONTAMINATION")
        for bad in ("aprobierten", "aufbausen"):
            translated["heading"] = "Welttag der Wissenschaft"
            translated["origin"] = "Die Organisation hat " + bad + " Initiativen."
            self.assertEqual(semantic_outlier(source, translated, "de"),
                             "HOLD_CROSS_LANGUAGE_CONTAMINATION")
        translated["origin"] = "Die Organisation hat Initiativen gefördert."
        self.assertIsNone(semantic_outlier(source, translated, "de"))

    def test_birth_anniversary_is_explicitly_excluded(self):
        self.assertIn("kr-w10-admiral-yi-sun-sin-birthday-commemoration", EXCLUDED_ANNIVERSARY_IDS)
        self.assertTrue(all(not p["publicationAuthorized"] for p in self.packs))

    def test_excluded_anniversary_is_held_by_actual_reconciliation(self):
        from tool.fasttrack_qwen_gold_history import fingerprint
        packs = copy.deepcopy(self.packs)
        manifest = copy.deepcopy(self.manifest)
        excluded = "kr-w10-admiral-yi-sun-sin-birthday-commemoration"
        original = packs[0]["records"][0]["observanceId"]
        self.assertNotEqual(original, excluded)
        row = packs[0]["records"][0]
        row["observanceId"] = excluded
        row["research"]["id"] = excluded
        row["researchInputSha256"] = fingerprint(row["research"])
        manifest["futureBatches"][0]["sourceIDs"][0] = excluded
        with tempfile.TemporaryDirectory() as d:
            folder = Path(d)
            result = reconcile(packs, manifest, self.first,
                               folder / "missing", folder / "output")
            self.assertFalse(result["publicationAuthorized"])
            self.assertEqual(result["editorialExcludedSourceIds"], [excluded])
            self.assertEqual(result["editorialExcludedLocaleSlots"], 4)
            self.assertEqual(result["eligibleSourceIds"], 219)
            self.assertEqual(result["eligibleLocaleSlots"], 876)
            self.assertEqual(result["eligibleLocalePairsRemaining"], 876)
            ledger = __import__("json").loads(
                (folder / "output" / "gold_history_qwen_wave02_hold.json").read_text())
            excluded_row = next(x for x in ledger["records"]
                                if x["observanceId"] == excluded)
            self.assertTrue(excluded_row["editorialExcluded"])
            self.assertEqual(excluded_row["pendingLocales"], ["es", "fr", "de", "pt"])
            for item in excluded_row["locales"].values():
                self.assertEqual(item["status"], "HOLD")
                self.assertIsNone(item["translation"])
                self.assertEqual(item["issues"],
                                 ["EDITORIAL_EXCLUDED_BIRTH_ANNIVERSARY"])

    def test_excluded_anniversary_is_not_sent_to_model_on_retry(self):
        from tool.fasttrack_qwen_gold_history import fingerprint
        from tool.fasttrack_qwen_future_waves import lane
        batch = copy.deepcopy(self.packs[0])
        row = batch["records"][0]
        excluded = "kr-w10-admiral-yi-sun-sin-birthday-commemoration"
        row["observanceId"] = excluded
        row["research"]["id"] = excluded
        row["researchInputSha256"] = fingerprint(row["research"])
        batch["records"] = [row]
        batch["recordCount"] = 1
        batch["localeTasks"] = 4
        with tempfile.TemporaryDirectory() as d:
            output = Path(d) / "checkpoint.json"
            # An invalid model path is intentional: an excluded ID must never load it.
            self.assertEqual(lane(batch, "fr", "/nonexistent/qwen.gguf", output), 0)
            checkpoint = __import__("json").loads(output.read_text())
            self.assertEqual(checkpoint["records"], [])
            self.assertFalse(checkpoint["publicationAuthorized"])

    def test_excluded_anniversary_existing_pass_is_demoted_without_model(self):
        import json
        from tool.fasttrack_qwen_future_waves import lane, MODE, SOURCE_SHA
        from tool.fasttrack_qwen_gold_history import fingerprint
        batch = copy.deepcopy(self.packs[0])
        row = batch["records"][0]
        rid = "kr-w10-admiral-yi-sun-sin-birthday-commemoration"
        row["observanceId"] = rid
        row["research"]["id"] = rid
        row["researchInputSha256"] = fingerprint(row["research"])
        batch["records"] = [row]
        batch["recordCount"] = 1
        batch["localeTasks"] = 4
        with tempfile.TemporaryDirectory() as d:
            output = Path(d) / "checkpoint.json"
            output.write_text(json.dumps({
                "schemaVersion": 1, "mode": MODE, "wave": batch["wave"],
                "locale": "fr", "sourceMainSha": SOURCE_SHA,
                "sourceCatalogVersion": batch["sourceCatalogVersion"],
                "publicationAuthorized": False, "runtimePublished": False,
                "humanCertified": False, "sourceRecordCount": 1,
                "records": [{
                    "observanceId": rid, "sourceSha256": row["researchInputSha256"],
                    "status": "QA_PASS", "locale": "fr",
                    "runtimePublished": False, "humanCertified": False,
                    "translation": None,
                }],
            }))
            self.assertEqual(lane(batch, "fr", "/nonexistent/qwen.gguf", output), 0)
            item = json.loads(output.read_text())["records"][0]
            self.assertEqual(item["status"], "HOLD")
            self.assertIsNone(item["translation"])
            self.assertEqual(item["issues"], ["EDITORIAL_EXCLUDED_BIRTH_ANNIVERSARY"])

    def test_stale_checkpoint_pass_is_downgraded_before_model_retry(self):
        import json
        from tool.fasttrack_qwen_future_waves import lane, MODE, SOURCE_SHA
        batch = copy.deepcopy(self.packs[0])
        row = batch["records"][0]
        batch["records"] = [row]
        batch["recordCount"] = 1
        batch["localeTasks"] = 4
        rid = row["observanceId"]
        with tempfile.TemporaryDirectory() as d:
            output = Path(d) / "checkpoint.json"
            output.write_text(json.dumps({
                "schemaVersion": 1, "mode": MODE, "wave": batch["wave"],
                "locale": "de", "sourceMainSha": SOURCE_SHA,
                "sourceCatalogVersion": batch["sourceCatalogVersion"],
                "publicationAuthorized": False, "runtimePublished": False,
                "humanCertified": False, "sourceRecordCount": 1,
                "records": [{
                    "observanceId": rid, "sourceSha256": row["researchInputSha256"],
                    "status": "QA_PASS", "locale": "de",
                    "runtimePublished": False, "humanCertified": False,
                    "translation": None,
                }],
            }))
            # The invalid model path must not prevent the fail-closed downgrade.
            try:
                lane(batch, "de", "/nonexistent/qwen.gguf", output)
            except Exception:
                pass
            checkpoint = json.loads(output.read_text())
            self.assertEqual(len(checkpoint["records"]), 1)
            self.assertNotEqual(checkpoint["records"][0]["status"], "QA_PASS")
            self.assertIsNone(checkpoint["records"][0]["translation"])
            self.assertFalse(checkpoint["publicationAuthorized"])

    def test_incremental_checkpoint_rejects_untrusted_metadata_before_model(self):
        import json
        from tool.fasttrack_qwen_future_waves import lane, MODE, SOURCE_SHA
        batch = copy.deepcopy(self.packs[0])
        row = batch["records"][0]
        batch["records"] = [row]
        batch["recordCount"] = 1
        batch["localeTasks"] = 4
        base = {
            "schemaVersion": 1, "mode": MODE, "wave": batch["wave"],
            "locale": "de", "sourceMainSha": SOURCE_SHA,
            "sourceCatalogVersion": batch["sourceCatalogVersion"],
            "publicationAuthorized": False, "runtimePublished": False,
            "humanCertified": False, "sourceRecordCount": 1,
            "records": [{
                "observanceId": row["observanceId"],
                "sourceSha256": row["researchInputSha256"],
                "status": "HOLD", "locale": "de",
                "runtimePublished": False, "humanCertified": False,
                "translation": None,
            }],
        }
        with tempfile.TemporaryDirectory() as d:
            output = Path(d) / "checkpoint.json"
            for key, value in (
                ("publicationAuthorized", True),
                ("runtimePublished", True),
                ("humanCertified", True),
                ("sourceCatalogVersion", "untrusted"),
                ("sourceRecordCount", 99),
            ):
                poisoned = copy.deepcopy(base)
                poisoned[key] = value
                output.write_text(json.dumps(poisoned))
                with self.assertRaisesRegex(ValueError, "UNTRUSTED_LOCALE_CHECKPOINT"):
                    lane(batch, "de", "/nonexistent/qwen.gguf", output)
            poisoned = copy.deepcopy(base)
            poisoned["records"][0]["locale"] = "fr"
            output.write_text(json.dumps(poisoned))
            with self.assertRaisesRegex(ValueError, "CHECKPOINT_CHANGED_SOURCE"):
                lane(batch, "de", "/nonexistent/qwen.gguf", output)

    def test_no_model_output_must_be_all_hold(self):
        with tempfile.TemporaryDirectory() as d:
            folder=Path(d)
            result=reconcile(self.packs,self.manifest,self.first,
                             folder/"missing",folder/"output")
            self.assertEqual(result["sourceIds"],220)
            self.assertEqual(result["localeSlots"],880)
            self.assertEqual(result["eligibleSourceIds"],220)
            self.assertEqual(result["editorialExcludedSourceIds"],[])
            self.assertEqual(result["eligibleLocaleSlots"],880)
            self.assertEqual(result["localePairsPassingIndependentQa"],0)
            self.assertEqual(result["localePairsRemaining"],880)
            self.assertFalse(result["publicationAuthorized"])
            self.assertFalse(result["runtimePublished"])
            self.assertTrue((folder/"output"/"manifest.json").exists())
            self.assertEqual([x["sourceIds"] for x in result["waves"]],[100,100,20])


if __name__=="__main__":
    unittest.main()
