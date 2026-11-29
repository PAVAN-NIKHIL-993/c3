# Refined `.dat` archive — recovered from Google Drive

**81 opaque `.dat` files → classified, decoded, deduplicated, documented, and verified.**

The originals were sitting in a Google Drive folder called `unknown`: 81 files with no
extensions, no names that meant anything, and no obvious structure. They turned out to be
**ChatGPT attachment blobs** — source code, screenshots, audio, a PDF and engineering notes —
plus two Arduino sketches and a circuit diagram from Drive itself.

Everything here is reconstructed from those bytes. Nothing was invented, and no file was
"improved" silently: the intake hash of every original is recorded, published copies are
byte-identical, and three sketches containing hard-coded WiFi credentials are redacted
(see [Integrity](#integrity-and-provenance)).

---

## Headline finding

**There are no conversation transcripts in this upload.** The original request expected
`refined_chat.txt` files reconstructed from ChatGPT history. That is not possible from this
data, and the honest answer is worth stating plainly:

| Test applied to all 81 blobs | Result |
|---|---|
| Contains `mapping` / `current_node` / `conversation_id` keys | **0 of 81** |
| Contains role-tagged dialogue (`USER:` / `ASSISTANT:`) | **0 of 81** |
| Is a JSON array of conversations | **0 files** (the only JSON is `package.json` and `tsconfig.json`) |
| Recoverable multi-turn dialogue | **0 conversations** |

What *is* here are the attachments a ChatGPT export keeps in `files/`, which is why this
repository publishes recovered **projects** rather than fabricated transcripts.

## What was recovered

| Collection | Files | What it is |
|---|---|---|
| [MAX30102 patient monitor](recovered/max30102-patient-monitor/README.md) | 18 | ESP32 firmware + a complete React/TypeScript PPG dashboard |
| [ESP8266 multi-patient monitor](recovered/esp8266-patient-monitor-mux/README.md) | 4 | Four iterations of a CD74HC4067 multiplexer sketch with a built-in web dashboard |
| [ESP32 audio player](recovered/esp32-audio-player/README.md) | 1 (+3 externals) | Helix MP3 decoder adapter, two DFPlayer Mini sketches, circuit diagram |
| [ESP32 thermistor ADC](recovered/esp32-thermistor-adc/README.md) | 1 | Raw ADC calibration sweep for an NTC divider |
| [Engineering notes](recovered/engineering-notes/README.md) | 3 | IRLZ44N coil-driver notes, KiCad 10 reference, leak-detector research |
| [Workstation logs](recovered/workstation-logs/README.md) | 2 | Windows audio-device inventory and a KiCad install session |
| [Prompt fragments](recovered/prompt-fragments/README.md) | 1 | Pasted request text — the only trace of the user's own wording |
| Media library | 49 | 46 screenshots/UI fragments, 2 MP3 clips, 1 PDF |
| Google Drive externals | 3 | DFPlayer Mini sketches + circuit diagram (byte-exact, with Drive links) |

Totals: **81 blobs → 76 unique payloads**, **30 recovered text/source files**,
**49 media files**, **3 externals**, **5 byte-identical duplicate groups**.

## Repository layout

```text
.
├── README.md                  ← you are here
├── INDEX.md                   ← every file, hash, duplicate and Drive link
├── NOTICE.md                  ← ownership, privacy and medical-safety notes
├── catalog/
│   ├── projects.json          ← curated mapping: blob → project → published path
│   └── source-integrity.json  ← intake SHA-256 for all 81 originals
├── sources/original-dat/      ← the 81 blobs as uploaded (3 redacted, recorded)
├── recovered/                 ← decoded sources, curated by project, real extensions
│   ├── max30102-patient-monitor/
│   │   ├── firmware/          ← .cpp sketches
│   │   └── web-app/           ← src/, package.json, tsconfig.json, vite.config.ts
│   ├── esp8266-patient-monitor-mux/firmware/
│   ├── esp32-audio-player/firmware/
│   ├── esp32-thermistor-adc/firmware/
│   ├── engineering-notes/notes/
│   ├── workstation-logs/logs/
│   └── prompt-fragments/prompts/
├── media/                     ← images/ audio/ documents/ (proper extensions)
├── external/google-drive/     ← .ino sketches, circuit diagram, provenance notes
├── docs/
│   ├── method.md              ← how classification and decoding work
│   ├── provenance.md          ← chain of custody, Drive IDs, hashes
│   ├── findings.md            ← what is here, what is not, what to check
│   └── recoverable-fragments.md
├── manifest/
│   ├── artifacts.json         ← machine-readable inventory (source of truth)
│   ├── artifacts.csv           ← the same, spreadsheet-friendly
│   └── duplicates.json
└── tools/
    ├── build.py               ← rebuild recovered/ + media/ + manifests from sources/
    └── verify.py              ← re-hash everything, fail on drift
```

## Start here

- **[INDEX.md](INDEX.md)** — the master inventory: every published file, its original blob,
  format, size and SHA-256.
- **[docs/findings.md](docs/findings.md)** — what this archive can and cannot tell you.
- **[recovered/max30102-patient-monitor/](recovered/max30102-patient-monitor/)** — the most
  complete project: firmware plus a readable React app tree.
- **[manifest/artifacts.json](manifest/artifacts.json)** — if you want to script against it.

## How the blobs were identified

Classification is **content-based**, never extension-based:

1. Magic bytes first (`\x89PNG`, `%PDF`, ID3/MPEG sync) → media, preserved with the correct
   extension.
2. Otherwise decode as UTF-8 and probe for JSON.
3. Language detection on the text (C++/Arduino headers, `import` statements, JSX, CSS blocks,
   CSV/time-series shape), then a curated project mapping in `catalog/projects.json`.
4. Rename to what the file *is* — `PPGAnalysisCanvas.tsx` instead of `content.txt` — while the
   original `.dat` name stays in the manifest.

Full detail: [docs/method.md](docs/method.md).

## Integrity and provenance

- **Intake hashes.** `catalog/source-integrity.json` records the SHA-256 of all 81 files exactly
  as they arrived, before any processing.
- **Published copies are byte-identical** to their source blobs, except three ESP8266 sketches
  that contained a hard-coded hotspot name and password. Those literals are replaced with
  `YOUR_WIFI_SSID` / `YOUR_WIFI_PASSWORD`; both the intake hash and the published hash are
  recorded, and the affected files are flagged in [INDEX.md](INDEX.md).
- **Duplicates are explained, not hidden.** Five byte-identical pairs collapsed 81 names into 76
  payloads; both names are kept in `manifest/duplicates.json`.
- **Reproducible.** `python tools/build.py` regenerates `recovered/`, `media/`, the manifests and
  `INDEX.md` from `sources/` and the catalog; `python tools/verify.py` re-hashes everything and
  exits non-zero on any drift. CI runs the verifier on every push.

```bash
python tools/build.py     # rebuild from the raw blobs
python tools/verify.py    # 400+ assertions: hashes, coverage, no leaked literals
```

## What this repository is not

- **It is not a chat export.** No transcripts, timestamps or speaker turns exist in the upload.
- **It is not a validated build.** The firmware was never compiled here and the web app was never
  assembled: files were uploaded as separate snippets. Import paths line up, but treat this as
  recovered source, not a working release.
- **It is not medical or electrical advice.** The patient-monitor work is a hobby/learning
  project; the notes contain corrections to earlier, over-confident claims.

## Ownership, privacy, safety

Read [NOTICE.md](NOTICE.md) before reusing anything. In short: the content is the repository
owner's personal work and is published for reference; the WiFi credential that appears in the
original sketches should be treated as compromised and rotated; the medical-style projects must
not be used for any real diagnosis or patient monitoring.

---

*Built from the Google Drive folder [`unknown`](https://drive.google.com/drive/folders/1j9AzwTdIaZm1z2ngNVuLrEN3WxO2JDAa).
Method, provenance and limitations: [docs/](docs/).*
