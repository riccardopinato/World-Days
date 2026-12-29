#!/usr/bin/env python3
"""Fast Track 4: content-addressed, checked legacy-947 build snapshot.

Pilot only: the production Development checks remain independent and mandatory.
Cache may skip historical generation but NEVER skips the additive admission
importers, content-pack validation or independent full-build equivalence gate.
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tarfile
import tempfile

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "tool/fasttrack3_build_all.sh"
CACHE = ROOT / "build/fasttrack4_legacy947.tar.gz"
REPORT = ROOT / "build/fasttrack4_incremental_report.json"
MARKER = "python3 -m unittest discover -s tests -p test_fasttrack_ia3_institutional_admission.py -v"
START = "python3 tool/market_wave04.py"
VERSION = "WORLD_DAYS_FASTTRACK4_LEGACY947_SNAPSHOT_V1"
LANGS = ("en", "it", "es", "fr", "de", "pt")
INPUT_PREFIX = ("tool/", "data/", "reports/", "assets/", "tests/")
INPUT_FILES = ("pubspec.yaml", "pubspec.lock")
# Only source files consumed by the additive 41-ID admission *after* the
# 947-record snapshot boundary. Unknown files always invalidate the cache.
LEGACY_STAGE_ONLY_EXCLUSIONS = frozenset({
    "data/intake/fasttrack3_primary_global41_20261201.json",
    "data/editorial/admissions/fasttrack3_primary_global41_admission_20261201.json",
})
OUTPUT_PREFIX = ("assets/data/", "reports/", "build/")
COMPARED_PREFIX = ("assets/data/", "web/content/")
MAX_FILE = 48 * 1024 * 1024
MAX_TOTAL = 256 * 1024 * 1024


def digest(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def git(*args: str, root: Path = ROOT) -> bytes:
    return subprocess.check_output(("git", *args), cwd=root, stderr=subprocess.PIPE)


def input_fingerprint(root: Path = ROOT, *, phase: str = "legacy") -> str:
    if phase not in ("legacy", "full"):
        raise ValueError("UNSUPPORTED_SOURCE_FINGERPRINT_PHASE")
    files = sorted(x.decode() for x in git("ls-files", "-z", root=root).split(b"\0") if x)
    names = [name for name in files if name.startswith(INPUT_PREFIX) or name in INPUT_FILES]
    if phase == "legacy":
        names = [name for name in names if name not in LEGACY_STAGE_ONLY_EXCLUSIONS]
    h = hashlib.sha256()
    h.update((VERSION + "\0").encode())
    for name in names:
        path = root / name
        if not path.is_file() or path.is_symlink():
            raise ValueError("Missing or nonregular source: " + name)
        b = path.read_bytes()
        h.update(name.encode("utf-8") + b"\0" + str(len(b)).encode("ascii") + b"\0")
        h.update(hashlib.sha256(b).digest())
    if not names or not SCRIPT.is_file():
        raise ValueError("No versioned source files")
    return h.hexdigest()


def scripts() -> tuple[str, str]:
    text = SCRIPT.read_text(encoding="utf-8")
    lines = text.splitlines(keepends=True)
    starts = [i for i, line in enumerate(lines) if line.strip() == START]
    markers = [i for i, line in enumerate(lines) if line.strip() == MARKER]
    if len(starts) != 1 or len(markers) != 1 or not 0 < starts[0] < markers[0]:
        raise ValueError("Build script changed: split marker unavailable")
    preamble = "".join(lines[:starts[0]])
    if 'set -euo pipefail' not in preamble or 'cd "$(dirname "$0")/.."' not in preamble:
        raise ValueError("Unexpected legacy build shell preamble")
    return "".join(lines[:markers[0]]), preamble + "".join(lines[markers[0]:])


def run_stage(code: str, label: str, root: Path = ROOT) -> None:
    target = root / "build" / ("fasttrack4_" + label + ".sh")
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(code, encoding="utf-8")
    # Script resides one level below root, just like original tool/ script.
    subprocess.run(["bash", str(target)], cwd=root, check=True)


def validate_legacy(root: Path = ROOT) -> None:
    src = root / "assets/data"
    core = json.loads((src / "official_core.json").read_text(encoding="utf-8"))
    rows = core.get("records")
    if not isinstance(rows, list) or len(rows) != 947:
        raise ValueError("Legacy baseline no longer has exactly 947 records")
    ids = [r["id"] for r in rows]
    if len(ids) != len(set(ids)):
        raise ValueError("Legacy canonical IDs not unique")
    master_order = None
    for lang in LANGS:
        doc = json.loads((src / ("editorial_" + lang + ".json")).read_text(encoding="utf-8"))
        entries = doc.get("entries")
        if not isinstance(entries, list) or len(entries) != 947:
            raise ValueError("Legacy locale incomplete: " + lang)
        locale_ids = [r["observanceId"] for r in entries]
        if len(set(locale_ids)) != 947 or set(locale_ids) != set(ids):
            raise ValueError("Legacy locale identity mismatch: " + lang)
        if master_order is None:
            master_order = locale_ids
        elif locale_ids != master_order:
            raise ValueError("Legacy translations out of master order: " + lang)
    days = json.loads((src / "occurrences_2026.json").read_text(encoding="utf-8"))
    if len(days.get("dateIndex", [])) != 365:
        raise ValueError("Incomplete legacy calendar index")


def is_output(name: str) -> bool:
    if name.startswith("assets/data/"):
        return name.endswith(".json") and "/" not in name[len("assets/data/"):]
    if name.startswith("reports/"):
        return name.endswith(".json")
    if name.startswith("build/") and not name.startswith("build/fasttrack4"):
        return name.endswith(".json")
    return False


def output_paths(root: Path = ROOT) -> list[str]:
    result = []
    for prefix in OUTPUT_PREFIX:
        target = root / prefix
        if not target.exists():
            continue
        for path in target.rglob("*"):
            if path.is_file():
                name = path.relative_to(root).as_posix()
                if is_output(name):
                    if path.is_symlink():
                        raise ValueError("Symlink in generated outputs: " + name)
                    result.append(name)
    return sorted(set(result))


def save_cache(source_hash: str, root: Path = ROOT) -> None:
    validate_legacy(root)
    names = output_paths(root)
    entries = {}
    total = 0
    for name in names:
        b = (root / name).read_bytes()
        if len(b) > MAX_FILE:
            raise ValueError("Generated file too large: " + name)
        total += len(b)
        if total > MAX_TOTAL:
            raise ValueError("Generated snapshot exceeds maximum uncompressed size")
        entries[name] = {"sha256": digest(b), "size": len(b)}
    required = {f"assets/data/editorial_{lang}.json" for lang in LANGS}
    required |= {"assets/data/official_core.json", "assets/data/occurrences_2026.json"}
    if not required <= set(entries):
        raise ValueError("Missing snapshot baseline outputs")
    manifest = {"schemaVersion": 1, "version": VERSION, "sourceFingerprint": source_hash,
                "files": entries, "verifiedLegacyCount": 947, "publicationAuthorized": False}
    dest = root / "build/fasttrack4_legacy947.tar.gz"
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_suffix(".tmp")
    with tarfile.open(tmp, "w:gz") as archive:
        raw = (json.dumps(manifest, sort_keys=True, separators=(",", ":")) + "\n").encode()
        info = tarfile.TarInfo("fasttrack4_manifest.json")
        info.size = len(raw)
        archive.addfile(info, io.BytesIO(raw))
        for name in names:
            raw = (root / name).read_bytes()
            info = tarfile.TarInfo(name)
            info.size = len(raw)
            archive.addfile(info, io.BytesIO(raw))
    tmp.replace(dest)
    print("FASTTRACK4_CACHE_CREATED", json.dumps(
        {"files": len(entries), "bytes": total, "fingerprint": source_hash}))


def restore_cache(source_hash: str, root: Path = ROOT) -> bool:
    archive_path = root / "build/fasttrack4_legacy947.tar.gz"
    if not archive_path.is_file():
        return False
    try:
        # Validate all archived bytes BEFORE writing any target file.
        with tarfile.open(archive_path, "r:gz") as archive:
            members = archive.getmembers()
            if not members or members[0].name != "fasttrack4_manifest.json":
                raise ValueError("Missing cache manifest")
            if any(not m.isfile() or m.size > MAX_FILE for m in members):
                raise ValueError("Non-file or oversized tar member")
            manifest = json.load(archive.extractfile(members[0]))
            if (manifest.get("schemaVersion") != 1 or manifest.get("version") != VERSION
                    or manifest.get("sourceFingerprint") != source_hash
                    or manifest.get("verifiedLegacyCount") != 947
                    or manifest.get("publicationAuthorized") is not False):
                raise ValueError("Cache manifest/provenance mismatch")
            entries = manifest.get("files", {})
            seen = set()
            payload = {}
            size = 0
            for member in members[1:]:
                name = member.name
                if not is_output(name) or name in seen or name not in entries:
                    raise ValueError("Unapproved or duplicate cached member: " + name)
                seen.add(name)
                size += member.size
                if size > MAX_TOTAL:
                    raise ValueError("Cache exceeds uncompressed limit")
                raw = archive.extractfile(member).read()
                if (len(raw) != entries[name]["size"]
                        or digest(raw) != entries[name]["sha256"]):
                    raise ValueError("Cached bytes failed SHA256: " + name)
                payload[name] = raw
            if seen != set(entries):
                raise ValueError("Incomplete cached file list")
            if not {f"assets/data/editorial_{lang}.json" for lang in LANGS} <= seen:
                raise ValueError("Missing six locales")
            if not {"assets/data/official_core.json", "assets/data/occurrences_2026.json"} <= seen:
                raise ValueError("Missing canonical files")
        for name, raw in payload.items():
            dest = root / name
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(raw)
        validate_legacy(root)
    except (OSError, EOFError, KeyError, TypeError, json.JSONDecodeError,
            ValueError, tarfile.TarError) as exc:
        # Fail safely, NEVER trust a partial or corrupt cache. Legacy will rerun.
        print("FASTTRACK4_CACHE_INVALID", str(exc), file=sys.stderr)
        return False
    print("FASTTRACK4_CACHE_HIT", len(payload), "files verified", source_hash)
    return True


def file_hashes(root: Path) -> dict[str, str]:
    paths = []
    for prefix in COMPARED_PREFIX:
        path = root / prefix
        if path.exists():
            paths.extend(p for p in path.rglob("*") if p.is_file())
    return {p.relative_to(root).as_posix(): digest(p.read_bytes()) for p in sorted(paths)}


def run_incremental() -> None:
    fingerprint = input_fingerprint(phase="legacy")
    full_fingerprint = input_fingerprint(phase="full")
    before, after = scripts()
    if any(Path(p).name in before for p in LEGACY_STAGE_ONLY_EXCLUSIONS):
        raise ValueError("Previously additive-only data now referenced by the legacy build stage")
    hit = restore_cache(fingerprint)
    if not hit:
        print("FASTTRACK4_CACHE_MISS: rebuilding checked legacy baseline", flush=True)
        run_stage(before, "legacy_build")
        save_cache(fingerprint)
    run_stage(after, "admitted_delta")
    core = json.loads((ROOT / "assets/data/official_core.json").read_text(encoding="utf-8"))
    # Stay aligned to the current main/source admission contract, fail closed on drift.
    if len(core["records"]) != 1005:
        raise ValueError("Unexpected final runtime count; update admission boundary deliberately")
    hashes = file_hashes(ROOT)
    report = {"schemaVersion": 1, "mode": "FASTTRACK4_INCREMENTAL_PILOT",
              "sourceFingerprint": full_fingerprint, "legacyFingerprint": fingerprint,
              "legacyCacheHit": hit,
              "finalCanonicalRecords": 1005, "artifactSha256": hashes,
              "fullRebuildEquivalent": False, "runtimePublished": False,
              "externalSourceVerified": False, "certified": False}
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps(report, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    print("FASTTRACK4_INCREMENTAL_RESULT", json.dumps(
        {"cacheHit": hit, "artifacts": len(hashes), "canonicalRecords": 1005}))


def full_compare() -> None:
    if not REPORT.is_file():
        raise ValueError("Incremental result missing")
    report = json.loads(REPORT.read_text(encoding="utf-8"))
    current = file_hashes(ROOT)
    if current != report["artifactSha256"]:
        raise ValueError("Incremental artifacts mutated after collection")
    # Independent clean source checkout: no derived assets or stale build state.
    with tempfile.TemporaryDirectory(prefix="fasttrack4_full_") as folder:
        fresh = Path(folder) / "checkout"
        subprocess.run(["git", "worktree", "add", "--detach", str(fresh), "HEAD"],
                       cwd=ROOT, check=True, stdout=subprocess.DEVNULL)
        try:
            log_path = ROOT / "build/fasttrack4_full_comparison.log"
            with log_path.open("wb") as stream:
                result = subprocess.run(["bash", "tool/fasttrack3_build_all.sh"],
                                        cwd=fresh, stdout=stream, stderr=subprocess.STDOUT,
                                        check=False)
            if result.returncode:
                raise ValueError("Full comparison script failed (last output): " +
                                 log_path.read_text(encoding="utf-8", errors="replace")[-1400:])
            fresh_hashes = file_hashes(fresh)
        finally:
            subprocess.run(["git", "worktree", "remove", "--force", str(fresh)],
                           cwd=ROOT, check=True, stdout=subprocess.DEVNULL)
    if current != fresh_hashes:
        diff = sorted(set(current) ^ set(fresh_hashes) |
                      {k for k in current.keys() & fresh_hashes.keys()
                       if current[k] != fresh_hashes[k]})
        raise ValueError("Full/incremental artifact mismatch: " + ", ".join(diff[:12]))
    report["fullRebuildEquivalent"] = True
    REPORT.write_text(json.dumps(report, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    print("FASTTRACK4_BYTE_EQUIVALENCE_PASS", len(current), "generated artifacts")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", required=True, choices=["fingerprint", "run", "full-compare"])
    parser.add_argument("--github-output", action="store_true")
    args = parser.parse_args()
    if args.mode == "fingerprint":
        fp = input_fingerprint(phase="legacy")
        full = input_fingerprint(phase="full")
        print("FASTTRACK4_LEGACY_FINGERPRINT", fp)
        print("FASTTRACK4_FULL_SOURCE_FINGERPRINT", full)
        if args.github_output and os.environ.get("GITHUB_OUTPUT"):
            with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as o:
                o.write("fingerprint=" + fp + "\n")
                o.write("fullFingerprint=" + full + "\n")
    elif args.mode == "run":
        run_incremental()
    else:
        full_compare()


if __name__ == "__main__":
    main()
