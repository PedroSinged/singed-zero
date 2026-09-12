# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project overview

Singed Zero — a Flipper Zero-inspired multi-tool for wireless security research: ESP32 + MicroPython, SSD1306 OLED (128x64, I2C), 3-button input (up/down/select). Built and documented publicly for educational purposes. See [README.md](README.md) for the feature list and version history.

## Dev workflow

There is no build step and no automated test suite — this is MicroPython source pushed directly to the device's filesystem.

- Base firmware (gitignored, lives in `firmware-esp32/`) is flashed once with `esptool.py --chip esp32 write_flash -z 0x1000 firmware-esp32/<file>.bin`.
- App code under `SingedZero/firmware/` is synced to the board over serial (Pymakr / `mpremote cp -r` / `ampy put`); `main.py` runs automatically on boot/reset.
- To iterate: edit `.py` files, sync, then soft-reset (Ctrl+D in the REPL) or power-cycle.
- You can sanity-check syntax off-device with `python -m py_compile <file>`, but it will not catch MicroPython-only imports (`machine`, `ssd1306`, `network`, `ubluetooth`, `urandom` don't exist outside the device) or MicroPython-only APIs.
- `config.json` is written to the device's flash at runtime by `settings.py` — it's device state, not something to create in the repo.

## Architecture

- [main.py](SingedZero/firmware/main.py) — hardware init (I2C/OLED/buttons) plus the state-machine loop. `menus` (screen -> list of item labels) and `navegacao` (screen -> list of next-states, aligned by index) drive navigation; when adding a menu item, both lists must be updated together and stay the same length.
- [input.py](SingedZero/firmware/input.py) — `Botao`/`Botoes`: debounced edge-triggered reads (`pressionado()`), raw hold check (`segurando()`), and `aguardar_solto()` (blocks until release, used so the press that opens a screen isn't immediately read as "stop").
- [oled/ui.py](SingedZero/firmware/oled/ui.py) — all shared drawing: menu, paginated list, generic status screen (used by the scan/spam loops), loading animation, header/footer. New screens should reuse these instead of hand-rolling `oled.fill/text/show` sequences.
- [settings.py](SingedZero/firmware/settings.py) + [configs.py](SingedZero/firmware/configs.py) — settings (OLED contrast, beacon interval, BLE spam interval) persisted to `config.json`, edited from the "Configs" menu.
- `wifi/scanner.py`, `wifi/beacon.py`, `bluetooth/ble_scanner.py`, `bluetooth/ble_spam.py`, `bluetooth/ble_spam_android.py` — one `executar_*(oled, botao_select, ...)` per feature. Each owns its own loop (poll button, do work, redraw, sleep) and returns control to `main.py`'s state machine on exit.

## Known constraints

- Beacon spam changes one AP's SSID via `ap.config(essid=...)`, which makes the ESP-IDF Wi-Fi stack restart the AP internally — that restart, not the Python loop, is the real speed ceiling. True simultaneous multi-SSID beacon spam needs raw 802.11 frame injection (`esp_wifi_80211_tx`), which stock MicroPython's `network` module does not expose.
- `ble.gap_advertise()`'s interval must be >= 20000 (µs) — below the BLE minimum, advertising silently fails (this was a real bug in the original BLE spam code; already fixed).
- Wi-Fi Deauth and true multi-SSID beacon spam are on the README roadmap but blocked on the point above until the native module (next section) exists.

## Planned architecture change (decided, not yet implemented)

Decision: extend MicroPython with a **custom native C module**, compiled into a self-built MicroPython firmware via ESP-IDF, exposing raw 802.11 TX (`esp_wifi_80211_tx`) and promiscuous/monitor mode (`esp_wifi_set_promiscuous`) to Python. This was chosen over a full Arduino/C++ rewrite (would discard the working app and MicroPython's fast edit/flash loop) and over staying pure-MicroPython (permanently accepts the beacon-speed/no-monitor-mode/no-real-deauth ceiling).

`esp_wifi_80211_tx` blocks deauth frames by default; bypassing that requires patching the IDF toolchain. If deauth is ever wired up, treat it as an authorized-pentest-only feature, not part of the default build.

**When this lands: update README.md's roadmap/progress section and this file's "Known constraints" section above — both describe the pre-native-module limits and will be stale otherwise.**

## Working on this project

- This is a dual-use offensive-security device, shared publicly for education. The Wi-Fi/BLE spam features (and eventually deauth) are intentionally disruptive to nearby devices/networks by design — keep changes scoped to what's in the README/this file, and don't extend disruptive capability (e.g. wiring up real deauth) without the user explicitly asking for it.
- Code, comments, and identifiers throughout the codebase are in Portuguese (pt-BR) — match that convention in new code.
