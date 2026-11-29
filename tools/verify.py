#!/usr/bin/env python3
"""Verify the published archive against its manifest.

Checks
------
* every blob in ``sources/original-dat/`` is recorded in
  ``catalog/source-integrity.json`` and still hashes to the recorded value;
* every catalogued artifact exists at its published path and matches
  ``sha256_published``;
* every media and external file matches its manifest hash;
* no source, artifact or document still contains a redacted credential literal;
* the commit contains no unpublished file under ``recovered/`` (other than the
  generated READMEs) and counts line up with the manifest.

Run from the repository root: ``python tools/verify.py``. Exits non-zero on any
mismatch, so it can gate CI.
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCES = ROOT / "sources" / "original-dat"
MANIFEST = ROOT / "manifest" / "artifacts.json"
INTEGRITY = ROOT / "catalog" / "source-integrity.json"

failures: list[str] = []
checks = 0


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def check(condition: bool, message: str) -> None:
    global checks
    checks += 1
    if not condition:
        failures.append(message)


def main() -> int:
    if not MANIFEST.exists():
        print("error: manifest/artifacts.json missing; run tools/build.py first", file=sys.stderr)
        return 1

    manifest = json.loads(MANIFEST.read_text())
    integrity = json.loads(INTEGRITY.read_text())
    recorded = integrity["files"]

    # 1. sources
    on_disk = {p.name for p in SOURCES.glob("*.dat")}
    check(len(on_disk) == 81, f"expected 81 source blobs, found {len(on_disk)}")
    check(set(recorded) == on_disk,
          f"source/integrity mismatch: only-integrity={sorted(set(recorded) - on_disk)} "
          f"only-disk={sorted(on_disk - set(recorded))}")
    for name, entry in recorded.items():
        path = SOURCES / name
        if not path.exists():
            continue
        data = path.read_bytes()
        check(sha256(data) == entry["sha256_on_disk"], f"source drift: {name}")
        check(len(data) == entry.get("bytes_on_disk", entry["bytes"]),
              f"source size drift: {name}")

    # 2. artifacts
    for art in manifest["artifacts"]:
        path = ROOT / art["published_path"]
        check(path.exists(), f"missing artifact: {art['published_path']}")
        if path.exists():
            data = path.read_bytes()
            check(sha256(data) == art["sha256_published"], f"artifact drift: {art['published_path']}")
            check(len(data) == art["bytes"], f"artifact size drift: {art['published_path']}")

    # 3. media and externals
    for media in manifest["media"]:
        path = ROOT / media["published_path"]
        check(path.exists(), f"missing media: {media['published_path']}")
        if path.exists():
            check(sha256(path.read_bytes()) == media["sha256_on_disk"], f"media drift: {media['published_path']}")
    for ext in manifest["external"]:
        path = ROOT / ext["path"]
        check(path.exists(), f"missing external: {ext['path']}")
        if path.exists():
            check(sha256(path.read_bytes()) == ext["sha256"], f"external drift: {ext['path']}")

    # 4. no redacted literal survives anywhere published
    literals = [r["find"].strip('"').encode() for r in integrity.get("rules", [])]
    scan_roots = [SOURCES, ROOT / "recovered", ROOT / "external", ROOT / "docs"]
    for root in scan_roots:
        for path in root.rglob("*"):
            if not path.is_file() or path.suffix == ".png":
                continue
            data = path.read_bytes()
            for literal in literals:
                check(literal not in data, f"credential literal {literal!r} still present in {path.relative_to(ROOT)}")

    # 5. published coverage
    published = {str(p.relative_to(ROOT)) for p in (ROOT / "recovered").rglob("*")
                 if p.is_file() and p.name != "README.md"}
    listed = {a["published_path"] for a in manifest["artifacts"]}
    check(published == listed,
          f"unlisted published files: {sorted(published - listed)}; "
          f"listed but absent: {sorted(listed - published)}")

    counts = manifest["counts"]
    check(counts["dat_files"] == 81, "manifest dat_files != 81")
    check(counts["text_artifacts"] == len(manifest["artifacts"]), "artifact count mismatch")
    check(counts["media_files"] == len(manifest["media"]), "media count mismatch")
    check(sum(counts[k] for k in ("images", "audio", "documents")) == counts["media_files"],
          "media bucket counts do not add up")
    check(len(manifest["duplicates"]) == 5, "expected 5 duplicate groups")
    dupes_total = sum(len(d["aliases"]) for d in manifest["duplicates"])
    check(counts["dat_files"] - counts["unique_payloads"] == dupes_total,
          "duplicate groups do not explain the 81 -> 76 reduction")

    # 6. docs
    for doc in ("README.md", "INDEX.md", "docs/method.md", "docs/provenance.md",
                "docs/findings.md", "docs/recoverable-fragments.md"):
        check((ROOT / doc).exists(), f"missing document: {doc}")

    if failures:
        print(f"FAIL — {len(failures)} of {checks} checks failed:")
        for failure in failures:
            print(f"  - {failure}")
        return 1

    print(f"OK — {checks} checks passed")
    print(f"  sources        : {len(on_disk)} blobs, {counts['unique_payloads']} unique payloads")
    print(f"  artifacts      : {counts['text_artifacts']} published, {sum(1 for a in manifest['artifacts'] if a['redacted'])} redacted")
    print(f"  media          : {counts['media_files']} files "
          f"({counts['images']} images, {counts['audio']} audio, {counts['documents']} documents)")
    print(f"  externals      : {counts['external_files']}")
    print(f"  duplicate sets : {counts['duplicate_groups']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
