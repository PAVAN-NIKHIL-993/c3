# ESP32 thermistor calibration — raw ADC characterisation

A standalone ESP-IDF/Arduino sketch that sweeps the ESP32 ADC with esp_adc_cal, reports raw-versus-calibrated millivolts and derives thermistor temperature for a 100 kΩ divider.

## What's here

- ADC1 channel 3 with a 100 kΩ series resistor
- Raw and calibrated voltage reporting for calibration work
- Beta-model temperature conversion

## Files

| File | Description | Source blob | Size | SHA-256 (16) |
|---|---|---|---|---|
| [`firmware/esp32-thermistor-adc-calibration.cpp`](firmware/esp32-thermistor-adc-calibration.cpp) | Raw ADC characterisation for a thermistor divider | `file-NuAD51C94MemxsqfLtzFHb.dat` | 4.1 KB | `825a8efed89cdcca` |

## Caveats

- Calibration constants are specific to the physical board used; re-run the sweep before relying on the numbers.

Every file above is byte-identical to the uploaded blob unless marked as redacted. Original blob hashes and the full inventory live in [`manifest/artifacts.json`](../../manifest/artifacts.json).
