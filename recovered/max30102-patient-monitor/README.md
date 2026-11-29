# MAX30102 patient monitor — ESP32 firmware and React dashboard

A pulse-oximetry / PPG patient-monitor project: ESP32 firmware driving a MAX30102 (and MAX30105 + MPU6050) sensor, paired with a Vite + React + TypeScript dashboard that renders the PPG waveform, vitals and a patient directory. The web side is a complete, readable app tree reconstructed from individual pasted files.

## What's here

- ESP32-C3 PlatformIO firmware that samples MAX30102 and streams readings
- Second, smaller MAX30105 + MPU6050 sketch for motion-compensated PPG
- React dashboard: App shell, MonitorHeader, VitalSign cards, WaveformCanvas and PPGAnalysisCanvas, patient grid and intro screen
- Tooling config recovered as real files (package.json, tsconfig.json, vite.config.ts, index.css)

## Files

| File | Description | Source blob | Size | SHA-256 (16) |
|---|---|---|---|---|
| [`firmware/esp32-c3-platformio-main.cpp`](firmware/esp32-c3-platformio-main.cpp) | ESP32-C3 PlatformIO sketch with platformio.ini header | `file_000000001f8472078b8fb8c0424fb462.dat` | 13.0 KB | `ced867e9ae97d02f` |
| [`firmware/esp32-max30102-ppg-monitor.cpp`](firmware/esp32-max30102-ppg-monitor.cpp) | ESP32 MAX30102 PPG monitor (Arduino) | `file_0000000035607207abf4e82256a30dab.dat` | 11.6 KB | `2f6535160aa2aa56` |
| [`firmware/esp32-max30105-mpu6050.cpp`](firmware/esp32-max30105-mpu6050.cpp) | MAX30105 + MPU6050 PPG sketch | `file-6Q2GXQKE35YioBr15RHDSp.dat` | 3.4 KB | `527e18ed43c46f25` |
| [`web-app/index.html`](web-app/index.html) | Vite entry HTML | `file_0000000028b072088ec2bde51f6d5988.dat` | 311 B | `77db5033e456aba2` |
| [`web-app/package.json`](web-app/package.json) | Vite + React + Tailwind package manifest | `file_0000000032cc720889b390ec8afdf038.dat` | 628 B | `e5eee82c2d420011` |
| [`web-app/src/App.tsx`](web-app/src/App.tsx) | Dashboard application shell | `file_0000000073fc7208acb16b174761c059.dat` | 17.6 KB | `432640e0db8d8d2d` |
| [`web-app/src/components/IntroScreen.tsx`](web-app/src/components/IntroScreen.tsx) | Animated intro screen | `file_00000000cc5871f89a46cd470d45f0fe.dat` | 5.6 KB | `65c6ed89c7bc34d0` |
| [`web-app/src/components/MonitorHeader.tsx`](web-app/src/components/MonitorHeader.tsx) | MonitorHeader component | `file_0000000018e8720896e23d20ee0186f5.dat` | 1.9 KB | `260ef2bd842606d0` |
| [`web-app/src/components/PPGAnalysisCanvas.tsx`](web-app/src/components/PPGAnalysisCanvas.tsx) | PPGAnalysisCanvas — annotated PPG analysis | `file_0000000024b47208a6ee14f9719edeb5.dat` | 8.0 KB | `619bbf26396136ec` |
| [`web-app/src/components/PatientDirectory.tsx`](web-app/src/components/PatientDirectory.tsx) | Patient directory grid with motion transitions | `file_0000000099b87208ade502ff8f51c965.dat` | 10.4 KB | `b82c326543187989` |
| [`web-app/src/components/VitalSign.tsx`](web-app/src/components/VitalSign.tsx) | VitalSign card component | `file_00000000bbb07208affa330d6e06279f.dat` | 1.7 KB | `ed36c07db983cb86` |
| [`web-app/src/components/WaveformCanvas.tsx`](web-app/src/components/WaveformCanvas.tsx) | WaveformCanvas — live PPG trace | `file_000000005c0c72089e77332b60c4ead4.dat` | 3.5 KB | `007428af7b52270e` |
| [`web-app/src/index.css`](web-app/src/index.css) | Tailwind entry stylesheet | `file_00000000122c7208abbd0c734f8f606d.dat` | 341 B | `1ccd6fa79f38ac38` |
| [`web-app/src/lib/utils.ts`](web-app/src/lib/utils.ts) | cn() class-merge helper | `file_00000000fbac72089099b52aecf5a842.dat` | 169 B | `d1f1e0d62cb8d8d1` |
| [`web-app/src/main.tsx`](web-app/src/main.tsx) | React entry point | `file_0000000043707208b19912d30e2f0fa9.dat` | 230 B | `f268dc44f7124001` |
| [`web-app/src/utils/ppgSignal.ts`](web-app/src/utils/ppgSignal.ts) | PPG signal simulation and types | `file_00000000db4c720881004debf82fa52b.dat` | 5.4 KB | `5ccd46723327e75c` |
| [`web-app/tsconfig.json`](web-app/tsconfig.json) | TypeScript ES2020 config | `file_0000000002187208a4fb90df01c97c87.dat` | 681 B | `2a760f56fa49b969` |
| [`web-app/vite.config.ts`](web-app/vite.config.ts) | Vite config (React, Tailwind, single-file build) | `file_0000000026d472088ad3a058f552482f.dat` | 538 B | `18dd184b9091357f` |

## Caveats

- The dashboard and firmware were uploaded as separate pasted snippets; the tree mirrors the import paths they reference but has not been built or run.
- Renamed files reflect what the code does (e.g. PPGAnalysisCanvas.tsx from its PPGAnalysisCanvasProps interface), not necessarily the original filenames.

Every file above is byte-identical to the uploaded blob unless marked as redacted. Original blob hashes and the full inventory live in [`manifest/artifacts.json`](../../manifest/artifacts.json).
