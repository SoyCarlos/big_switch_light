#!/usr/bin/env python3
"""
Helper script — run this on the Pi to identify your Pro Micro's input device path.
"""
import evdev

devices = [evdev.InputDevice(path) for path in evdev.list_devices()]
if not devices:
    print("No input devices found. Try running with sudo.")
else:
    for d in devices:
        caps = d.capabilities()
        has_keys = evdev.ecodes.EV_KEY in caps
        print(f"{d.path}  [{d.name}]  keyboard={has_keys}")
