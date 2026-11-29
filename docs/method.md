# Method

How 81 extension-less `.dat` blobs became a browsable archive, and the checks that keep it
honest.

## 1. Intake

The Google Drive folder [`unknown`](https://drive.google.com/drive/folders/1j9AzwTdIaZm1z2ngNVuLrEN3WxO2JDAa)
held 81 `.dat` files plus an `INDEX.md`, a `recoverable-fragments/` note and an
`external-google-drive/` set. Every blob was copied into `sources/original-dat/` under its
original name, and its SHA-256 was recorded in `catalog/source-integrity.json` **before** any
processing. That file is the chain-of-custody anchor: if a byte anywhere in the repository
changes, verification fails.

## 2. Classification by content, not by extension

`.dat` says nothing, so each blob is judged by its bytes:

| Order | Test | Outcome |
|---|---|---|
| 1 | PNG signature `\x89PNG\r\n\x1a\n` | image → `media/images/<stem>.png` |
| 2 | PDF signature `%PDF` | document → `media/documents/<stem>.pdf` |
| 3 | `ID3` or MPEG frame sync (`\xff\xfb`, `\xff\xf3`, `\xff\xf2`) | audio → `media/audio/<stem>.mp3` |
| 4 | Strict UTF-8 decode succeeds and the text is not control-character soup | text artifact |
| 5 | JSON probe on the decoded text | format hint (`json`), never treated as chat data |

Result: **32 text artifacts, 46 images, 2 audio files, 1 PDF** — 81 in total.

## 3. The conversation test

The prospect of hidden ChatGPT transcripts was tested explicitly for every blob, and the result
is negative in all 81 cases:

- no `mapping`, `current_node`, `conversation_id`, `author.role` or `message` tree keys;
- no `USER:` / `ASSISTANT:` / `Human:` / `AI:` role headers;
- no top-level JSON array of conversations (the only JSON files are `package.json` and
  `tsconfig.json`);
- the largest text artifact is a Python-like CSV of pasted requests, with no assistant turns.

Therefore no `refined_chat.txt` can be produced: there is no turn data to render. Producing one
would mean fabricating a conversation, which is worse than admitting the gap. The one place the
user's own wording survives — pasted prompts and a terminal session — is published verbatim in
[docs/recoverable-fragments.md](recoverable-fragments.md).

## 4. Language detection and naming

Text was labelled by structure: Arduino/ESP32 includes (`Arduino.h`, `ESP8266WiFi.h`,
`driver/adc.h`), React/TSX (`import React`, JSX tags, `interface … Props`), plain TypeScript
(`export interface`, type annotations), JavaScript (`import { motion } from "framer-motion"`),
CSS (`@import "tailwindcss"`, rule blocks), HTML (`<!doctype html>`), JSON, CSV, terminal logs
(`C:\WINDOWS\system32>` prompts).

Each artifact is then published under a **name that describes it**, with the extension its
content implies:

| Original blob | Published as | Why |
|---|---|---|
| `file_0000000073fc7208acb16b174761c059.dat` | `web-app/src/App.tsx` | imports the components present in the same upload |
| `file_0000000024b47208a6ee14f9719edeb5.dat` | `web-app/src/components/PPGAnalysisCanvas.tsx` | declares `PPGAnalysisCanvasProps` |
| `file_000000001f8472078b8fb8c0424fb462.dat` | `firmware/esp32-c3-platformio-main.cpp` | begins with a `[env:…]` PlatformIO section |
| `file_000000008e1482118d3f7bbe0b28e9a4.dat` | `notes/kicad-10-shortcuts-reference.txt` | header line `KICAD 10.0.4 - SHORTCUTS…` |

Names are reconstructed, not recovered: the original upload carried no filenames. The mapping
lives in `catalog/projects.json` and is asserted by the verifier (every `recovered/` file must be
listed in the manifest, and every text blob must be mapped or be a byte-identical alias).

## 5. Duplicates

Five byte-identical pairs mean 81 names hold 76 unique payloads. One copy is published, both
names are kept in `manifest/duplicates.json`, and `INDEX.md` lists each pair. The verifier
checks that `81 − 76 = 5` still holds.

## 6. Redaction

Three ESP8266 sketches hard-coded a WiFi SSID and password:

```
const char* ssid     = "<redacted>";
const char* password = "<redacted>";
```

Publishing them would leak a credential that is presumably still in use, so the literals are
replaced with `YOUR_WIFI_SSID` / `YOUR_WIFI_PASSWORD` in **both** `sources/` and `recovered/`.
Each affected file carries `redacted: true`, its pre-redaction hash is preserved in
`catalog/source-integrity.json`, and the verifier fails if the original literals reappear
anywhere in the repository. The fourth sketch already shipped with placeholder credentials.

## 7. Regeneration

`tools/build.py` is deterministic and dependency-free:

```bash
python tools/build.py     # sources/ + catalog/ → recovered/, media/, manifest/, INDEX.md
python tools/verify.py    # re-hash everything; non-zero exit on drift
```

Rebuilding twice in a row produces an identical tree (only the `generated` timestamp in
`manifest/artifacts.json` changes). `tools/verify.py` recomputes every published hash, checks
source coverage, enforces the duplicate arithmetic, confirms media buckets add up, ensures no
unlisted file sneaks into `recovered/`, and scans for surviving credential literals.

## Known limits

- **No original filenames or dates.** The upload carried neither; ordering inside the ESP8266
  family is expressed by feature names (`-full-ajax-chart`, `-chart`, `-basic`, `-template`),
  not chronology.
- **The web app is a reconstruction.** Snippets were pasted one file at a time; the tree mirrors
  the imports they reference. It was never installed or built.
- **Media is preserved, not described.** 46 images are mostly narrow UI/terminal screenshot
  fragments; they are hashed and dated by nothing but their content.
- **Two Arduino sketches and the circuit diagram came from Drive, not the `.dat` upload.** They
  are marked as externals with their Drive file IDs.
