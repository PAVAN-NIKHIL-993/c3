# Workstation logs — Windows audio devices and a KiCad install session

Terminal and CSV captures from a Windows 10 machine: the audio endpoint inventory used for DroidCam troubleshooting, and a KiCad installation/cleanup session with registry and service commands.

## What's here

- Audio device inventory (USB Audio, Bluetooth headset, Rockerz 330ANC)
- KiCad install session: registry cleanup, service queries, driver checks

## Files

| File | Description | Source blob | Size | SHA-256 (16) |
|---|---|---|---|---|
| [`logs/audio-devices.csv`](logs/audio-devices.csv) | Audio endpoint inventory (DroidCam troubleshooting) | `file_0000000014b471fab837411d781f4bce.dat` | 11.1 KB | `0cd2dc0889a61e4d` |
| [`logs/windows-kicad-install-session.log`](logs/windows-kicad-install-session.log) | Windows terminal session during KiCad installation | `file_0000000095d08208bdb18cbff042a2b3.dat` | 16.4 KB | `6052d2e045fa3268` |

## Caveats

- Contains machine-specific paths and device identifiers; review before reusing the logs elsewhere.

Every file above is byte-identical to the uploaded blob unless marked as redacted. Original blob hashes and the full inventory live in [`manifest/artifacts.json`](../../manifest/artifacts.json).
