"""Checks for source-locked translated histories and no premature publication."""
import unittest
import copy
from tool.fasttrack_qwen_gold_history import QA, quality, validate, finish, fingerprint, resume_structurally_validated

EN={"heading":"Historic Environmental Day",
"origin":"The United Nations proclaimed the observance in 2018 to protect ecosystems and coordinate action worldwide.",
"promoter":"The United Nations General Assembly established the observance in 2018.",
"purpose":"The purpose is to protect nature and encourage sustainable practices.",
"facts":["The observance was created in 2018.","A public campaign connects local communities."]}
ES={"heading":"Día Ambiental Histórico",
"origin":"Las Naciones Unidas proclamaron la jornada en 2018 para proteger los ecosistemas y coordinar acciones en todo el mundo.",
"promoter":"La Asamblea General de las Naciones Unidas estableció la celebración en 2018.",
"purpose":"El objetivo es proteger la naturaleza y fomentar prácticas sostenibles.",
"facts":["La jornada fue creada en 2018.","Una campaña pública conecta comunidades locales."]}

def sample():
 rows=[]
 for n in range(100):
  rid=f"day-{n:03}"
  research={"id":rid,"sourceUrls":["https://www.un.org/en/test"],"reviewedAt":"2026-11-12",
  "introducedYear":2018,"firstObservedYear":None,"source":{"en":EN,"it":EN}}
  rows.append({"observanceId":rid,"research":research,
  "researchInputSha256":fingerprint(research),"translationDrafts":{},"publicationAuthorized":False})
 return {"schemaVersion":1,"mode":"WORLD_DAYS_GOLD_STORY_SOURCE_PINNED_TRANSLATION_100",
  "sourceCatalogVersion":"2026.12.01.4","recordCount":100,"localeTasks":400,
  "sourceLocales":["en","it"],"targetLocales":["es","fr","de","pt"],
  "publicationAuthorized":False,"records":rows}

class QwenGoldHistoryTests(unittest.TestCase):
 def test_source_pins(self):
  self.assertEqual(len(validate(sample())),100)
  a=sample();a["records"][0]["research"]["sourceUrls"][0]="http://evil.example"
  with self.assertRaises(ValueError):validate(a)
 def test_qa_detects_changed_year_and_missing_facts(self):
  self.assertEqual(quality(EN,ES,"es"),QA)
  bad=dict(ES);bad["origin"]=bad["origin"].replace("2018","2019")
  self.assertIn("YEAR",quality(EN,bad,"es"))
  bad=dict(ES);bad["facts"]=bad["facts"][:1]
  self.assertEqual(quality(EN,bad,"es"),"HOLD_FACT_COUNT")
 def test_resume_reuses_only_source_pinned_validated_passes(self):
  a=sample(); rec=a["records"][0]
  prior={"schemaVersion":1,"mode":"GOLD_HISTORICAL_STORY_QWEN_100_REVIEW_ONLY",
    "sourceMainSha":"0f343468d99d5f37f8741d9ee839d82189922769",
    "sourceCatalogVersion":"2026.12.01.4","eligibleSourceIds":100,
    "runtimePublished":False,"publicationAuthorized":False,"humanCertified":False,
    "records":[{"observanceId":row["observanceId"],"sourceSha256":row["researchInputSha256"],
      "sources":row["research"]["sourceUrls"],"runtimePublished":False,
      "locales":({"es":{"status":QA,"translation":ES}} if i==0 else {})}
      for i,row in enumerate(a["records"])]}
  restored=resume_structurally_validated(prior,a,"es")
  self.assertEqual(len(restored),1)
  self.assertEqual(restored[rec["observanceId"]]["status"],QA)
  bad=dict(prior)
  bad["records"]=list(prior["records"])
  bad["records"][0]=dict(bad["records"][0],sourceSha256="0"*64)
  with self.assertRaisesRegex(ValueError,"CHANGED_SOURCE"):
   resume_structurally_validated(bad,a,"es")
  wrong=sample()
  wrong["records"][0]["research"]=copy.deepcopy(wrong["records"][0]["research"])
  wrong["records"][0]["research"]["source"]["en"]["origin"]="New research"
  wrong["records"][0]["researchInputSha256"]=fingerprint(wrong["records"][0]["research"])
  with self.assertRaisesRegex(ValueError,"CHANGED_SOURCE"):
   resume_structurally_validated(prior,wrong,"es")
  broken=dict(prior)
  broken["records"]=list(prior["records"])
  broken["records"][0]=dict(broken["records"][0],locales={"es":{"status":QA,
    "translation":dict(ES,origin=ES["origin"].replace("2018","2019"))}})
  with self.assertRaisesRegex(ValueError,"TRANSLATION_FAILS"):
   resume_structurally_validated(broken,a,"es")

 def test_single_locale_never_publishes_all_four(self):
  a=sample(); rec=a["records"][0]
  packet={"locale":"es","sourceMainSha":"0f343468d99d5f37f8741d9ee839d82189922769",
  "sourceCatalogVersion":"2026.12.01.4","publicationAuthorized":False,
  "records":[{"observanceId":rec["observanceId"],"sourceSha256":rec["researchInputSha256"],
  "translation":ES,"status":QA,"runtimePublished":False}]}
  doc=finish(a,{"es":packet})
  self.assertEqual(doc["localePairsPassingQa"],1)
  self.assertEqual(doc["fourLocaleReadyIds"],0)
  self.assertEqual(doc["localePairsRemaining"],399)
  self.assertFalse(doc["publicationAuthorized"])

if __name__=="__main__":unittest.main()
