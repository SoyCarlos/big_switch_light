#!/usr/bin/env python3
"""
Big Switch HomeKit Accessory
Appears in HomeKit as a stateless programmable switch (button).
"""

import asyncio
import logging
import os
import signal

import evdev
from pyhap.accessory import Accessory
from pyhap.accessory_driver import AccessoryDriver
from pyhap.const import CATEGORY_PROGRAMMABLE_SWITCH

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger(__name__)

DEVICE_PATH = os.environ.get("DEVICE_PATH", "")
DEVICE_NAME_HINT = os.environ.get("DEVICE_NAME_HINT", "flehrad BigSwitch PCB")
DEBOUNCE_SECONDS = float(os.environ.get("DEBOUNCE_SECONDS", "0.5"))
PERSIST_FILE = os.environ.get("PERSIST_FILE", "/home/pi/big_switch_light/accessory.state")


def find_keyboard(name_hint: str) -> evdev.InputDevice:
    if DEVICE_PATH:
        device = evdev.InputDevice(DEVICE_PATH)
        log.info("Using device from DEVICE_PATH: %s (%s)", device.name, device.path)
        return device
    devices = [evdev.InputDevice(path) for path in evdev.list_devices()]
    # Prefer exact name match, then substring match
    for device in sorted(devices, key=lambda d: d.path):
        if device.name.lower() == name_hint.lower():
            log.info("Found device: %s (%s)", device.name, device.path)
            return device
    for device in sorted(devices, key=lambda d: d.path):
        if name_hint.lower() in device.name.lower():
            log.info("Found device: %s (%s)", device.name, device.path)
            return device
    # Fallback: first device with key capabilities
    for device in sorted(devices, key=lambda d: d.path):
        if evdev.ecodes.EV_KEY in device.capabilities():
            log.info("Falling back to: %s (%s)", device.name, device.path)
            return device
    raise RuntimeError("No keyboard device found. Run find_device.py to list available devices.")


class BigSwitch(Accessory):
    """HomeKit Stateless Programmable Switch backed by the Big Switch hardware."""

    category = CATEGORY_PROGRAMMABLE_SWITCH

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        serv = self.add_preload_service("StatelessProgrammableSwitch")
        self.switch_event = serv.get_characteristic("ProgrammableSwitchEvent")

    async def run(self):
        device = find_keyboard(DEVICE_NAME_HINT)
        last_press = 0.0
        log.info("Listening for keypresses on %s", device.path)
        async for event in device.async_read_loop():
            if event.type == evdev.ecodes.EV_KEY and event.value == 1:
                now = asyncio.get_event_loop().time()
                if now - last_press < DEBOUNCE_SECONDS:
                    continue
                last_press = now
                log.info("Button pressed — sending Single Press to HomeKit")
                self.switch_event.set_value(0)


def main():
    driver = AccessoryDriver(
        port=51826,
        persist_file=PERSIST_FILE,
    )
    driver.add_accessory(BigSwitch(driver, "Big Switch"))
    signal.signal(signal.SIGTERM, driver.signal_handler)
    driver.start()


if __name__ == "__main__":
    main()
