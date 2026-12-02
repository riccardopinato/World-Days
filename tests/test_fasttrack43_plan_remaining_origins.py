"""Future 100-ID gold waves are independent, sourced and do not duplicate wave 1."""
import unittest
from tool.fasttrack43_plan_remaining_origins import prepare
from tool.export_gold_story_translation_wave import export


def fixtures(n=205):
    locale = {
        lang: {"heading":"Heading for a historical founding milestone",
               "origin":"The original founding event and its relevant date are documented.",
               "promoter":"The original historical organization and institution are sourced.",
               "purpose":"The purpose is described only as supported by those sources.",
               "facts":["Year and date from original source.","Another primary source fact."]}
        for lang in ("en","it")
    }
    ledger={"records":[
        {"observanceId":f"day-{k:03}","originResearchStatus":"PRIMARY_RESEARCHED_ORIGIN_IT_EN",
         "sourceStructuredLocaleCodes":["en","it"],
         "primaryResearch":{"sourceUrls":["https://www.un.org/test"],
           "reviewedAt":"2026-11-12","introducedYear":None,"firstObservedYear":None,
           "locale":locale}}
        for k in range(n)]}
    queue={"batches":[{"records":[
        {"observanceId":f"day-{k:03}","workLane":"TRANSLATE_EXISTING_SOURCE_HISTORY"}
        for k in range(n)]}]}
    core={"datasetVersion":"2026.12.01.4","records":[
        {"id":f"day-{k:03}","canonicalTitleEn":f"Day {k}"}
        for k in range(n)]}
    wave1=export(ledger,queue,core)
    return ledger,queue,core,wave1


class FutureSourceWaveTests(unittest.TestCase):
    def test_205_source_ids_split_into_100_then_100_plus_5(self):
        a,b,c,d=fixtures()
        packs,meta=prepare(a,b,c,d)
        self.assertEqual([x["recordCount"] for x in packs],[100,5])
        self.assertEqual(meta["remainingUntranslatedSourceIDs"],105)
        self.assertEqual(meta["remainingLocaleTasks"],420)
        self.assertFalse(meta["publicationAuthorized"])
        sourceIDs=set(x["observanceId"] for x in d["records"])
        futureIDs={x["observanceId"] for p in packs for x in p["records"]}
        self.assertFalse(sourceIDs & futureIDs)
        self.assertEqual(len(futureIDs),105)
        self.assertTrue(all(not row["translationDrafts"] and not row["publicationAuthorized"]
                            for p in packs for row in p["records"]))

    def test_first_wave_reordering_rejected(self):
        a,b,c,d=fixtures()
        d["records"][0],d["records"][1]=d["records"][1],d["records"][0]
        with self.assertRaisesRegex(ValueError,"FIRST_100_SOURCE_WAVE_CHANGED"):
            prepare(a,b,c,d)

    def test_missing_source_hold_not_a_generated_founder(self):
        a,b,c,d=fixtures()
        a["records"][101]["primaryResearch"]["sourceUrls"]=[]
        with self.assertRaisesRegex(ValueError,"MISSING_ORIGIN_RESEARCH"):
            prepare(a,b,c,d)


if __name__=="__main__":
    unittest.main()
