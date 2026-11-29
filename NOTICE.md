# Notice

## Ownership and licence

The recovered code, notes, logs and media in this repository are the personal work of the
repository owner (`PAVAN-NIKHIL-993`). They are published here for reference and archival
purposes. **No licence is granted** for reuse, redistribution or commercial use beyond viewing
and personal study on GitHub; if you want to use something, ask the owner.

Third-party names that appear in the recovered material (Espressif, Arduino, Maxim/Analog
Devices, Helix, DFPlayer, KiCad, Tailwind, React, Framer Motion and others) belong to their
respective owners and are mentioned descriptively only.

## Credentials

Three ESP8266 sketches in the original upload contained a hard-coded WiFi SSID and password.
They are redacted in this repository (see [`docs/method.md`](docs/method.md#6-redaction)), but
the same literals exist in earlier public copies of these files. **Treat that hotspot password
as compromised and rotate it.**

No other credentials, tokens or API keys were found in the 81 blobs at intake. If you spot one,
open an issue rather than copying it into a discussion.

## Privacy

The archive includes workstation logs (Windows terminal session, audio-device inventory) and 46
screenshots that were never reviewed individually. They may contain machine names, device
identifiers or UI text that was not intended for publication. If that is a concern, the
`sources/`, `media/` and `recovered/workstation-logs/` directories can be removed without
affecting the code projects.

## Safety

- **Medical:** the MAX30102 / ESP8266 patient-monitor work is a hobby and learning project.
  Vitals shown by the dashboard are simulated. Do not use any of it for diagnosis, triage or
  patient monitoring.
- **Electrical:** the coil-driver and thermistor notes are informal engineering notes with known
  corrections; they are not validated designs. Mains-adjacent or high-current work needs proper
  isolation, fusing and supervision.
- **Software:** nothing here was built or tested in this repository. Treat the code as recovered
  source that needs review before it runs on hardware.

## Accuracy

Every claim in the documentation is derived from the bytes in `sources/original-dat/`. Where a
fact could not be established — original filenames, dates, conversation order, whether code
compiled — it is stated as unknown rather than guessed. Corrections are welcome via an issue.
