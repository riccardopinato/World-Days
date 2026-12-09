#!/usr/bin/env python3
"""Fail closed: source-researched draft origins are NOT six-locale approved rich editorial."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
index = json.loads((ROOT / "assets/data/origin_review_index.json").read_text(encoding="utf-8"))
catalog = json.loads((ROOT / "assets/data/official_core.json").read_text(encoding="utf-8"))
registry = json.loads((ROOT / "data/editorial/registry/pending_origin_story_prs_20261112.json").read_text(encoding="utf-8"))
dart = (ROOT / "lib/features/detail/observance_detail_page.dart").read_text(encoding="utf-8")
entries = index["records"]
assert index["recordCount"] == len(entries) == len(catalog["records"])
assert index["reviewedRichOriginCount"] >= 57
assert all(item.get("runtimeRichEditorialApproved") is False for item in entries), "Unapproved origin content reached the rich-publication lane"
card = (ROOT / "lib/features/detail/universal_origin_story_card.dart").read_text(encoding="utf-8")
assert "UniversalOriginStoryCard(" in dart, "Detail must display the universal source-bound history for every day"
assert "row?['originResearchStatus'] ==" in card, "Source research needs an explicit provenance status gate"
assert "'PRIMARY_RESEARCHED_ORIGIN_IT_EN'" in card, "Research must be individually origin-reviewed"
assert "row?['runtimeResearchPreviewAllowed'] == true" in card, "Unapproved research must never display"
assert "row?['primaryResearch'] is Map" in card, "Origin review data must exist before research is shown"
assert "sourceStructuredLocaleCodes" in card and "sourceStructuredLocales.contains(locale)" in card, "Translated source-research locale must require the pinned per-ID source gate"
assert index.get("sourceSixLocalePreviewCount") == 7, "Exactly five original and two additional source-checked historical previews"
assert len(index.get("sourceSixLocalePreviewIds", [])) == 7
assert index.get("sourceCuratedGoldHistoricalCount") == 2
assert sum(e.get("sourceSixLocalePreviewQualified") is True for e in entries) == 7
for entry in entries:
 approved = entry.get("sourceStructuredLocaleCodes", [])
 assert approved == (["en","it","es","fr","de","pt"] if entry.get("sourceSixLocalePreviewQualified") else ["en","it"] if entry["primaryResearch"] else [])
 if entry["primaryResearch"] is not None:
  assert set(approved) <= set(entry["primaryResearch"]["locale"])
assert all(not x.get("runtimeRichEditorialApproved") for x in entries), "Research previews are not human certifications"
assert "l10n.originCardResearchNotice" in card, "Specific origins must carry visible non-human-certification disclosure"
assert "l10n.originCardResearchPending" in card, "Missing source-specific historical evidence requires a visible pending state"
assert "l10n.originCardFounderPending" in card, "Canonical authority must not be mislabeled as original founder"
assert "originCardEnglishFallback" in card, "English fallback must be explicitly disclosed in other locales"
assert "l10n.detailHistoryPending" in card, "Missing founding history cannot be filled with fabricated text"
assert "editorial.status == 'AI_SOURCE_REVIEWED_SIX_LOCALE'" in dart, "AI source-reviewed Rich Editorial must disclose review level"
assert all(item.get("runtimeResearchPreviewAllowed") is (item["primaryResearch"] is not None) for item in entries), "Only source-researched origins can be previewed"
assert all(item.get("researchPreviewStatus") == ("SOURCE_RESEARCHED_SIX_LOCALE_AI_QA_NOT_HUMAN_CERTIFIED" if item.get("sourceSixLocalePreviewQualified") else "SOURCE_RESEARCHED_EN_IT_NOT_HUMAN_CERTIFIED" if item["primaryResearch"] is not None else None) for item in entries), "Research preview must not claim human certification"
batches = registry["batches"]
assert len(batches) == registry["pendingPrCount"] and len(batches) >= 0
assert len({batch["pr"] for batch in batches}) == len(batches)
ids = [oid for batch in batches for oid in batch["observanceIds"]]
assert len(ids) == registry["pendingUniqueDraftCount"]
assert len(ids) == len(set(ids)), "Duplicate pending observance IDs"
canonical = {item["id"] for item in catalog["records"]}
assert set(ids) <= canonical, "Unregistered observance outside canonical catalog"
researched_ids = {entry["observanceId"] for entry in entries if entry["primaryResearch"] is not None}
assert not set(ids) & researched_ids, "A researched origin on main cannot remain marked as an open PR draft"
assert all(batch["storyCount"] == len(batch["observanceIds"]) for batch in batches)
assert all(batch["sourceLinkedDraftLocales"] == ["en", "it"] for batch in batches)
assert all(batch["qualifiedSixLocaleApproval"] is False and batch["runtimeRichEditorialApproved"] is False for batch in batches)
print("ORIGIN_RUNTIME_APPROVAL_GATE PASS", "researched", index["reviewedRichOriginCount"], "pending_pr_stories", len(ids), "runtime_approved", 0)
