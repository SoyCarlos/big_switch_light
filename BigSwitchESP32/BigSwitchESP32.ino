/*
 * Big Switch — HomeKit Stateless Programmable Switch
 * Hardware: Elegoo ESP32 (ESP-WROOM-32)
 * Switch wired: one contact → GPIO 23, other contact → GND
 *
 * Mirrors the HAP-Python accessory:
 *   - Accessory name:  "Big Switch"
 *   - Service:         StatelessProgrammableSwitch
 *   - Characteristic:  ProgrammableSwitchEvent (Single Press = 0)
 */

#include "HomeSpan.h"

#define BUTTON_PIN 23

struct BigSwitch : Service::StatelessProgrammableSwitch {
  Characteristic::ProgrammableSwitchEvent switchEvent;
  SpanButton btn;

  BigSwitch() : Service::StatelessProgrammableSwitch(),
                btn(BUTTON_PIN) {
  }

  // Called by HomeSpan whenever a registered button event fires
  void button(int pin, int pressType) override {
    Serial.printf("button() called — pin=%d pressType=%d\n", pin, pressType);
    if (pressType == SpanButton::SINGLE) {
      Serial.println("Sending Single Press");
      switchEvent.setVal(0);  // 0 = Single Press (HAP spec)
    }
  }
};

void setup() {
  Serial.begin(115200);

  homeSpan.begin(Category::ProgrammableSwitches, "Big Switch");

  new SpanAccessory();

    new Service::AccessoryInformation();
      new Characteristic::Name("Big Switch");
      new Characteristic::Manufacturer("flehrad");
      new Characteristic::Model("BigSwitch PCB");
      new Characteristic::SerialNumber("bigswitch-esp32");
      new Characteristic::FirmwareRevision("1.0");
      new Characteristic::Identify();

    new BigSwitch();
}

void loop() {
  homeSpan.poll();
}
