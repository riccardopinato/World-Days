#!/usr/bin/env python3
"""Adversarial tests; all example records are synthetic, not source assertions."""
import copy,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"tool"))
from fasttrack_institutional_intake import inspect,day

def sample():
    base="https://www.unesco.org/en/days/example"
    title="Synthetic Test Observance — Not a Real Day"
    return {
      "id":"synthetic-test-not-real","canonicalTitleEn":title,
      "authority":{"name":"Synthetic Institutional Test","type":"UNESCO","officiality":"OFFICIAL_UNESCO"},
      "sourceReviewedOn":"2026-11-10",
      "aliases":[],"scope":"GLOBAL","country":None,
      "localizedTitles":{l:title for l in ("en","it","es","fr","de","pt")},
      "recurrenceRules":[{"kind":"FIXED_DATE","month":4,"day":4}],
      "dateVectors":{str(y):f"{y}-04-04" for y in (2026,2027,2028)},
      "attestations":[{
        "url":base,"publisher":"Synthetic UNESCO Test",
        "originId":"synthetic-test-2026","sourceClass":"PRIMARY_ORIGINATOR",
        "reportedDate":"2026-04-04",
        "eventExcerpt":"Synthetic test date, not a real observance",
      }],
      "annualRuleEvidenceUrl":base,
      "identityReviewed":True,"identityEvidenceUrl":base,
      "introducedYear":None,"editorialApproval":{
        "status":"QUALIFIED_APPROVED","reviewer":"Synthetic test only",
        "evidenceUrl":base,
      },
    }
def trust_fixture():
    return {"id":"known-test-host","canonicalTitleEn":"Synthetic Host Fixture",
            "aliases":[],"sources":[{"tier":"A_PRIMARY","url":"https://www.unesco.org/en/days/fixture"}]}
def check(record,original=None):
    return inspect({"schemaVersion":1,"batchId":"synthetic-test","count":1,"records":[record]},
                   [trust_fixture(),*(original or [])],{"IT","US"})["records"][0]

class BulkGateTests(unittest.TestCase):
    def test_synthetic_complete_structural_record(self):
        self.assertEqual(check(sample())["status"],"RESEARCH_REVIEWABLE")
        self.assertFalse(check(sample())["humanCertified"])
        self.assertFalse(check(sample())["runtimePublished"])
    def test_duplicate_id_fail(self):
        rec=sample()
        self.assertIn("DUPLICATE_ID",check(rec,[{"id":rec["id"],"canonicalTitleEn":"Different title","aliases":[]}])["blockers"])
    def test_alias_collision_fail(self):
        rec=sample();rec["aliases"]=["World Hearing Day"]
        self.assertIn("ALIAS_COLLISION",check(rec,[{"id":"world-hearing-day","canonicalTitleEn":"World Hearing Day","aliases":[]}])["blockers"])
    def test_multiple_mirrors_are_one_origin(self):
        rec=sample()
        for i in range(4):
            ev=copy.deepcopy(rec["attestations"][0])
            ev["url"]=f"https://www.unesco.org/en/days/synthetic-mirror-{i}"
            rec["attestations"].append(ev)
        r=check(rec)
        self.assertEqual(r["pages"],5)
        self.assertEqual(r["documentOrigins"],1)
        self.assertEqual(r["primaryOrigins"],1)
    def test_one_conflicting_date_blocks_even_if_other_five_agree(self):
        rec=sample();bad=copy.deepcopy(rec["attestations"][0]);bad["url"]="https://www.unesco.org/en/days/conflict";bad["originId"]="another-source";bad["reportedDate"]="2026-04-05"
        rec["attestations"].append(bad)
        self.assertIn("CONTRADICTORY_DATE",check(rec)["blockers"])
    def test_editorial_approval_cannot_be_inferred_from_ai_json(self):
        rec=sample()
        claimed=check(rec)
        self.assertTrue(claimed["editorialApprovalClaimedNotVerified"])
        self.assertEqual(claimed["status"], "RESEARCH_REVIEWABLE")
        rec["editorialApproval"]={"status":"PENDING"}
        unclaimed=check(rec)
        self.assertFalse(unclaimed["editorialApprovalClaimedNotVerified"])
        self.assertEqual(unclaimed["status"], "RESEARCH_REVIEWABLE")
    def test_national_country_must_be_supported(self):
        rec=sample();rec["country"]="ZZ";rec["scope"]="NATIONAL"
        self.assertIn("UNSUPPORTED_COUNTRY",check(rec)["blockers"])
    def test_future_year_vector_is_required(self):
        rec=sample();rec["dateVectors"]["2028"]="2028-04-05"
        self.assertIn("YEAR_VECTORS_NOT_VERIFIED",check(rec)["blockers"])
    def test_missing_primary_authority_blocks(self):
        rec=sample();rec["attestations"][0]["sourceClass"]="SECONDARY_REPOST"
        self.assertIn("PRIMARY_ORIGINATOR_MISSING",check(rec)["blockers"])
    def test_calendar_rules(self):
        self.assertEqual(day({"kind":"LAST_WEEKDAY","month":1,"weekday":7},2027),"2027-01-31")
        self.assertEqual(day({"kind":"NTH_WEEKDAY","month":11,"weekday":4,"occurrence":1},2028),"2028-11-02")
    def test_batch_fifty_synthetic_distinct_records(self):
        batch=[]
        for i in range(50):
            r=sample();r["id"]=f"synthetic-test-{i}";r["canonicalTitleEn"]+=f" {i}";r["localizedTitles"]={l:r["canonicalTitleEn"] for l in r["localizedTitles"]};batch.append(r)
        result=inspect({"schemaVersion":1,"batchId":"synthetic-50","count":50,"records":batch},[trust_fixture()],set())
        self.assertEqual(result["recordCount"],50)
        self.assertEqual(result["researchReviewable"],50)
        self.assertFalse(result["publicationAuthorized"])
        self.assertFalse(result["runtimeChanged"])
    def test_alias_collision_across_future_rows_is_order_independent(self):
        first=sample()
        second=sample()
        second["id"]="synthetic-other"
        second["canonicalTitleEn"]="Other Imaginary Annual Day"
        second["localizedTitles"]={l:second["canonicalTitleEn"] for l in second["localizedTitles"]}
        first["aliases"]=["Other Imaginary Annual Day"]
        result=inspect({"schemaVersion":1,"batchId":"synthetic-two",
                        "count":2,"records":[first,second]},[trust_fixture()],set())
        self.assertEqual(result["blocked"],2)
        self.assertIn("ALIAS_COLLISION",result["records"][0]["blockers"])
        self.assertIn("TITLE_OR_ALIAS_COLLISION",result["records"][1]["blockers"])

    def test_unicode_alias_normalization_is_lossless_for_accent_collision(self):
        rec=sample()
        rec["aliases"]=["Journée mondiale"]
        prior={"id":"existing-accent","canonicalTitleEn":"Journee mondiale","aliases":[]}
        self.assertIn("ALIAS_COLLISION",check(rec,[prior])["blockers"])

    def test_invalid_weekday_rejected_before_bounded_search(self):
        with self.assertRaisesRegex(ValueError,"weekday"):
            day({"kind":"LAST_WEEKDAY","month":1,"weekday":9},2026)
        with self.assertRaisesRegex(ValueError,"weekday"):
            day({"kind":"LAST_WEEKDAY","month":1,"weekday":0},2026)
        with self.assertRaisesRegex(ValueError,"does not exist"):
            day({"kind":"NTH_WEEKDAY","month":2,"weekday":1,"occurrence":5},2027)

    def test_more_than_50_rows_are_rejected_fail_closed(self):
        rows=[]
        for i in range(51):
            item=sample()
            item["id"]=f"test-nonreal-{i}"
            item["canonicalTitleEn"]+=f" {i}"
            item["localizedTitles"]={l:item["canonicalTitleEn"] for l in item["localizedTitles"]}
            rows.append(item)
        with self.assertRaisesRegex(ValueError,"0..50"):
            inspect({"schemaVersion":1,"batchId":"too-many","count":51,
                     "records":rows},[trust_fixture()],set())

    def test_unknown_new_institution_host_must_wait_for_review(self):
        item=sample()
        item["attestations"][0]["url"]="https://example-new-agency.gov/observance"
        self.assertIn("PRIMARY_HOST_NOT_IN_EXISTING_TRUSTED_CATALOG",
                      check(item)["blockers"])

    def test_report_never_claims_publication_for_source_reviewable_batch(self):
        r=sample()
        report=inspect({"schemaVersion":1,"batchId":"test-hold","count":1,
                        "records":[r]},[trust_fixture()],set())
        self.assertEqual(report["researchReviewable"],1)
        self.assertFalse(report["publicationAuthorized"])
        self.assertFalse(report["humanCertified"])
        self.assertFalse(report["runtimeChanged"])
        self.assertTrue(all(not row["runtimePublished"] for row in report["records"]))

    def test_null_or_nontext_localized_titles_block_individual_record(self):
        for invalid in (None, 42, {"fake": "title"}, ""):
            with self.subTest(value=invalid):
                r=sample()
                r["localizedTitles"]["it"]=invalid
                result=check(r)
                self.assertEqual(result["status"],"BLOCKED")
                self.assertIn("MISSING_LOCALES",result["blockers"])
        r=sample()
        r["localizedTitles"]=None
        self.assertIn("MISSING_LOCALES",check(r)["blockers"])

    def test_malformed_nested_metadata_does_not_abort_valid_neighbor(self):
        valid=sample()
        bad=sample()
        bad["id"]="synthetic-malformed"
        bad["canonicalTitleEn"]="Malformed Synthetic Non Real Day"
        bad["aliases"]=43
        bad["authority"]=None
        bad["categories"]=[{"not": "hashable"}]
        bad["visualKey"]=[]
        bad["localizedTitles"]=None
        bad["attestations"]=None
        bad["annualRuleEvidenceUrl"]=None
        bad["identityEvidenceUrl"]=None
        bad["editorialApproval"]="QUALIFIED_APPROVED"
        result=inspect({"schemaVersion":1,"batchId":"synthetic-mixed",
                        "count":2,"records":[valid,bad]},[trust_fixture()],set())
        self.assertEqual(result["researchReviewable"],1)
        self.assertEqual(result["blocked"],1)
        self.assertEqual(result["records"][0]["status"],"RESEARCH_REVIEWABLE")
        self.assertEqual(result["records"][1]["status"],"BLOCKED")
        self.assertTrue({"BAD_ALIASES","AUTHORITY_METADATA_MISSING",
                         "MISSING_LOCALES","BAD_SOURCE_EVIDENCE"}.issubset(
                         set(result["records"][1]["blockers"])))
        self.assertFalse(result["publicationAuthorized"])

    def test_authority_officiality_unhashable_is_individual_block(self):
        r=sample()
        r["authority"]["officiality"]=[]
        self.assertIn("AUTHORITY_CLASS_UNSUPPORTED",check(r)["blockers"])

    def test_empty_template_is_safe(self):
        result=inspect({"schemaVersion":1,"batchId":"empty-template","count":0,"records":[]},[],set())
        self.assertEqual(result["researchReviewable"],0)
        self.assertFalse(result["publicationAuthorized"])

if __name__=="__main__":unittest.main()
