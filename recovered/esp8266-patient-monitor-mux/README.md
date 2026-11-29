# ESP8266 multi-patient monitor with CD74HC4067 multiplexer

Four iterations of one ESP8266 sketch that reads up to ten NTC thermistors through a CD74HC4067 16-channel analog multiplexer and serves a small on-device web dashboard with editable patient names, calibration values and CSV export.

## What's here

- Self-hosted ESP8266WebServer dashboard, no external backend
- 16-channel mux around a single ADC pin (S0–S3 on D1–D4)
- Per-patient name and calibration editing plus CSV download
- Two variants add a live chart endpoint (/data); two are chart-free

## Files

| File | Description | Source blob | Size | SHA-256 (16) |
|---|---|---|---|---|
| [`firmware/esp8266-monitor-basic.cpp`](firmware/esp8266-monitor-basic.cpp) | Chart-free variant (569 lines) *(credential literals redacted)* | `file_00000000758c71f899c2d686ea413a5a.dat` | 11.7 KB | `e8190d892458b8cf` |
| [`firmware/esp8266-monitor-chart.cpp`](firmware/esp8266-monitor-chart.cpp) | Chart variant with /data endpoint (696 lines) *(credential literals redacted)* | `file_00000000795071f8984705f7b403e869.dat` | 15.0 KB | `518ffff9d6acc856` |
| [`firmware/esp8266-monitor-full-ajax-chart.cpp`](firmware/esp8266-monitor-full-ajax-chart.cpp) | Largest variant: /data + chart + AJAX refresh (812 lines) *(credential literals redacted)* | `file_00000000262c720ba55acb00183b2d2f.dat` | 16.5 KB | `beda7d1494f302df` |
| [`firmware/esp8266-monitor-template.cpp`](firmware/esp8266-monitor-template.cpp) | Chart-free variant with placeholder WiFi credentials (571 lines) | `file_00000000df1871fa8397b77aafee2a6f.dat` | 11.7 KB | `c41392dda4744433` |

## Caveats

- Variant order is unknown — the uploads carry no timestamps, so the -full / -chart / -basic / -template names describe features, not chronology.
- WiFi credentials were hard-coded in three sketches and are redacted here; rotate that hotspot password if the network is still in use.

Every file above is byte-identical to the uploaded blob unless marked as redacted. Original blob hashes and the full inventory live in [`manifest/artifacts.json`](../../manifest/artifacts.json).
