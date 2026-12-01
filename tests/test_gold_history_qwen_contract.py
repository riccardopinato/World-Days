"""Checks for source-locked translated histories and no premature publication."""
import unittest
from tool.fasttrack_qwen_gold_history import QA, quality, validate, finish, fingerprint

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
