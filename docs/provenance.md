# Provenance and chain of custody

## Where the files came from

| Item | Value |
|---|---|
| Source folder | Google Drive → `unknown` |
| Folder ID | `1j9AzwTdIaZm1z2ngNVuLrEN3WxO2JDAa` |
| Folder URL | <https://drive.google.com/drive/folders/1j9AzwTdIaZm1z2ngNVuLrEN3WxO2JDAa> |
| Contents at intake | 81 `.dat` blobs, an `INDEX.md`, a `recoverable-fragments/` note, an `external-google-drive/` set |
| Folder modified | 2026-11-29 (Drive metadata) |
| Intake record | `catalog/source-integrity.json` (81 SHA-256 digests) |

The folder is a copy of the archive produced during earlier recovery work. Before rebuilding it
here, the local copies were reconciled against the Drive listing: all 49 binary blobs matched by
name and size, and sampled decoded text files matched the Drive copies byte for byte. The
published archive is therefore the same material, reorganised and re-verified.

## What is in `sources/`

`sources/original-dat/` holds all 81 blobs under their original `.dat` names.

- 78 files are byte-exact copies of the upload.
- 3 files (the ESP8266 sketches with hard-coded WiFi credentials) have those two literals
  replaced. Their pre-redaction SHA-256 is recorded in `catalog/source-integrity.json` under
  `sha256`, the repository copy's hash under `sha256_on_disk`, and the difference is flagged with
  `redacted_in_repo: true`.

Nothing else was modified, re-encoded, re-compressed or reformatted.

## Externals (Google Drive, not part of the `.dat` upload)

| File | Drive file ID | Drive link |
|---|---|---|
| `esp32_interface_df_player_mini.ino` | `1ZXEKZxr_Bsj_oyYje0L3kEbPdDfoFYuo` | <https://drive.google.com/file/d/1ZXEKZxr_Bsj_oyYje0L3kEbPdDfoFYuo/view> |
| `Df_Player_mini_Arduino.ino` | `1i0mtgmK175qKYOJAn_yGkb6cOTYsUKD2` | <https://drive.google.com/file/d/1i0mtgmK175qKYOJAn_yGkb6cOTYsUKD2/view> |
| `Circuit Diagram.png` | `1Cxml0qjzqg1sLnZ5xxEIVrG8jcwTzJJN` | <https://drive.google.com/file/d/1Cxml0qjzqg1sLnZ5xxEIVrG8jcwTzJJN/view> |

Their original provenance notes are kept in `external/google-drive/notes/`.

## Integrity model

| Layer | Artifact | Guarantee |
|---|---|---|
| Intake | `catalog/source-integrity.json` | SHA-256 of every file as received, before processing |
| Mapping | `catalog/projects.json` | curated blob → project → published path, with redaction flags |
| Build | `tools/build.py` | deterministic regeneration of `recovered/`, `media/`, `manifest/`, `INDEX.md` |
| Publish | `manifest/artifacts.json` / `.csv` | per-file size, line count, intake hash, published hash |
| Audit | `tools/verify.py` + CI | re-hashes everything, checks coverage, duplicate arithmetic and redaction |

`tools/verify.py` performs more than 400 assertions and exits non-zero on any mismatch, so a
silently edited artifact, a stray file, or a resurrected credential breaks the build.

## Timestamps

The blobs carried no creation or modification times, and Google Drive reports only when the
folder copy was made. No dates are claimed for the underlying work; the only dated anchors are:

- the folder's own modification time (2026-11-29, Drive metadata);
- the Build manifest's `generated` field (set when `tools/build.py` last ran).

## Reproducing a clean copy

```bash
git clone https://github.com/PAVAN-NIKHIL-993/c3.git
cd c3
python tools/verify.py          # confirm the published tree against the manifest
rm -rf recovered media manifest INDEX.md
python tools/build.py           # regenerate from sources/ and catalog/
git diff --stat                 # expect no changes
```
