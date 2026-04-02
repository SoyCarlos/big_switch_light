# 🔴 Big Switch Light

A big clicky button that shows up in HomeKit as a programmable switch, so you can attach it to any light or automation in the Home app.

## 🏗️ How it works

A [NovelKeys Big Switch](https://novelkeys.com/products/the-big-switch-series?_pos=1&_sid=cd9ac5e6b&_ss=r) is mounted on [flehrad's Big Switch PCB](https://github.com/flehrad/Big-Switch-PCB). Two wires from the switch contacts run directly to an ESP32, which runs a HomeSpan sketch that advertises itself as a HomeKit accessory — specifically a stateless programmable switch. Once paired, you can attach it to any light or scene directly in the Home app, no Home Assistant required.

```
🔴 Big Switch → ESP32 (HomeSpan) → 💡 HomeKit
```

## 📦 Project structure

```
BigSwitchESP32/
  BigSwitchESP32.ino   — HomeSpan sketch (current, ESP32)
pi/
  switch_listener.py   — original HAP-python accessory server (Pi Zero W)
  find_device.py       — helper to identify /dev/input/eventX on the Pi
  big-switch-light.service — systemd unit file for the Pi setup
  requirements.txt     — HAP-python + evdev
```

## 🛠️ Setup (ESP32 — current)

### Hardware

- Elegoo ESP32 (ESP-WROOM-32)
- Switch wired directly to the ESP32 headers:
  - D9 on the Big Switch PCB → GPIO 23 on ESP32
  - D10 on the Big Switch PCB → GND on ESP32

### Arduino IDE

1. Preferences → Additional boards manager URLs, add:
   ```
   https://raw.githubusercontent.com/espressif/arduino-esp32/gh-pages/package_esp32_index.json
   ```
2. Tools → Board → Boards Manager → search `esp32` by Espressif → Install
3. Sketch → Include Library → Manage Libraries → search `HomeSpan` → Install

**Board settings**

| Setting | Value |
|---|---|
| Board | ESP32 Dev Module |
| Upload Speed | 921600 |
| Flash Size | 4MB (32Mb) |
| Partition Scheme | No OTA (2MB APP / 2MB SPIFFS) |

> The default partition scheme is too small for HomeSpan. No OTA (2MB APP) is required.

### Flashing

1. Connect ESP32 via USB-C, select the port under Tools → Port
2. Click Upload
3. If upload stalls at "Connecting..." — hold the **BOOT** button until upload starts

### First-time WiFi + HomeKit pairing

Open Serial Monitor at **115200 baud**, then press the **EN** (reset) button on the ESP32 to see boot output cleanly.

**Configure WiFi** — type `W` and follow the prompts:
```
SSID: YourNetwork
Password: yourpassword
```

**Set a custom pairing code** (optional) — type `S` followed by digits only:
```
S 92549741
```

**Pair with HomeKit** — Home app → **+** → **Add Accessory** → **More Options** → select **Big Switch** → enter the PIN (default: `466-37-726`).

**Create an automation** — Automations tab → **+** → **An Accessory is Controlled** → Big Switch → Single Press → choose your lights.

**Useful serial commands**

| Command | Action |
|---|---|
| `W` | Configure WiFi |
| `S <code>` | Set HomeKit pairing code |
| `X` | Unpair all HomeKit controllers |
| `R` | Reboot |
| `?` | Show all commands |

### Verifying button presses

With Serial Monitor open, pressing the switch should print:
```
button() called — pin=23 pressType=0
Sending Single Press
```

---

## 🗂️ Original setup (Raspberry Pi Zero W)

The initial version used a Pi Zero W running a HAP-python accessory server. The Big Switch PCB had a Pro Micro soldered on, which connected via USB to the Pi and appeared as a USB HID keyboard. A Python script read keypresses via `evdev` and exposed them to HomeKit using HAP-python.

```
🔴 Big Switch → Pro Micro → USB → Pi Zero W (HAP-python) → 💡 HomeKit
```

The Pi Zero W's USB port cannot supply enough power to reliably drive the Pro Micro on its own — a powered USB hub between the Pi and the Pro Micro is required, otherwise the device fails to enumerate or drops intermittently.

This was replaced with the ESP32 setup to simplify the hardware — the Pro Micro, powered hub, and Pi are no longer needed. The switch wires directly to the ESP32, which handles both the HomeKit HAP server and button detection in a single self-contained device.

The original Pi files are preserved in `pi/` for reference. See the setup instructions inside that folder's files if you need to revive the Pi setup.

---

## ⚙️ ESP32 sketch configuration

| Parameter | Value | Description |
|---|---|---|
| `BUTTON_PIN` | `23` | GPIO pin the switch is wired to |
| Press type | Single Press (0) | Only single press is used |
