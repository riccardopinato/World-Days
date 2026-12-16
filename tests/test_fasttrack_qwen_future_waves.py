"""Verify all next source-locked Gold history cohorts, no inferred publication."""
import copy
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from test_fasttrack43_plan_remaining_origins import fixtures
from tool.fasttrack43_plan_remaining_origins import prepare
from tool.fasttrack_qwen_gold_history import QA, HOLD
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
                self.assertEqual(item["status"], HOLD)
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
                    "status": QA, "locale": "fr",
                    "runtimePublished": False, "humanCertified": False,
                    "translation": None,
                }],
            }))
            self.assertEqual(lane(batch, "fr", "/nonexistent/qwen.gguf", output), 0)
            item = json.loads(output.read_text())["records"][0]
            self.assertEqual(item["status"], HOLD)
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
                    "status": QA, "locale": "de",
                    "runtimePublished": False, "humanCertified": False,
                    "translation": None,
                }],
            }))
            # Force only an unavailable dependency. Fail on any unrelated error.
            with patch.dict("sys.modules", {"llama_cpp": None}):
                with self.assertRaisesRegex(ModuleNotFoundError, "llama_cpp"):
                    lane(batch, "de", "/nonexistent/qwen.gguf", output)
            checkpoint = json.loads(output.read_text())
            self.assertEqual(len(checkpoint["records"]), 1)
            self.assertEqual(checkpoint["records"][0]["status"], HOLD)
            self.assertEqual(checkpoint["records"][0]["issues"], ["HOLD_WRONG_JSON_FIELDS"])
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


class ProtectedHistoryTests(unittest.TestCase):
    """Use the checked-in source locks; no external model, runner or publication."""

    @classmethod
    def setUpClass(cls):
        import tool.fasttrack_qwen_future_waves as ft
        cls.ft=ft
        root=ft.ROOT
        cls.packs=[ft.load(root/f"data/editorial/batches/gold_history_source_wave{w:02}.json")
                   for w in (2,3,4)]
        cls.first=ft.load(root/"data/editorial/reviews/gold_history_qwen_wave01_100.json")
        cls.plan=ft.load(root/"reports/gold_history_future_02_04_source_manifest.json")
        cls.ledgers=[ft.load(root/f"data/editorial/reviews/gold_history_qwen_wave{w:02}_hold.json")
                     for w in (2,3,4)]
        cls.report=ft.load(root/"reports/gold_history_future_02_04_qa.json")

    def reconcile_into(self, folder):
        return reconcile(self.packs,self.plan,self.first,folder,folder/"out",archive=self.ft.ROOT)

    def test_clean_checkout_and_no_packets_preserve_every_review_and_hold(self):
        with tempfile.TemporaryDirectory() as d:
            folder=Path(d)
            self.assertEqual(self.reconcile_into(folder),self.report)
            for ledger in self.ledgers:
                name=f"gold_history_qwen_wave{ledger['wave']:02}_hold.json"
                self.assertEqual(self.ft.load(folder/"out"/name),ledger)
                self.assertEqual((folder/"out"/name).read_bytes(),
                                 (self.ft.ROOT/"data/editorial/reviews"/name).read_bytes())
            self.assertEqual((folder/"out"/"manifest.json").read_bytes(),
                             (self.ft.ROOT/"reports/gold_history_future_02_04_qa.json").read_bytes())

    def test_original_eighteen_id_source_and_decision_pins_survive(self):
        expected=[
            "d06fa12664f7b9ae85e25ad98d8f8fef47c86a533dc54a96cd1af859f4d571b3",
            "1fa0c5f48f25907e905bd2383afa157d765d8fc06695061bf4820e6d4a5f1b02",
            "b416a3d518cd73929444ef9f21d6b253e3bb33c05c5f067ae13b9bfe14348513",
        ]
        for ledger,digest in zip(self.ledgers,expected):
            first={r["observanceId"]:r for r in ledger["records"]
                   if r.get("editorialReview",{}).get("reviewedHead")==
                      "2a18e538b22a3c257671b92b743284ef05523e95"}
            original={rid: {k:v for k,v in r.items() if k not in ("editorialFollowUp","editorialClosure",*self.ft.FINAL_REVIEW_KEYS,self.ft.HOLD_REASSESSMENT)}
                      for rid,r in first.items()}
            self.assertEqual(self.ft.review_pin(original),digest)
            self.assertTrue(all("editorialFollowUp" in r for r in first.values()))
            self.assertTrue(all(not r["pendingLocales"] for r in first.values()))

    def mutation(self,alter,refresh=False,error="ARCHIVED_LEDGER_OR_REVIEW_CHANGED"):
        ledger,summary=copy.deepcopy((self.ledgers[0],self.report))
        row=next(r for r in ledger["records"] if r.get("editorialReview"))
        alter(ledger["records"],row)
        if refresh:
            summary["editorialReviewPins"]["2"]=self.ft.review_pin(
                {r["observanceId"]:r for r in ledger["records"]})
        with patch.object(self.ft,"load",side_effect=[ledger,summary]), self.assertRaisesRegex(ValueError,error):
            self.ft.protected_rows(self.packs[0],self.ft.ROOT)

    def test_deleted_review_duplicate_id_or_content_change_fails_closed(self):
        self.mutation(lambda rows,r:r.pop("editorialReview"))
        self.mutation(lambda rows,r:rows.append(r))
        self.mutation(lambda rows,r:r["editorialReview"]["evidence"].update(finding="changed"))

    def test_regenerated_digest_cannot_bypass_source_locale_and_donor_checks(self):
        cases=[
            ("publicationAuthorized",True,"INVALID_EDITORIAL_REVIEW"),
            ("humanCertified",True,"INVALID_EDITORIAL_REVIEW"),
            ("sourceBatchGitBlobSha","0"*40,"INVALID_EDITORIAL_REVIEW"),
            ("qwenLocalesSha256","0"*64,"INVALID_EDITORIAL_REVIEW"),
            ("baseFile","../outside.json","INVALID_EDITORIAL_DONOR_PATH"),
            ("baseGitBlobSha","0"*40,"EDITORIAL_DONOR_CHANGED"),
            ("baseFieldsSha256","0"*64,"EDITORIAL_ORIGINAL_CHANGED"),
            ("candidateSha256","0"*64,"EDITORIAL_CANDIDATE_CHANGED")]
        for key,value,error in cases:
            with self.subTest(key=key):
                self.mutation(lambda rows,r:r["editorialReview"].update({key:value}),True,error)

    def test_exact_prior_118_dossiers_and_their_qwen_outputs_remain_unchanged(self):
        # a7e0d7e proof stays authoritative for the 118 original dossiers.
        # Remove only appendices written in later review cycles.
        expected=[
            "cf779e4e4ebefca84ef93d54879db9170bbd5f254ab80adec866993b8847a1fe",
            "966df01e06b94ee59629c1f449c7c91ac2ef918c9d5db1a8d72caffb746617d7",
            "de1f7a615391c9143f21fc00b1380bdb2b003d30ece538d4567597be4e0b9c9c",
        ]
        for ledger,digest in zip(self.ledgers,expected):
            old=[]
            for row in ledger["records"]:
                if row.get("editorialReview",{}).get("reviewedHead") in (
                        "2a18e538b22a3c257671b92b743284ef05523e95",
                        "60252d40a99f54566d7e36627a9d99fdf33f6977"):
                    self.assertIn("editorialClosure",row)
                    old.append({k:v for k,v in row.items() if k not in ("editorialClosure",*self.ft.FINAL_REVIEW_KEYS,self.ft.HOLD_REASSESSMENT)})
            self.assertEqual(self.ft.fingerprint(old),digest)

    def test_calendar_evidence_is_proposal_only_and_year_bound(self):
        def change(rows,field,value):
            target=next(r["editorialClosure"]["calendarProposal"] for r in rows
                        if "calendarProposal" in r.get("editorialClosure",{}))
            target[field]=value
        self.mutation(lambda rows,r:change(rows,"state","ACTIVE"),True,"INVALID_CALENDAR_PROPOSAL")
        self.mutation(lambda rows,r:change(rows,"currentVectors",{}),True,"INVALID_CALENDAR_PROPOSAL")
        self.mutation(lambda rows,r:change(rows,"proposedVectors",{
            "2026":[],"2027":["2026-09-22","2026-09-22"],"2028":[]}),True,"INVALID_CALENDAR_PROPOSAL")

    def test_edited_or_deleted_closure_invalidates_review_pin(self):
        self.mutation(lambda rows,r:r["editorialClosure"].update(disposition="changed"))
        self.mutation(lambda rows,r:r.pop("editorialClosure"))

    def test_closure_cannot_launder_publication_or_stale_source(self):
        for key,value in (("publicationAuthorized",True),("runtimePublished",True),
                          ("runtimeRichEditorialApproved",True),("humanCertified",True),
                          ("sourceSha256","0"*64),("priorChainSha256","0"*64),
                          ("evidence",["http://example.invalid/"]),("disposition","")):
            with self.subTest(key=key):
                self.mutation(lambda rows,r:r["editorialClosure"].update({key:value}),
                              True,"INVALID_EDITORIAL_CLOSURE")

    def test_editorial_proposal_must_replay_the_candidate(self):
        self.mutation(lambda rows,r:r["editorialClosure"].update(
            localeOverrides={"it":{"heading":"not the reviewed heading"}}),
            True,"EDITORIAL_CANDIDATE_CHANGED")

    def test_proposed_witness_does_not_override_source_or_calendar(self):
        def modify(rows,key,value):
            closure=next(r["editorialClosure"] for r in rows if
                         "sourcePatch" in r.get("editorialClosure",{}))
            closure[key]=value
        def tamper(rows,_):
            target=next(r["editorialClosure"] for r in rows if
                        "sourcePatch" in r.get("editorialClosure",{}))
            target["sourcePatch"]["id"]="not-the-reviewed-observance"
        self.mutation(lambda rows,r:modify(rows,"verdict","CANDIDATE"),True,"UNRESOLVED_SOURCE_OR_CALENDAR")
        self.mutation(lambda rows,r:modify(rows,"proposedSourceSha256","0"*64),True,"INVALID_SOURCE_PROPOSAL")
        self.mutation(tamper,True,"INVALID_SOURCE_PROPOSAL")
        self.mutation(lambda rows,r:r["editorialClosure"].update(
            verdict="CANDIDATE",calendarProposal={"month":1}),True,"UNRESOLVED_SOURCE_OR_CALENDAR")

    def test_replacing_history_and_refreshing_outer_pin_is_not_enough(self):
        def change(rows,r):
            r["editorialReview"]["evidence"]["finding"]="rewritten"
        self.mutation(change,True,"INVALID_EDITORIAL_CLOSURE|INVALID_EDITORIAL_FOLLOW_UP")

    def test_cycle01_appends_to_the_exact_220_records_and_partitions_219(self):
        # Entire b191be1 ledgers remain immutable, including 109 historical
        # provisional passes and the anniversary exclusion's four cells.
        expected=['c48f63372dfc5510b7a042b9cb8129d877a4d523ddea6ee758591cec5e341e4f', '4f0db9ca2022fd126afd2e851c3b604b05e6e1c9c5c16aae3f027c05930ec5dd', '82e4e0f1d0dd10f4db172333b548e8c83c4c915f1e0df0f216a0911f50761885']
        complete={}
        for ledger,digest in zip(self.ledgers,expected):
            before=copy.deepcopy(ledger)
            for row in before["records"]:
                applied=[k for k in self.ft.FINAL_REVIEW_KEYS if k in row]
                self.assertLessEqual(len(applied),1)
                if "editorialReview" not in row:
                    rid=row["observanceId"]
                    self.assertEqual(applied,[] if self.ft.excluded(rid)
                                     else ["editorialResidualReview"],rid)
                for key in applied:del row[key]
                row.pop(self.ft.HOLD_REASSESSMENT,None)
            self.assertEqual(self.ft.fingerprint(before),digest)
            complete.update({r["observanceId"]:r for r in ledger["records"]})
        counts=self.ft.editorial_readiness(complete)
        self.assertEqual(self.report["editorialReadiness"],counts)
        self.assertEqual(counts["reviewed"],219)
        self.assertEqual(counts["residualReviewed"],101)
        self.assertEqual(counts["admitted"],0)
        self.assertEqual(counts["candidates"]+counts["hold"],219)
        self.assertEqual(sum(r["locales"][l]["status"]==self.ft.QA
                             for r in complete.values() for l in self.ft.TARGETS),304)

    def test_cycle01_lanes_never_call_model_for_already_reviewed_candidates_or_holds(self):
        ft=self.ft
        with tempfile.TemporaryDirectory() as d, patch.dict("sys.modules", {"llama_cpp": None}):
            for batch in self.packs:
                history=ft.protected_rows(batch,ft.ROOT)
                self.assertTrue(all(ft.locked(r,l) for r in history.values() for l in ft.TARGETS))
                for loc in ft.TARGETS:
                    dest=Path(d)/f"{batch['wave']}-{loc}.json"
                    self.assertEqual(ft.lane(batch,loc,"unused",dest,archive=ft.ROOT),0)
                    self.assertEqual(ft.load(dest)["records"],[])
                    self.assertFalse(ft.load(dest)["publicationAuthorized"])

    def _poison_residual(self, change, error, *, refresh=True, requires_source_patch=False):
        ft=self.ft; ledger,summary=copy.deepcopy((self.ledgers[1],self.report))
        row=next(r for r in ledger["records"] if "editorialResidualReview" in r
                 and (not requires_source_patch or "sourcePatch" in r["editorialResidualReview"]))
        change(row,row["editorialResidualReview"])
        if refresh:
            summary["editorialReviewPins"]["3"]=ft.review_pin({r["observanceId"]:r for r in ledger["records"]})
        with patch.object(ft,"load",side_effect=[ledger,summary]), self.assertRaisesRegex(ValueError,error):
            ft.protected_rows(self.packs[1],ft.ROOT)

    def test_cycle01_erase_or_change_residual_evidence_breaks_the_pin(self):
        self._poison_residual(lambda row,n:row.pop("editorialResidualReview"),
                              "ARCHIVED_LEDGER_OR_REVIEW_CHANGED",refresh=False)
        self._poison_residual(lambda row,n:n.update(disposition="tampered"),"ARCHIVED_LEDGER_OR_REVIEW_CHANGED",
                              refresh=False)

    def test_cycle01_outer_pin_refresh_does_not_override_source_qwen_or_approvals(self):
        for key,value in [
            ("publicationAuthorized",True),("runtimePublished",True),
            ("runtimeRichEditorialApproved",True),("humanCertified",True),
            ("sourceBatchGitBlobSha","0"*40),("qwenLocalesSha256","0"*64),
            ("recordFingerprint","0"*64),("reviewedHead","unbound"),
        ]:
            with self.subTest(key=key):
                self._poison_residual(lambda r,n:n.update({key:value}),"INVALID_FINAL_EDITORIAL_REVIEW")
        self._poison_residual(lambda r,n:n.update(baseFile="../outside.json"),"INVALID_RESIDUAL_DONOR_PATH")
        self._poison_residual(lambda r,n:n.update(candidateSha256="0"*64),"EDITORIAL_CANDIDATE_CHANGED")
        self._poison_residual(lambda r,n:n.update(baseFieldsSha256="0"*64),"RESIDUAL_BASE_FIELDS_CHANGED")

    def test_cycle01_no_candidate_from_conflicting_sources_or_active_calendar(self):
        self._poison_residual(lambda r,n:n.update(verdict="CANDIDATE"),"UNRESOLVED_SOURCE_OR_CALENDAR",
                              requires_source_patch=True)
        self._poison_residual(lambda r,n:n.update(proposedSourceSha256="0"*64),"INVALID_SOURCE_PROPOSAL",
                              requires_source_patch=True)
        self._poison_residual(lambda r,n:n.update(
            calendarProposal={"state":"ACTIVE"}),"UNRESOLVED_SOURCE_OR_CALENDAR|INVALID_CALENDAR_PROPOSAL")

    def test_cycle01_english_fragment_or_wrong_subject_cannot_gain_a_new_pin(self):
        ft=self.ft
        batch=self.packs[1]
        path="data/editorial/batches/gold_history_source_wave03.json"
        sha=ft._blob((ft.ROOT/path).read_bytes())
        sources={s["observanceId"]:s["research"] for s in batch["records"]}
        for rid,error,phrase in (
                ("world-aids-day","HOLD_CROSS_LANGUAGE_CONTAMINATION",
                 " The founding institutional sources reviewed do not identify a specific anniversary."),
                ("world-drowning-prevention-day","HOLD_DROWNING_MEANING_CHANGED",
                 " El hacinamiento es una causa importante pero evitable.")):
            row=copy.deepcopy(next(r for r in self.ledgers[1]["records"] if r["observanceId"]==rid))
            source=sources[rid]
            note=row["editorialResidualReview"]
            effective=ft._check_residual(row,source,path,sha,ft.ROOT,{})
            self.assertIsNone(ft.semantic_outlier(effective["en"],effective["es"],"es"))
            effective["es"]["origin"]+=phrase
            self.assertEqual(ft.quality(effective["en"],effective["es"],"es"),ft.QA)
            self.assertEqual(ft.semantic_outlier(effective["en"],effective["es"],"es"),error)
            note["localeOverrides"].setdefault("es",{})["origin"]=effective["es"]["origin"]
            note["candidateSha256"]=ft.fingerprint(effective)
            with self.subTest(rid=rid), self.assertRaisesRegex(ValueError,"EDITORIAL_CANDIDATE_CHANGED"):
                ft._check_residual(row,source,path,sha,ft.ROOT,{})

    def test_cycle02_reassesses_all_80_holds_without_changing_c01_rows_or_verdicts(self):
        ft=self.ft
        checks=0
        for ledger in self.ledgers:
            for row in ledger["records"]:
                decis=next((row[k] for k in ("editorialResidualReview","editorialCloseout","editorialClosure")
                            if k in row),{})
                self.assertEqual(ft.HOLD_REASSESSMENT in row,decis.get("verdict")=="HOLD")
                if ft.HOLD_REASSESSMENT in row:
                    ft._check_hold_reassessment(row)
                    checks+=1
        self.assertEqual(checks,80)
        self.assertEqual(self.report["editorialReadiness"]["admitted"],0)
        self.assertEqual(self.report["editorialReadiness"]["candidates"],139)
        self.assertEqual(self.report["editorialHoldReassessment"],{
            "reviewed":80,"admitted":0,"categories":{
                "HISTORY":37,"SOURCE_REBIND":18,"SOURCE":11,"CALENDAR":4,
                "CONTENT":2,"OPEN_EDITORIAL_FINDING":8}})

    def test_cycle02_hold_cannot_be_promoted_or_replaced_even_with_fresh_outer_pin(self):
        ft=self.ft
        for field,value in (
                ("verdict","CANDIDATE"),("publicationAuthorized",True),
                ("runtimeRichEditorialApproved",True),("candidateSha256","0"*64),
                ("priorRecordSha256","0"*64),("remainingBlocker",""),
                ("sourcePatch",{"firstObservedYear":2026}),("evidence",["http://example.invalid/"])):
            ledger,report=copy.deepcopy((self.ledgers[0],self.report))
            row=next(r for r in ledger["records"] if ft.HOLD_REASSESSMENT in r)
            row[ft.HOLD_REASSESSMENT][field]=value
            report["editorialReviewPins"]["2"]=ft.review_pin({r["observanceId"]:r for r in ledger["records"]})
            with self.subTest(field=field), patch.object(ft,"load",side_effect=[ledger,report]), (
                    self.assertRaisesRegex(ValueError,"INVALID_HOLD_REASSESSMENT")):
                ft.protected_rows(self.packs[0],ft.ROOT)

    def test_cycle02_actual_candidate_gate_rejects_rebinding_calendar_and_replay_drift(self):
        from tool.gold_history_admission_preflight import candidate_gate
        ft=self.ft
        i="world-aids-day"
        row=next(r for r in self.ledgers[1]["records"] if r["observanceId"]==i)
        note=row["editorialResidualReview"]
        src=next(r["research"] for r in self.packs[1]["records"] if r["observanceId"]==i)
        sp="data/editorial/batches/gold_history_source_wave03.json"
        data=ft._check_residual(row,src,sp,ft._blob((ft.ROOT/sp).read_bytes()),ft.ROOT,{})
        canonical={"id":i,"scope":"GLOBAL","countries":[],"authority":{"name":"WHO"},
                   "periodKind":"DAY","recurrenceRules":[{"kind":"FIXED_DATE","month":12,"day":1}]}
        orig={"observanceId":i,"sourceSixLocalePreviewQualified":False,
              "runtimeRichEditorialApproved":False,"primaryResearch":{**src,"locale":src["source"]}}
        def check(**kw):
            return candidate_gate(**({"row":row,"note":note,"data":data,"source":src,
                                     "before":canonical,"now":canonical,"prior":orig}|kw))
        self.assertIsNone(check())
        self.assertEqual(check(note={**note,"verdict":"HOLD"}),"HOLD")
        self.assertEqual(check(row={**row,"observanceId":"test-anniversary"}),"EDITORIAL_EXCLUSION")
        self.assertEqual(check(note={**note,"proposedSourceSha256":"0"*64,"sourcePatch":{}}),
                         "UNRESOLVED_SOURCE_OR_CALENDAR")
        self.assertEqual(check(note={**note,"candidateSha256":"0"*64}),"FROZEN_SOURCE_OR_CANDIDATE_CHANGED")
        self.assertEqual(check(now={**canonical,"recurrenceRules":[{"kind":"FIXED_DATE","month":11,"day":30}]}),
                         "CANONICAL_IDENTITY_OR_RECURRENCE_CHANGED")
        self.assertEqual(check(prior={**orig,"sourceSixLocalePreviewQualified":True}),"ALREADY_IN_RUNTIME_PREVIEW")
        new=copy.deepcopy(data);new["de"]["heading"]="Zu kurz"
        self.assertEqual(check(data=new,note={**note,"candidateSha256":ft.fingerprint(new)}),
                         "PREVIEW_LOCALE_SHAPE")
        with self.assertRaisesRegex(ValueError,"UNEXPECTED_ADMISSION_FLAG"):
            check(note={**note,"runtimePublished":True})

    def test_cycle02_preflight_rejects_unpinned_stack_identity_before_inspecting_sources(self):
        from tool.gold_history_admission_preflight import prepare
        ft=self.ft
        with tempfile.TemporaryDirectory() as d:
            stub=Path(d)/"catalog.json"
            ft.save(stub,{"datasetVersion":"fixture","records":[]})
            for unpinned in ("main","d448296","z"*40,"0"*39,True,None):
                with self.subTest(unpinned=unpinned), self.assertRaisesRegex(ValueError,"UNBOUND_CATALOG_OR_STACK"):
                    prepare(ft.ROOT,stub,stub,stub,stack_base=unpinned)

    def test_conflicting_wave04_output_cannot_replace_any_prior_work(self):
        ft=self.ft
        r=next(r for r in self.ledgers[2]["records"] if "editorialReview" in r)
        item=dict(r["locales"]["es"],observanceId=r["observanceId"],locale="es",
                  sourceSha256=r["sourceSha256"],runtimePublished=False,humanCertified=False)
        doc=dict(schemaVersion=1,mode=ft.MODE,wave=4,locale="es",sourceMainSha=ft.SOURCE_SHA,
                 sourceCatalogVersion=self.packs[2]["sourceCatalogVersion"],publicationAuthorized=False,
                 runtimePublished=False,humanCertified=False,sourceRecordCount=20,records=[item])
        with tempfile.TemporaryDirectory() as d:
            folder=Path(d)
            ft.save(folder/"wave04_es.json",doc)
            self.assertEqual(self.reconcile_into(folder),self.report)
            item["translation"]=dict(item["translation"],origin="not the reviewed origin")
            ft.save(folder/"wave04_es.json",doc)
            with patch.object(ft,"save") as write, self.assertRaisesRegex(ValueError,"PROTECTED_TRANSLATION_CONFLICT"):
                self.reconcile_into(folder)
            write.assert_not_called()

    def test_no_blind_overwrite_or_ambiguous_suffix(self):
        self.assertTrue(self.ft.excluded("synthetic-anniversary"))
        with tempfile.TemporaryDirectory() as d:
            folder=Path(d)
            file=folder/"gold_history_qwen_wave02_hold.json"
            file.write_text("unchanged")
            with self.assertRaisesRegex(ValueError,"ARCHIVE_REQUIRED_BEFORE_REWRITE"):
                reconcile(self.packs,self.plan,self.first,folder,folder)
            self.assertEqual(file.read_text(),"unchanged")

    def test_follow_up_is_bound_to_the_original_review_and_cannot_grant_release(self):
        for field,value in (("priorReviewSha256","0"*64),("publicationAuthorized",True),
                            ("humanCertified",True),("runtimePublished",True)):
            with self.subTest(field=field):
                def change(rows,_):
                    note=next(r["editorialFollowUp"] for r in rows if "editorialFollowUp" in r)
                    note[field]=value
                self.mutation(change,True,"INVALID_EDITORIAL_FOLLOW_UP")

    def test_first_open_cohort_excludes_previous_reviews_and_anniversaries(self):
        previous="2a18e538b22a3c257671b92b743284ef05523e95"
        current="60252d40a99f54566d7e36627a9d99fdf33f6977"
        records={r["observanceId"]:r for d in self.ledgers for r in d["records"]}
        order=[x["observanceId"] for b in self.packs for x in b["records"]]
        eligible=[rid for rid in order if not self.ft.excluded(rid)
                  and records[rid].get("editorialReview",{}).get("reviewedHead")!=previous]
        reviewed=[rid for rid in order if records[rid].get("editorialReview",{}).get("reviewedHead")==current]
        self.assertEqual(len(reviewed),100)
        self.assertEqual(reviewed,eligible[:100])
        self.assertEqual(sum(len(records[x]["pendingLocales"]) for x in reviewed),277)
        self.assertTrue(all(records[x]["pendingLocales"] for x in reviewed))

    def test_protected_wave02_skips_all_four_model_lanes(self):
        ft=self.ft
        with tempfile.TemporaryDirectory() as d, patch.dict("sys.modules",{"llama_cpp":None}):
            for loc in ft.TARGETS:
                path=Path(d)/f"wave02_{loc}.json"
                self.assertEqual(ft.lane(self.packs[0],loc,"/nonexistent.gguf",path,archive=ft.ROOT),0)
                self.assertEqual(ft.load(path)["records"],[])

    def test_previously_reviewed_ids_are_not_model_tasks(self):
        ft=self.ft
        for batch in self.packs:
            rows=ft.protected_rows(batch,ft.ROOT)
            for rid,row in rows.items():
                for loc in ft.TARGETS:
                    self.assertEqual(bool(ft.locked(row,loc)),ft.excluded(rid)
                                     or "editorialReview" in row
                                     or "editorialResidualReview" in row
                                     or loc not in row["pendingLocales"])


if __name__=="__main__":
    unittest.main()
