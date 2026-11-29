# ESP32 audio playback — Helix MP3 decoder

A C++ adapter header that wires the Helix fixed-point MP3 decoder into an ESP32 audio pipeline, plus two Arduino DFPlayer Mini sketches and the circuit diagram kept in the Google Drive folder. The matching audio clips are preserved under media/audio/.

## What's here

- Helix MP3 decoder wrapper header (CommonHelix, mp3common, mp3dec)
- Two DFPlayer Mini wiring sketches recovered from Google Drive
- Circuit diagram (PNG) preserved with its provenance note
- Two short MP3 clips that travelled with the same upload

## Files

| File | Description | Source blob | Size | SHA-256 (16) |
|---|---|---|---|---|
| [`firmware/helix-mp3-decoder.h`](firmware/helix-mp3-decoder.h) | Helix MP3 decoder adapter header | `file_000000009a7c71fa941dd455c7620aaa.dat` | 5.1 KB | `3a0a036bc3c004e2` |

## Caveats

- The decoder header depends on libhelix-mp3 sources that were not part of the upload.
- The sketches target different pin maps; compare them before flashing.

Every file above is byte-identical to the uploaded blob unless marked as redacted. Original blob hashes and the full inventory live in [`manifest/artifacts.json`](../../manifest/artifacts.json).
