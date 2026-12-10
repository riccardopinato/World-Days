"""Independent AI localization audit: source hashes, duplicates and per-locale HOLD."""
import unittest
from tool.fasttrack_qwen_gold_history import QA,fingerprint
from tool.qa_gold_history_review import inspect, semantic_outlier

EN={
"heading":"Historic Environmental Day",
"origin":"The United Nations proclaimed the observance in 2018 to protect ecosystems and coordinate action worldwide.",
"promoter":"The United Nations General Assembly established the observance in 2018.",
"purpose":"The purpose is to protect nature and encourage sustainable practices.",
"facts":["The observance was created in 2018.","A public campaign connects local communities."]
}
ES={
"heading":"Día Ambiental Histórico",
"origin":"Las Naciones Unidas proclamaron la jornada en 2018 para proteger los ecosistemas y coordinar acciones en todo el mundo.",
"promoter":"La Asamblea General de las Naciones Unidas estableció la celebración en 2018.",
"purpose":"El objetivo es proteger la naturaleza y fomentar prácticas sostenibles.",
"facts":["La jornada fue creada en 2018.","Una campaña pública conecta comunidades locales."]
}
SRC_SHA="0f343468d99d5f37f8741d9ee839d82189922769"

def fixtures(translated=1):
 batch={"schemaVersion":1,"mode":"WORLD_DAYS_GOLD_STORY_SOURCE_PINNED_TRANSLATION_100",
  "sourceCatalogVersion":"2026.12.01.4","recordCount":100,
  "localeTasks":400,"sourceLocales":["en","it"],
  "targetLocales":["es","fr","de","pt"],"publicationAuthorized":False,"records":[]}
 review={"schemaVersion":1,"mode":"GOLD_HISTORICAL_STORY_QWEN_100_REVIEW_ONLY",
  "sourceMainSha":SRC_SHA,"sourceCatalogVersion":"2026.12.01.4",
  "eligibleSourceIds":100,"fourLocaleReadyIds":0,
  "localePairsPassingQa":translated,"localePairsRemaining":400-translated,
  "publicationAuthorized":False,"runtimePublished":False,
  "humanCertified":False,"records":[]}
 for n in range(100):
  rid=f"day-{n:03}"
  research={"id":rid,"sourceUrls":["https://www.un.org/test"],"reviewedAt":"2026-11-12",
  "introducedYear":2018,"firstObservedYear":None,"source":{"en":EN,"it":EN}}
  key=fingerprint(research)
  batch["records"].append({"observanceId":rid,"research":research,
   "researchInputSha256":key,"translationDrafts":{},"publicationAuthorized":False})
  locales={}
  if n<translated:
   locales["es"]={"status":QA,"translation":ES,"issues":[]}
  review["records"].append({"observanceId":rid,"sourceSha256":key,
   "sources":research["sourceUrls"],"runtimePublished":False,
   "locales":locales,"pendingLocales":["fr","de","pt"]})
 return batch,review

class SourceInstitutionLanguageOutlierTests(unittest.TestCase):
 def test_general_assembly_is_not_a_secretary_general(self):
  en={"heading":"International Asteroid Day",
      "origin":"The UN General Assembly adopted the date in 2016.",
      "promoter":"The General Assembly formally created the observance.",
      "purpose":"Inform the public and help them respond.",
      "facts":["The Assembly proclaimed the day in 2016."]}
  de={"heading":"Internationaler Asteroidentag",
      "origin":"Die Generalsekretärin erklärte den Tag im Jahr 2016.",
      "promoter":"Die Generalsekretärin schuf die Gedenkveranstaltung offiziell.",
      "purpose":"Die Öffentlichkeit über Risiken informieren.",
      "facts":["Die Entscheidung fiel im Jahr 2016."]}
  self.assertEqual(semantic_outlier(en,de,"de"),
      "HOLD_ORIGINAL_FOUNDING_BODY_MISMATCH")
  de["promoter"]="Die Generalversammlung der Vereinten Nationen erklärte den Tag offiziell."
  # The origin also has to name the correct founding body; fixing only the promoter is insufficient.
  self.assertEqual(semantic_outlier(en,de,"de"), "HOLD_CONFLICTING_FOUNDING_BODY")
  de["origin"]="Die Generalversammlung erklärte den Tag im Jahr 2016."
  self.assertIsNone(semantic_outlier(en,de,"de"))


 def test_invented_abbreviation_is_held_even_if_years_and_length_match(self):
  en={"heading":"Africa Industrialization Day",
      "origin":"The Organization of African Unity highlighted manufacturing in 1989.",
      "promoter":"The African unity organization advanced the proposal in 1989.",
      "purpose":"Improve national industrial capabilities.",
      "facts":["UN General Assembly acted in 1989.","Local markets expanded."]}
  translated={"heading":"Día de la industrialización africana",
      "origin":"La Organización de las Naciones Unidas para la Industrialización de África ONUIDA destacó la fabricación en 1989.",
      "promoter":"La organización de la unidad africana promovió la idea en 1989.",
      "purpose":"Mejorar las capacidades industriales nacionales.",
      "facts":["La Asamblea General de la ONU actuó en 1989.","Los mercados locales crecieron."]}
  self.assertEqual(semantic_outlier(en,translated,"es"),
      "HOLD_UNSUPPORTED_NEW_INSTITUTION_ACRONYM")

 def test_italian_words_leaking_into_french_are_held(self):
  en={"heading":"Africa Industrialization Day",
      "origin":"The African industrial agenda began in 1989.",
      "promoter":"The continent's regional organization.",
      "purpose":"Support economic transformation.",
      "facts":["The initiative was started in 1989."]}
  fr={"heading":"Journée de l'industrialisation africaine",
      "origin":"L'Organizzazione dell'Unità Africana a soutenu la manifatture en 1989.",
      "promoter":"Une organisation continentale.",
      "purpose":"Soutenir la transformation économique.",
      "facts":["L'initiative a débuté en 1989."]}
  self.assertEqual(semantic_outlier(en,fr,"fr"),
      "HOLD_CROSS_LANGUAGE_CONTAMINATION")

 def test_italian_leakage_beyond_original_wordlist(self):
  en={"heading":"Chernobyl Remembrance Day",
      "origin":"The disaster occurred in 1986.",
      "promoter":"The United Nations proclaimed the day.",
      "purpose":"Protect people and remember victims.",
      "facts":["The disaster occurred in 1986."]}
  fr={"heading":"Journée du souvenir de Tchernobyl",
      "origin":"L'incidente avvenne en 1986. La conférence fut organisée.",
      "promoter":"Les Nations unies ont proclamé la journée.",
      "purpose":"Protéger les populations et se souvenir des victimes.",
      "facts":["La catastrophe est survenue en 1986."]}
  self.assertEqual(semantic_outlier(en,fr,"fr"),"HOLD_CROSS_LANGUAGE_CONTAMINATION")
  fr["origin"]="L'accident est survenu en novembre 1986. La conférence a eu lieu ensuite."
  self.assertIsNone(semantic_outlier(en,fr,"fr"))

 def test_wrong_un_organ_even_if_promoter_says_general_assembly(self):
  en={"heading":"International Asteroid Day",
      "origin":"The UN General Assembly proclaimed the day in 2016.",
      "promoter":"The General Assembly established the day in 2016.",
      "purpose":"Encourage science cooperation.",
      "facts":["The year is 2016."]}
  de={"heading":"Internationaler Asteroidentag",
      "origin":"Die Generalkommission schuf diesen Tag im Jahr 2016.",
      "promoter":"Die Generalversammlung schuf diesen Tag im Jahr 2016.",
      "purpose":"Die internationale Forschung fördern.",
      "facts":["Das Jahr ist 2016."]}
  self.assertEqual(semantic_outlier(en,de,"de"),"HOLD_CONFLICTING_FOUNDING_BODY")

class IndependentGoldStoryAuditTests(unittest.TestCase):
 def test_missing_languages_hold_without_publishing(self):
  source,review=fixtures()
  report=inspect(source,review)
  self.assertEqual(report["sourceIds"],100)
  self.assertEqual(report["localePairsPassingIndependentQa"],1)
  self.assertEqual(report["remainingLocalePairs"],399)
  self.assertEqual(report["fourLocaleReadyForSemanticReview"],0)
  self.assertFalse(report["publicationAuthorized"])
  self.assertEqual(len(report["records"]),100)

 def test_duplicate_translation_flagged_for_review(self):
  source,review=fixtures(translated=2)
  report=inspect(source,review)
  self.assertEqual(report["localePairsPassingIndependentQa"],1)
  self.assertEqual(report["issues"].get("DUPLICATED_HISTORICAL_PARAGRAPH"),1)

 def test_excluded_anniversaries_never_pass_even_with_valid_translations(self):
  source,review=fixtures(translated=2)
  for index,rid in enumerate(("ca-statute-of-westminster-anniversary",
                              "ca-vimy-ridge-battle-anniversary")):
   source["records"][index]["observanceId"]=rid
   source["records"][index]["research"]["id"]=rid
   review["records"][index]["observanceId"]=rid
   # Recompute the immutable source fingerprint for this synthetic fixture.
   key=fingerprint(source["records"][index]["research"])
   source["records"][index]["researchInputSha256"]=key
   review["records"][index]["sourceSha256"]=key
  report=inspect(source,review)
  self.assertEqual(report["localePairsPassingIndependentQa"],0)
  self.assertEqual(report["issues"]["EXCLUDED_ANNIVERSARY"],8)
  self.assertEqual(report["fourLocaleReadyForSemanticReview"],0)
  self.assertFalse(report["publicationAuthorized"])
  self.assertEqual(len(report["records"]),100)
  for item in report["records"]:
   if item["observanceId"].endswith("-anniversary"):
    self.assertEqual(item["completeTargetLocales"],[])
    self.assertEqual(len(item["remainingTargetLocales"]),4)

 def test_any_anniversary_suffix_is_held_without_new_id_admission(self):
  source,review=fixtures(translated=1)
  # Synthetic fixture only: ensure a future source-locked anniversary cannot
  # evade the exclusion merely because it was not in the original denylist.
  rid="day-000-anniversary"
  source["records"][0]["observanceId"]=rid
  source["records"][0]["research"]["id"]=rid
  review["records"][0]["observanceId"]=rid
  key=fingerprint(source["records"][0]["research"])
  source["records"][0]["researchInputSha256"]=key
  review["records"][0]["sourceSha256"]=key
  report=inspect(source,review)
  self.assertEqual(report["localePairsPassingIndependentQa"],0)
  self.assertEqual(report["issues"]["EXCLUDED_ANNIVERSARY"],4)
  self.assertEqual(len(report["records"]),100)
  self.assertFalse(report["publicationAuthorized"])

 def test_source_tampering_blocks_review(self):
  source,review=fixtures()
  review["records"][0]["sources"]=["https://evil.example.com"]
  with self.assertRaises(ValueError):inspect(source,review)

if __name__=="__main__":unittest.main()
