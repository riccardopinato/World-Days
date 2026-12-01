#!/usr/bin/env python3
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "assets" / "data"
OUT = ROOT / "web" / "content"
BASE_URL = "https://riccardopinato.github.io/World-Days/content"

FILES = [
    "official_core.json",
    "occurrences_2026.json",
    "editorial_en.json",
    "editorial_it.json",
    "editorial_es.json",
    "editorial_fr.json",
    "editorial_de.json",
    "editorial_pt.json",
]

def load_json(name):
    path = DATA / name
    if not path.exists():
        raise SystemExit(f"missing generated content file: {path}")
    return json.loads(path.read_text(encoding="utf-8"))

# Provenance SHA/source URLs remain in source-controlled generated bundle and
# immutable review ledgers; EditorialEntry.fromJson does not consume these.
# Omitting this duplicated transport-only field from the remote payload is
# lossless for runtime content and keeps the strict 5 MiB CDN pack size gate.
# The sole additive admission boundary: all historical 947-specific checks
# have already run before content pack creation. This stage is also invoked
# by the separate, manually dispatched Web Preview workflow.
from publish_admitted_institutional_delta import run as publish_admitted_delta
preexisting_count = len(load_json("official_core.json")["records"])
if preexisting_count == 964:
    # All three independently admitted cohorts already rebuilt and verified.
    from fasttrack3_originator_ten import execute as verify_originator
    verify_originator(publish=False)
elif preexisting_count == 954:
    # The two UNESCO and five WHO/UNESCO admissions are present.
    from fasttrack3_promote_institutional_five import execute as verify_five
    verify_five(publish=False)
    from fasttrack3_originator_ten import execute as publish_originator
    publish_originator(publish=True)
elif preexisting_count in (947, 949):
    # Existing two-source admission; before the five-source final promotion.
    publish_admitted_delta()
else:
    raise SystemExit("unrecognized Fast Track 3 canonical count: " +
                     str(preexisting_count))

files = {}
for name in FILES:
    doc = load_json(name)
    if name.startswith("editorial_"):
        assert doc["schemaVersion"] == 2
        for item in doc["entries"]:
            item.pop("aiEditorialProvenance", None)
    files[name] = doc
seed = files["official_core.json"]
version = str(seed.get("datasetVersion", "")).strip()
if not version or not re.fullmatch(r"[A-Za-z0-9._-]+", version):
    raise SystemExit("invalid datasetVersion for remote content pack")

payload = {
    "schemaVersion": 1,
    "packId": "world-days-catalog",
    "version": version,
    "generatedAt": seed.get("generatedAt", ""),
    "files": files,
}

payload_bytes = (
    json.dumps(
        payload,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
    )
    + "\n"
).encode("utf-8")

sha256 = hashlib.sha256(payload_bytes).hexdigest()
filename = f"world-days-content-{version}.json"
manifest = {
    "schemaVersion": 1,
    "packId": "world-days-catalog",
    "version": version,
    "kind": "catalog",
    "sizeBytes": len(payload_bytes),
    "sha256": sha256,
    "payloadUrl": f"{BASE_URL}/{filename}",
    "generatedAt": seed.get("generatedAt", ""),
}

OUT.mkdir(parents=True, exist_ok=True)
for stale in OUT.glob("world-days-content-*.json"):
    stale.unlink()

(OUT / filename).write_bytes(payload_bytes)
(OUT / "manifest.json").write_text(
    json.dumps(manifest, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
    encoding="utf-8",
)

print(
    f"content pack built: version={version} "
    f"bytes={len(payload_bytes)} sha256={sha256}"
)
