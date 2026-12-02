"""Verify all next source-locked Gold history cohorts, no inferred publication."""
import copy
from pathlib import Path
import tempfile
import unittest

from test_fasttrack43_plan_remaining_origins import fixtures
from tool.fasttrack43_plan_remaining_origins import prepare
from tool.fasttrack_qwen_future_waves import (
    validate, validate_cohorts, reconcile,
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

    def test_no_model_output_must_be_all_hold(self):
        with tempfile.TemporaryDirectory() as d:
            folder=Path(d)
            result=reconcile(self.packs,self.manifest,self.first,
                             folder/"missing",folder/"output")
            self.assertEqual(result["sourceIds"],220)
            self.assertEqual(result["localeSlots"],880)
            self.assertEqual(result["localePairsPassingIndependentQa"],0)
            self.assertEqual(result["localePairsRemaining"],880)
            self.assertFalse(result["publicationAuthorized"])
            self.assertFalse(result["runtimePublished"])
            self.assertTrue((folder/"output"/"manifest.json").exists())
            self.assertEqual([x["sourceIds"] for x in result["waves"]],[100,100,20])


if __name__=="__main__":
    unittest.main()
