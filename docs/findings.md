# Findings

A short, honest read-out of what this archive contains, what it does not, and what to check
before using any of it.

## 1. The upload is attachments, not conversations

All 81 blobs are ChatGPT **attachment** payloads: pasted code, screenshots, audio clips, a PDF,
engineering notes and terminal logs. None contains a conversation tree. Every structural test
(`mapping`, `current_node`, `author.role`, `USER:`/`ASSISTANT:` headers, top-level conversation
arrays) returns zero hits.

**Consequence:** the originally requested `refined_chat.txt` files cannot be produced. There is
no dialogue to render, and generating one would fabricate history. The archive therefore
preserves and organises the attachments, and publishes the one place where prompt wording
survives (see [recoverable-fragments.md](recoverable-fragments.md)).

If full transcripts are wanted, upload the export's `conversations.json` (or the complete export
`.zip`: `conversations.json` + `files/`). The attachment half is already here.

## 2. There is a real project behind most of the blobs

The material clusters into coherent work rather than random snippets:

| Project | Evidence in the archive |
|---|---|
| **MAX30102 patient monitor** | ESP32 firmware sampling MAX30102/MAX30105, plus a full React dashboard (`App.tsx`, `MonitorHeader`, `VitalSign`, `WaveformCanvas`, `PPGAnalysisCanvas`, animated `PatientDirectory`, `IntroScreen`) with `package.json`, `tsconfig.json`, `vite.config.ts` |
| **ESP8266 multi-patient monitor** | Four iterations of one sketch reading ten thermistors via a CD74HC4067 16-channel mux, with an on-device web dashboard, editable names/calibration and CSV export; two variants add a `/data` chart endpoint |
| **ESP32 audio** | Helix MP3 decoder adapter header, two DFPlayer Mini sketches, a circuit diagram and two MP3 clips |
| **ESP32 thermistor ADC** | A calibration sweep comparing raw ADC values with `esp_adc_cal` millivolts for a 100 kΩ divider |
| **Notes and logs** | Revised IRLZ44N coil-driver notes with corrected MOSFET/PWM claims, KiCad 10.0.4 shortcut reference, flood/leak detector survey, Windows audio-device inventory and a KiCad install session |

The React files reference each other (`App.tsx` imports the exact components present), which is
why they were assembled into `recovered/max30102-patient-monitor/web-app/`. Treat that tree as a
*reading aid*: it mirrors the imports, but it was never installed, built or type-checked.

## 3. Duplication was real but small

Five byte-identical pairs collapse 81 filenames into 76 payloads: one duplicated ESP8266/PPG
draft, one duplicated audio-device CSV, and three duplicated screenshots. Both names remain in
[`manifest/duplicates.json`](../manifest/duplicates.json); only one copy is published.

## 4. A credential leaked into three sketches

Three ESP8266 variants hard-code a hotspot SSID and password. They are redacted here and the
intake hashes are preserved. **Treat that hotspot password as compromised** — it also appears
in the earlier public copy of these files — and change it if the network is still used.

## 5. Nothing here is validated

- No firmware was compiled; no dependency versions are pinned beyond the recovered manifests.
- The medical-style dashboards display **simulated** vitals (the frontend even ships a
  `ppgSignal` simulator). They are learning projects, not clinical software.
- The coil-driver notes explicitly correct earlier over-confident claims (MOSFET fully-on at
  3.3 V, guaranteed resonance gain, unnecessary flyback diode). Read the corrections, not the
  original claims.
- The `esp32-thermistor-adc` calibration constants belong to one specific board.

## 6. What to do next, if anything

1. **If transcripts matter:** upload `conversations.json` and the attachment half can be joined
   to it by filename.
2. **If the code matters:** pick a project, add the missing scaffolding (the Helix library, the
   remaining React components such as `PPGAnalysisCanvas`'s styles), and build it in CI.
3. **If the media matters:** the 46 images are unexamined screenshot fragments. Opening them and
   renaming by subject would add real value; hashes and dimensions are already recorded.
4. **Housekeeping:** rotate the hotspot credential, and decide whether the raw workstation logs
   (paths, device identifiers) should stay public.
