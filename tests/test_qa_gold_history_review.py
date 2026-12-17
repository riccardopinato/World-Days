"""Independent AI localization audit: source hashes, duplicates and per-locale HOLD."""
import unittest
from copy import deepcopy
from unittest.mock import patch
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

class ReviewOnlySourceSuccessorTests(unittest.TestCase):
 def setUp(self):
  from tool import gold_history_source_successor as ss
  self.policy=ss
  self.source,self.review=fixtures()
  self.base=self.source["records"][0]
  self.row=self.review["records"][0]
  self.row["locales"]["pt"]={"status":QA,"issues":[],"translation":{
   "heading":"Dia histórico do meio ambiente",
   "origin":"As Nações Unidas proclamaram a data em 2018 para proteger os ecossistemas e coordenar ações em todo o mundo.",
   "promoter":"A Assembleia Geral das Nações Unidas estabeleceu a celebração em 2018.",
   "purpose":"O objetivo é proteger a natureza e promover práticas sustentáveis.",
   "facts":["A data foi estabelecida em 2018.","Uma campanha pública reúne comunidades locais."]}}
  self.row["locales"].update({l:{"status":"HOLD_TRANSLATION_QA","translation":None,"issues":[]}
                             for l in ("de","fr")})
  self.row["pendingLocales"]=["fr","de"]
  self.row["status"]="HOLD_PARTIAL"
  self.review["localePairsPassingQa"]=2
  self.review["localePairsRemaining"]=398
  prior=self.base["research"]
  bilingual=deepcopy(prior["source"])
  for lang in ("en","it"):
   bilingual[lang]["heading"]="Historic joint action for nature"
  changes={"reviewedAt":"2026-12-16","sourceUrls":[*prior["sourceUrls"],ss.PRIMARY_URL]}
  source_sha=fingerprint({**prior,**changes,"source":bilingual})
  targets={
   "de":{"heading":"Historischer gemeinsamer Einsatz für die Natur",
         "origin":"Die Vereinten Nationen riefen den Tag 2018 aus, um die Ökosysteme zu schützen und Maßnahmen weltweit zu koordinieren.",
         "promoter":"Die Generalversammlung der Vereinten Nationen führte den Gedenktag 2018 ein.",
         "purpose":"Ziel ist es, die Natur zu schützen und nachhaltige Praktiken zu fördern.",
         "facts":["Der Gedenktag wurde 2018 eingeführt.","Eine öffentliche Kampagne verbindet die örtlichen Gemeinschaften."]},
   "fr":{"heading":"Une action historique commune en faveur de la nature",
         "origin":"Les Nations Unies ont proclamé cette journée en 2018 pour protéger les écosystèmes et coordonner les actions à travers le monde.",
         "promoter":"L’Assemblée générale des Nations Unies a institué cette journée en 2018.",
         "purpose":"Le but est de protéger la nature et d’encourager les pratiques durables.",
         "facts":["La journée a été créée en 2018.","Une campagne publique rapproche les communautés locales."]},
  }
  self.note={"schemaVersion":1,"sourceRevision":2,"basis":"OWNER_BOUNDED_PRIMARY_SOURCE_REVIEW_ONLY",
    "authoritySource":ss.PRIMARY_URL,"archivedRecordSha256":fingerprint(self.row),
    "priorSourceSha256":self.row["sourceSha256"],"proposedSourceSha256":source_sha,
    "sourcePatch":changes,"bilingualWitness":bilingual,"candidateSha256":fingerprint(targets),
    "targetReviews":{l:{"status":QA,"sourceSha256":source_sha,"translationSha256":fingerprint(x),
                        "translation":x}for l,x in targets.items()},
    **{k:False for k in ss.FLAGS}}
  self.allow={self.row["observanceId"]:(fingerprint(self.row),source_sha,fingerprint(targets))}
  self.row[ss.KEY]=self.note

 def test_reviews_both_versions_without_mixing_them_or_reclassifying_adapter(self):
  from tool.fasttrack43_world_days_gold_adapter import adapt
  with patch.dict(self.policy.AUTHORIZED,self.allow,clear=True):
   r=inspect(self.source,self.review)
   adapter,ar=adapt(self.source,self.review)
  self.assertEqual(r["localePairsPassingIndependentQa"],2)
  self.assertEqual(r["versionedSourceReview"]["eligibleLocalePairsVerified"],4)
  self.assertEqual(r["versionedSourceReview"]["successorWitnessPairs"],2)
  self.assertEqual(r["versionedSourceReview"]["fourLocaleReadyOnSameWitness"],0)
  self.assertEqual(ar["candidateTranslatedLocaleSlots"],2)
  self.assertFalse(ar["runtimePublished"])
  for l in ("de","fr"):
   self.assertEqual(adapter[0]["locales"][l]["displayState"],"SOURCE_EN_FALLBACK_HOLD")
  self.assertEqual(r["records"][0]["sourceSuccessorReviewOnly"]["successorTargetLocales"],["de","fr"])

 def test_rejects_future_source_fabrication_even_if_recomputed(self):
  self.note["bilingualWitness"]["en"]["purpose"]+=" Altered after approval."
  self.note["proposedSourceSha256"]=fingerprint({**self.base["research"],**self.note["sourcePatch"],
                                                 "source":self.note["bilingualWitness"]})
  with patch.dict(self.policy.AUTHORIZED,self.allow,clear=True),self.assertRaisesRegex(ValueError,"ALTERNATE_WITNESS_CHANGED"):
   inspect(self.source,self.review)

 def test_rejects_mutated_archive_rehashed_by_submitter(self):
  self.row["locales"]["es"]["translation"]=dict(ES,heading="Día histórico mundial")
  self.note["archivedRecordSha256"]=self.policy.archived_row_hash(self.row)
  with patch.dict(self.policy.AUTHORIZED,self.allow,clear=True),self.assertRaisesRegex(ValueError,"ARCHIVED_EVIDENCE_CHANGED"):
   inspect(self.source,self.review)

 def test_rejects_translation_rehashed_after_editorial_approval(self):
  cell=self.note["targetReviews"]["fr"]
  cell["translation"]["heading"]="Une action célèbre pour la nature"
  cell["translationSha256"]=fingerprint(cell["translation"])
  self.note["candidateSha256"]=fingerprint({l:x["translation"] for l,x in self.note["targetReviews"].items()})
  with patch.dict(self.policy.AUTHORIZED,self.allow,clear=True),self.assertRaisesRegex(ValueError,"APPROVED_TARGET_PAYLOAD_CHANGED"):
   inspect(self.source,self.review)

 def test_rejects_foreign_locale_and_runtime_flag(self):
  with patch.dict(self.policy.AUTHORIZED,self.allow,clear=True):
   for change,error in (({"runtimePublished":True},"SCHEMA_OR_FLAGS"),
                        ({"targetReviews":{"es":self.note["targetReviews"]["de"]}},"OVERLAPPING_OR_UNAUTHORIZED_LOCALES")):
    with self.subTest(change=list(change)),self.assertRaisesRegex(ValueError,error):
     self.row[self.policy.KEY]={**self.note,**change}
     inspect(self.source,self.review)

 def test_rejects_successor_for_out_of_scope_or_permanently_excluded_id(self):
  source,review=deepcopy(self.source),deepcopy(self.review)
  with self.assertRaisesRegex(ValueError,"OUTSIDE_AUTHORIZED_SCOPE"):
   inspect(source,review)
  rid="day-000-anniversary"
  source["records"][0]["observanceId"]=review["records"][0]["observanceId"]=rid
  source["records"][0]["research"]["id"]=rid
  source["records"][0]["researchInputSha256"]=review["records"][0]["sourceSha256"]=fingerprint(source["records"][0]["research"])
  with self.assertRaisesRegex(ValueError,"EXCLUDED_ANNIVERSARY_SOURCE_SUCCESSOR"):
   inspect(source,review)

 def test_monotonic_recovery_does_not_replace_or_inject_successor(self):
  from tool.merge_gold_history_review import monotonic_merge
  earlier=deepcopy(self.review)
  earlier["records"][0].pop(self.policy.KEY)
  with patch.dict(self.policy.AUTHORIZED,self.allow,clear=True):
   replay=monotonic_merge(self.source,self.review,earlier)
   self.assertEqual(replay["records"][0],self.row)
   with self.assertRaisesRegex(ValueError,"RECOVERY_CANNOT_ADMIT_SOURCE_SUCCESSOR"):
    monotonic_merge(self.source,earlier,self.review)


class AddisAbabaAttributionTests(unittest.TestCase):
 """Exercise the actual ES cell, without building the catalog or invoking a model."""

 def setUp(self):
  import json
  from pathlib import Path
  from tool.export_gold_story_translation_wave import FIELDS
  base=Path(__file__).resolve().parents[1]/"data/editorial"
  def read(relative):
   return json.loads((base/relative).read_text(encoding="utf-8"))
  rid="africa-industrialization-day"
  def selected(data):
   return next(row for row in data["records"] if row["observanceId"]==rid)
  batch=read("batches/origin_stories_wave18_20261112.json")
  item=selected(batch)
  witness={"id":rid,"reviewedAt":batch["reviewedOn"],"sourceUrls":item["sources"],
           "introducedYear":item["introducedYear"],"firstObservedYear":item["firstObservedYear"],
           "source":{lang:{k:item["locale"][lang][k] for k in FIELDS} for lang in ("en","it")}}
  row=selected(read("reviews/gold_history_qwen_wave01_100.json"))
  self.assertEqual(fingerprint(witness),row["sourceSha256"])
  self.en=witness["source"]["en"]
  self.es=row["locales"]["es"]["translation"]
  self.source,self.review=fixtures()
  self.source["records"][0].update(observanceId=rid,research=witness,researchInputSha256=fingerprint(witness))
  self.review["records"][0]=row
  self.review.update(fourLocaleReadyIds=1,localePairsPassingQa=4,localePairsRemaining=396)

 def test_founder_is_not_the_later_organizer_in_any_of_three_fields(self):
  self.assertIsNone(semantic_outlier(self.en,self.es,"es"))
  self.assertIn("Asamblea General",self.es["promoter"])
  self.assertIn("A/RES/44/237",self.es["origin"])
  for field in ("origin","promoter","facts"):
   for wrong in ("Organización de las Naciones Unidas para la Industrialización (ONU Industrias)",
                 "UNIDO", "Asamblea General de la ONU"):
    with self.subTest(field=field,wrong=wrong):
     bad=deepcopy(self.es)
     text=bad["facts"][0] if field=="facts" else bad[field]
     altered=text.replace("Organización de la Unidad Africana",wrong)
     if field=="facts":bad["facts"][0]=altered
     else:bad[field]=altered
     self.assertEqual(semantic_outlier(self.en,bad,"es"),"HOLD_ADDIS_ABABA_INITIATOR")

 def test_stale_es_cannot_enter_source_only_import_or_replace_the_repair(self):
  from tool.fasttrack43_world_days_gold_adapter import adapt
  from tool.merge_gold_history_review import monotonic_merge
  stale=deepcopy(self.review)
  bad=stale["records"][0]["locales"]["es"]["translation"]
  bad["promoter"]=bad["promoter"].replace("Organización de la Unidad Africana","ONU Industrias")
  rows,summary=adapt(self.source,stale)
  self.assertEqual(rows[0]["locales"]["es"]["displayState"],"SOURCE_EN_FALLBACK_HOLD")
  self.assertEqual(summary["candidateTranslatedLocaleSlots"],3)
  merged=monotonic_merge(self.source,self.review,stale)
  self.assertEqual(merged["records"][0],self.review["records"][0])
  rows,summary=adapt(self.source,merged)
  self.assertEqual(rows[0]["locales"]["es"]["promoter"],self.es["promoter"])
  self.assertEqual(summary["candidateTranslatedLocaleSlots"],4)
  for flag in ("publicationAuthorized","runtimePublished","humanCertified"):
   self.assertIs(merged[flag],False)
  self.assertIs(summary["runtimePublished"],False)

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
