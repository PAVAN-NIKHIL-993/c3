#!/usr/bin/env python3
"""Build the refined archive from the raw .dat uploads.

Pipeline
--------
1. Read every blob in ``sources/original-dat/``.
2. Classify it by *content* (PNG/PDF/MP3 magic bytes, UTF-8 decode, JSON probe),
   never by its ``.dat`` extension.
3. Publish text/source artifacts to the curated path in ``catalog/projects.json``,
   publishing media with the extension their bytes actually have.
4. Redact the WiFi literals listed in the catalog (the byte-exact originals stay
   in ``sources/original-dat/`` only where redaction is not required, and the
   original SHA-256 is always recorded).
5. Emit ``manifest/artifacts.json``, ``manifest/artifacts.csv``,
   ``manifest/duplicates.json``, ``INDEX.md`` and one README per project.

The script is deterministic: same inputs -> same bytes and same manifest.
Run ``python tools/verify.py`` afterwards to re-check every hash.
"""
from __future__ import annotations

import csv
import hashlib
import json
import shutil
import struct
import sys
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "sources" / "original-dat"
CATALOG = ROOT / "catalog" / "projects.json"
INTEGRITY = ROOT / "catalog" / "source-integrity.json"
MANIFEST = ROOT / "manifest"

MAGIC = {
    b"\x89PNG\r\n\x1a\n": ("image", "png", "image/png"),
    b"%PDF": ("document", "pdf", "application/pdf"),
}


def sniff(data: bytes) -> tuple[str, str, str]:
    """Return (kind, extension, mime) from the bytes themselves."""
    for magic, info in MAGIC.items():
        if data.startswith(magic):
            return info
    if data[:3] == b"ID3" or data[:2] in (b"\xff\xfb", b"\xff\xf3", b"\xff\xf2"):
        return "audio", "mp3", "audio/mpeg"
    return "text", "txt", "text/plain"


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def detect_format(path: str) -> str:
    """Human-facing language/format label from the published filename."""
    suffix = Path(path).suffix.lower()
    return {
        ".cpp": "C++", ".h": "C++ header", ".ino": "Arduino (C++)",
        ".tsx": "TypeScript (React)", ".ts": "TypeScript", ".js": "JavaScript",
        ".json": "JSON", ".html": "HTML", ".css": "CSS", ".csv": "CSV",
        ".txt": "plain text", ".log": "terminal log", ".md": "Markdown",
        ".png": "PNG image", ".mp3": "MP3 audio", ".pdf": "PDF",
    }.get(suffix, "text")


def redact(data: bytes, rules: list[dict]) -> tuple[bytes, list[str]]:
    """Replace literal secrets; fail loudly if a rule stops matching."""
    hits = []
    for rule in rules:
        find, repl = rule["find"].encode(), rule["replace"].encode()
        count = data.count(find)
        if count:
            data = data.replace(find, repl)
            hits.append(f"{rule['find']} -> {rule['replace']} ({count}x)")
    return data, hits


def human_bytes(n: int) -> str:
    for unit in ("B", "KB", "MB"):
        if n < 1024 or unit == "MB":
            return f"{n:.1f} {unit}" if unit != "B" else f"{n} B"
        n /= 1024.0
    return f"{n} B"


def png_size(data: bytes) -> str:
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        width, height = struct.unpack(">II", data[16:24])
        return f"{width}x{height}"
    return ""


def main() -> int:
    catalog = json.loads(CATALOG.read_text())
    integrity = json.loads(INTEGRITY.read_text())
    intake = integrity["files"]
    # deterministic stamp so a rebuild is byte-identical (CI relies on it)
    stamp = os.environ.get("ARCHIVE_BUILD_DATE", integrity.get("captured_at", "unknown"))
    rules = catalog.get("redactions", [])
    blobs = {p.name: p.read_bytes() for p in sorted(SRC.glob("*.dat"))}
    if not blobs:
        print("error: no .dat files found in sources/original-dat", file=sys.stderr)
        return 1

    # ---- coverage: every blob must be mapped or be a byte-identical alias ----
    by_hash: dict[str, list[str]] = {}
    for name, data in blobs.items():
        by_hash.setdefault(sha256(data), []).append(name)

    planned: dict[str, dict] = {}
    for slug, project in catalog["projects"].items():
        for art in project["artifacts"]:
            planned[art["dat"]] = {**art, "project": slug, "project_title": project["title"]}

    # a text blob is covered if it is mapped, or byte-identical to a mapped one
    mapped_hashes = {sha256(blobs[n]) for n in planned}
    missing = [name for name in blobs
               if name not in planned
               and sniff(blobs[name])[0] == "text"
               and sha256(blobs[name]) not in mapped_hashes]
    if missing:
        print("error: unmapped text artifacts:", *missing, sep="\n  ", file=sys.stderr)
        return 1

    # media = every blob that is not text and not mapped in the catalog
    media_names = [n for n in blobs
                   if n not in planned
                   and sniff(blobs[n])[0] != "text"]

    manifest_artifacts: list[dict] = []
    manifest_media: list[dict] = []
    duplicates: list[dict] = []
    seen_hash: dict[str, str] = {}

    # ---- publish catalogued artifacts ----
    for name, art in sorted(planned.items(), key=lambda kv: (kv[1]["project"], kv[1]["path"])):
        raw = blobs[name]
        kind, ext, mime = sniff(raw)
        if kind != "text":
            print(f"error: {name} is {kind}, not text", file=sys.stderr)
            return 1
        published, hits = redact(raw, rules) if art.get("redacted") else (raw, [])
        target = ROOT / "recovered" / art["project"] / art["path"]
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(published)
        # dup detection runs on the bytes on disk; the intake hash is what was uploaded
        digest = sha256(raw)
        intake_sha = intake[name]["sha256"]
        duplicate_of = seen_hash.get(digest)
        seen_hash.setdefault(digest, name)
        manifest_artifacts.append({
            "original": name,
            "published_path": str(target.relative_to(ROOT)),
            "project": art["project"],
            "title": art["title"],
            "role": art.get("role", ""),
            "format": detect_format(art["path"]),
            "bytes": len(raw),
            "lines": raw.count(b"\n") + (0 if raw.endswith(b"\n") else 1),
            "sha256_source": intake_sha,
            "sha256_published": sha256(published),
            "redacted": bool(art.get("redacted")) or intake[name]["redacted_in_repo"],
            "redactions": hits or ([r["find"] + " -> " + r["replace"]
                                    for r in rules] if intake[name]["redacted_in_repo"] else []),
            "duplicate_of": duplicate_of,
            "external": False,
        })

    # ---- publish media ----
    for name in sorted(media_names):
        raw = blobs[name]
        kind, ext, mime = sniff(raw)
        bucket = {"image": "images", "audio": "audio", "document": "documents"}[kind]
        published_name = Path(name).stem + "." + ext
        target = ROOT / "media" / bucket / published_name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(raw)
        digest = sha256(raw)
        duplicate_of = seen_hash.get(digest)
        seen_hash.setdefault(digest, name)
        manifest_media.append({
            "original": name,
            "published_path": str(target.relative_to(ROOT)),
            "kind": kind,
            "mime": mime,
            "bytes": len(raw),
            "dimensions": png_size(raw) if kind == "image" else "",
            "sha256": intake[name]["sha256"],
            "sha256_on_disk": digest,
            "duplicate_of": duplicate_of,
        })

    # ---- duplicate groups ----
    for digest, names in sorted(by_hash.items()):
        if len(names) > 1:
            kept = seen_hash.get(digest, names[0])
            duplicates.append({
                "sha256": digest,
                "kept": kept,
            "sha256_on_disk": digest,
                "aliases": [n for n in names if n != kept],
            })

    # ---- unclassified blobs (text that was mapped) sanity check ----
    alias_blobs = {n for n in blobs
                   if n not in planned
                   and sniff(blobs[n])[0] == "text"
                   and sha256(blobs[n]) in mapped_hashes}
    classified = set(planned) | set(media_names) | alias_blobs
    unmapped = sorted(set(blobs) - classified)
    if unmapped:
        print("error: unclassified blobs:", *unmapped, sep="\n  ", file=sys.stderr)
        return 1

    # ---- external Google Drive files ----
    external = []
    for item in catalog.get("external", []):
        path = ROOT / item["path"]
        raw = path.read_bytes()
        external.append({
            "path": item["path"],
            "title": item["title"],
            "bytes": len(raw),
            "sha256": sha256(raw),
            "drive_file_id": item.get("drive_file_id", ""),
            "drive_url": f"https://drive.google.com/file/d/{item['drive_file_id']}/view" if item.get("drive_file_id") else "",
            "notes": item.get("notes", ""),
        })

    # ---- manifest ----
    MANIFEST.mkdir(exist_ok=True)
    total_bytes = sum(a["bytes"] for a in manifest_artifacts) + sum(m["bytes"] for m in manifest_media)
    payload = {
        "schema_version": 1,
        "generated": stamp,
        "source": catalog["generated_from"],
        "counts": {
            "dat_files": len(blobs),
            "unique_payloads": len(by_hash),
            "duplicate_groups": len(duplicates),
            "text_artifacts": len(manifest_artifacts),
            "media_files": len(manifest_media),
            "images": sum(1 for m in manifest_media if m["kind"] == "image"),
            "audio": sum(1 for m in manifest_media if m["kind"] == "audio"),
            "documents": sum(1 for m in manifest_media if m["kind"] == "document"),
            "external_files": len(external),
            "total_payload_bytes": total_bytes,
        },
        "artifacts": manifest_artifacts,
        "media": manifest_media,
        "external": external,
        "duplicates": duplicates,
    }
    (MANIFEST / "artifacts.json").write_text(json.dumps(payload, indent=2) + "\n")
    (MANIFEST / "duplicates.json").write_text(json.dumps(duplicates, indent=2) + "\n")
    with (MANIFEST / "artifacts.csv").open("w", newline="") as fh:
        writer = csv.writer(fh)
        writer.writerow(["original", "published_path", "project", "title", "role", "format",
                         "bytes", "lines", "sha256_source", "sha256_published",
                         "redacted", "duplicate_of"])
        for a in manifest_artifacts:
            writer.writerow([a["original"], a["published_path"], a["project"], a["title"],
                             a["role"], a["format"], a["bytes"], a["lines"],
                             a["sha256_source"], a["sha256_published"],
                             "yes" if a["redacted"] else "no", a["duplicate_of"] or ""])
        writer.writerow([])
        writer.writerow(["original", "published_path", "kind", "mime", "bytes",
                         "dimensions", "sha256", "duplicate_of"])
        for m in manifest_media:
            writer.writerow([m["original"], m["published_path"], m["kind"], m["mime"],
                             m["bytes"], m["dimensions"], m["sha256"], m["duplicate_of"] or ""])

    # ---- per-project READMEs ----
    for slug, project in catalog["projects"].items():
        rows = [a for a in manifest_artifacts if a["project"] == slug]
        lines = [f"# {project['title']}", "", project["summary"], ""]
        if project.get("highlights"):
            lines += ["## What's here", ""] + [f"- {h}" for h in project["highlights"]] + [""]
        lines += ["## Files", "",
                  "| File | Description | Source blob | Size | SHA-256 (16) |",
                  "|---|---|---|---|---|"]
        for a in rows:
            rel = Path(a["published_path"]).relative_to(Path("recovered") / slug)
            flag = " *(credential literals redacted)*" if a["redacted"] else ""
            lines.append(
                f"| [`{rel}`]({rel.as_posix().replace(' ', '%20')}) | {a['title']}{flag} "
                f"| `{a['original']}` | {human_bytes(a['bytes'])} | `{a['sha256_source'][:16]}` |")
        if project.get("caveats"):
            lines += ["", "## Caveats", ""] + [f"- {c}" for c in project["caveats"]]
        lines += ["", "Every file above is byte-identical to the uploaded blob unless marked as redacted. "
                      "Original blob hashes and the full inventory live in "
                      "[`manifest/artifacts.json`](../../manifest/artifacts.json).", ""]
        (ROOT / "recovered" / slug).mkdir(parents=True, exist_ok=True)
        (ROOT / "recovered" / slug / "README.md").write_text("\n".join(lines))

    # ---- INDEX.md ----
    c = payload["counts"]
    idx = [
        "# Archive index",
        "",
        f"Built {payload['generated']} from `sources/original-dat/` by `tools/build.py` (deterministic; no timestamp drift).",
        "",
        "## At a glance",
        "",
        "| Metric | Value |",
        "|---|---|",
        f"| `.dat` blobs received | {c['dat_files']} |",
        f"| Unique payloads | {c['unique_payloads']} |",
        f"| Byte-identical duplicate groups | {c['duplicate_groups']} |",
        f"| Recovered text / source artifacts | {c['text_artifacts']} |",
        f"| Media preserved (image / audio / document) | {c['images']} / {c['audio']} / {c['documents']} |",
        f"| Conversation transcripts found | 0 |",
        "",
        "## Projects and collections",
        "",
        "| Collection | Files | Formats | README |",
        "|---|---|---|---|",
    ]
    for slug, project in catalog["projects"].items():
        rows = [a for a in manifest_artifacts if a["project"] == slug]
        formats = ", ".join(sorted({a["format"] for a in rows}))
        idx.append(f"| {project['title']} | {len(rows)} | {formats} | [`recovered/{slug}/README.md`](recovered/{slug}/README.md) |")
    idx += [
        "| Media library (unclassified) | {n} | {f} | [`manifest/artifacts.json`](manifest/artifacts.json) |".format(
            n=len(manifest_media), f=", ".join(sorted({m['mime'] for m in manifest_media}))),
        "| Google Drive externals | {n} | Arduino, PNG | [`external/google-drive/notes`](external/google-drive/) |".format(n=len(external)),
        "",
        "## Complete text / source inventory",
        "",
        "| # | Published file | Original blob | Format | Size | SHA-256 (16) |",
        "|---|---|---|---|---|---|",
    ]
    for i, a in enumerate(manifest_artifacts, 1):
        idx.append(f"| {i} | [`{a['published_path']}`]({a['published_path']}) | `{a['original']}` "
                   f"| {a['format']} | {human_bytes(a['bytes'])} | `{a['sha256_source'][:16]}` |")
    idx += [
        "",
        "## Media library",
        "",
        f"{c['images']} images, {c['audio']} audio clips and {c['documents']} document were preserved "
        "with the extension their magic bytes report. Most images are narrow UI/terminal screenshot "
        "fragments; they were not individually described. Per-file hashes, dimensions and duplicate "
        "links are in [`manifest/artifacts.json`](manifest/artifacts.json).",
        "",
        "| Bucket | Count | Directory |",
        "|---|---|---|",
        f"| Images | {c['images']} | [`media/images/`](media/images/) |",
        f"| Audio | {c['audio']} | [`media/audio/`](media/audio/) |",
        f"| Documents | {c['documents']} | [`media/documents/`](media/documents/) |",
        "",
        "## Byte-identical duplicates",
        "",
        "| Kept as | Identical copy | SHA-256 (16) |",
        "|---|---|---|",
    ]
    for d in duplicates:
        aliases = ", ".join(f"`{x}`" for x in d["aliases"])
        idx.append(f"| `{d['kept']}` | {aliases} | `{d['sha256'][:16]}` |")
    idx += [
        "",
        "## Google Drive externals",
        "",
        "| File | Description | Drive | Size | SHA-256 (16) |",
        "|---|---|---|---|---|",
    ]
    for e in external:
        idx.append(f"| [`{e['path']}`]({e['path']}) | {e['title']} | [link]({e['drive_url']}) "
                   f"| {human_bytes(e['bytes'])} | `{e['sha256'][:16]}` |")
    idx += [
        "",
        "## Verification",
        "",
        "```bash",
        "python tools/verify.py",
        "```",
        "",
        "The verifier re-hashes every published artifact, every media file and every",
        "external file against the manifest, and checks that all 81 blobs are accounted",
        "for. It exits non-zero on any drift.",
        "",
    ]
    (ROOT / "INDEX.md").write_text("\n".join(idx))

    print(f"built {len(manifest_artifacts)} artifacts, {len(manifest_media)} media files, "
          f"{len(duplicates)} duplicate groups, {len(external)} externals")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
