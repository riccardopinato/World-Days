"""Two additional six-locale Gold histories must be admitted only from pinned sources."""
import copy
import json
import unittest

from tool.build_origin_review_index import ROOT, load_curated_gold_two

IDS=("international-asteroid-day","global-day-of-parents")
LOCALES={"en","it","es","fr","de","pt"}


def original_sources():
    src=ROOT/"data/editorial/batches/origin_stories_wave15_20261112.json"
    records=json.loads(src.read_text(encoding="utf-8"))["records"]
    originals={x["observanceId"]:x for x in records if x["observanceId"] in IDS}
    assert set(originals)==set(IDS)
    return originals


class CuratedGoldSixLocalesTests(unittest.TestCase):
    def test_exact_two_source_pinned_gold_histories_with_all_fields(self):
        stories=original_sources()
        approved=load_curated_gold_two(stories)
        self.assertEqual(approved,set(IDS))
        for rid in IDS:
            item=stories[rid]
            self.assertEqual(set(item["locale"]),LOCALES)
            en=item["locale"]["en"]
            for language in LOCALES:
                translated=item["locale"][language]
                self.assertEqual(len(en["facts"]),len(translated["facts"]))
                self.assertTrue(all(translated[k].strip()
                                    for k in ("heading","origin","promoter","purpose")))
                self.assertGreaterEqual(len(translated["origin"]),250)
            self.assertTrue(all(url.startswith("https://") for url in item["sources"]))

    def test_founder_is_correctly_the_un_general_assembly(self):
        stories=original_sources()
        load_curated_gold_two(stories)
        for rid in IDS:
            for lang in ("es","fr","de","pt"):
                promoter=stories[rid]["locale"][lang]["promoter"]
                self.assertGreater(len(promoter),70)
                self.assertNotIn("Generalsekretärin",promoter)
                self.assertNotIn("Generalkonferenz",promoter)
        parents=stories["global-day-of-parents"]["locale"]["it"]
        self.assertIn("Assemblea generale stessa",parents["promoter"])

    def test_mutated_source_original_is_held(self):
        stories=copy.deepcopy(original_sources())
        stories["global-day-of-parents"]["locale"]["en"]["facts"][0]="Altered historical fact"
        with self.assertRaises(AssertionError):
            load_curated_gold_two(stories)


if __name__=="__main__":
    unittest.main()
