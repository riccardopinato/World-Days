"""One owner-authorized, review-only successor of a frozen wave01 witness.

Archives stay the source of truth for their own versions. Nothing in this
module builds, imports, publishes, or certifies a six-language runtime record.
"""
from tool.fasttrack_qwen_gold_history import QA, fingerprint, quality

KEY = "editorialSourceSuccessor"
PRIMARY_URL = "https://digitallibrary.un.org/record/203204?ln=en&v=pdf"
AUTHORIZED = {
    "international-day-for-the-elimination-of-racial-discrimination": (
        "33b301fdaf648a9346cd65fb6aa5d4bd4945c3b4a62ae630c368ba3a4712e824",
        "e104b645e412cfb79a02c48012ca0b026ec08047c17d6bb998d14a929a10c10d",
        "102bdb5ab2ab55357cdc947643ef6033ecde54a43dc0c5bcf3d2e99ec4f94f75",
    ),
}
FLAGS = ("publicationAuthorized", "runtimePublished",
         "runtimeRichEditorialApproved", "humanCertified")
SCHEMA = {"schemaVersion", "sourceRevision", "basis", "authoritySource",
          "archivedRecordSha256", "priorSourceSha256", "proposedSourceSha256",
          "sourcePatch", "bilingualWitness", "candidateSha256", "targetReviews", *FLAGS}


def archived_row_hash(row):
    return fingerprint({k: v for k, v in row.items() if k != KEY})


def verify(row, original, open_locales, semantic_outlier):
    """Check both generations and return a receipt, never a merged-locale payload."""
    rid = row["observanceId"]
    note = row[KEY]
    fail = lambda why: ValueError("INVALID_SOURCE_SUCCESSOR:" + rid + ":" + why)
    if rid not in AUTHORIZED or rid.endswith("-anniversary"):
        raise fail("OUTSIDE_AUTHORIZED_SCOPE")
    if (not isinstance(note, dict) or set(note) != SCHEMA
            or type(note["schemaVersion"]) is not int or note["schemaVersion"] != 1
            or type(note["sourceRevision"]) is not int or note["sourceRevision"] != 2
            or note["basis"] != "OWNER_BOUNDED_PRIMARY_SOURCE_REVIEW_ONLY"
            or note["authoritySource"] != PRIMARY_URL
            or any(note[k] is not False for k in FLAGS)):
        raise fail("SCHEMA_OR_FLAGS")
    archive, successor, targets = AUTHORIZED[rid]
    if (note["archivedRecordSha256"] != archive or archived_row_hash(row) != archive
            or note["priorSourceSha256"] != original["researchInputSha256"]
            or row["sourceSha256"] != note["priorSourceSha256"]):
        raise fail("ARCHIVED_EVIDENCE_CHANGED")
    source = original["research"]
    patch = note["sourcePatch"]
    bi = note["bilingualWitness"]
    if (not isinstance(patch, dict) or set(patch) != {"reviewedAt", "sourceUrls"}
            or patch["reviewedAt"] != "2026-12-16"
            or patch["sourceUrls"] != [*source["sourceUrls"], PRIMARY_URL]
            or not isinstance(bi, dict) or set(bi) != {"en", "it"}
            or note["proposedSourceSha256"] != successor
            or fingerprint({**source, **patch, "source": bi}) != successor):
        raise fail("ALTERNATE_WITNESS_CHANGED")
    # Identity, introduced/firstObserved years and the calendar are never
    # part of the permitted patch. Archived ES and PT remain independently
    # valid only against the historical witness.
    slots = note["targetReviews"]
    if (not isinstance(slots, dict) or set(slots) != {"de", "fr"}
            or set(open_locales) != set(slots)):
        raise fail("OVERLAPPING_OR_UNAUTHORIZED_LOCALES")
    approved = {}
    for locale, cell in slots.items():
        if (not isinstance(cell, dict)
                or set(cell) != {"status", "sourceSha256", "translationSha256", "translation"}
                or cell["status"] != QA or cell["sourceSha256"] != successor
                or cell["translationSha256"] != fingerprint(cell["translation"])
                or quality(bi["en"], cell["translation"], locale) != QA
                or semantic_outlier(bi["en"], cell["translation"], locale)):
            raise fail("TARGET_NOT_SOURCE_BOUND")
        approved[locale] = cell["translation"]
    if note["candidateSha256"] != targets or fingerprint(approved) != targets:
        raise fail("APPROVED_TARGET_PAYLOAD_CHANGED")
    return {
        "sourceRevision": 2, "priorSourceSha256": note["priorSourceSha256"],
        "successorSourceSha256": successor, "candidateSha256": targets,
        "successorTargetLocales": sorted(approved), "fullProfileSameWitness": False,
        "authoritySource": PRIMARY_URL, **{k: False for k in FLAGS},
    }
