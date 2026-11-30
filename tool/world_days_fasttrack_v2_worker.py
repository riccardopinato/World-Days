#!/usr/bin/env python3
"""World Days Fast Track 2.0 worker: stage previously authored, source-pinned prose.

This is NOT an LLM generator. It never writes new historical claims or translates
texts; editorial authorship remains upstream, and the domain importer remains the
only authority for potential runtime publication.
"""
import json
import sys


def main():
    job = json.load(sys.stdin)
    if job.get("schemaVersion") != 1 or job.get("privacy") != "PUBLIC_EDITORIAL":
        raise ValueError("public editorial input required")
    langs = job["locales"]
    output = []
    for item in job["records"]:
        source = item["payload"]["sourceRecord"]
        if source.get("id") != item["id"]:
            raise ValueError("immutable ID mismatch")
        if set(source.get("narratives", {})) != set(langs):
            raise ValueError("missing authored locales")
        output.append({
            "id": item["id"],
            "locales": source["narratives"],
            "sourceEvidence": source.get("sourceEvidence", []),
            "sourceBlobSha": item["payload"]["sourceBlobSha"],
            "previouslyAuthored": True,
        })
    json.dump({"records": output}, sys.stdout, ensure_ascii=False)


if __name__ == "__main__":
    main()
