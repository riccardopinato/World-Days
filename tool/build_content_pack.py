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
from fasttrack3_promote_institutional_five import execute as promote_five
from fasttrack3_originator_ten import execute as promote_ten
from fasttrack3_primary_global41 import execute as promote_global41

present = len(load_json("official_core.json")["records"])
if present not in (947, 949, 954, 964, 1005):
    raise SystemExit("unrecognized Fast Track 3 canonical count: " + str(present))
if present in (947, 949):
    publish_admitted_delta()
    present = 949
if present == 949:
    promote_five(publish=True)
    present = 954
if present == 954:
    promote_ten(publish=True)
    present = 964
if present == 964:
    promote_global41(publish=True)
    present = 1005
if present == 1005:
    promote_global41(publish=False)
if len(load_json("official_core.json")["records"]) != 1005:
    raise SystemExit("not a fully admitted Fast Track 3 content pack")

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
