#include <Arduino.h>
#include <Adafruit_NeoPixel.h>

constexpr uint8_t count = 8;
Adafruit_NeoPixel leds(count, RING_PIN, NEO_GRB + NEO_KHZ800);
char mode = '0';
uint32_t start = 0;

void setup() {
  Serial.begin(115200);
  leds.begin();
  leds.clear();
  leds.show();
  Serial.println("0 cycle, 1 single, 2 chase, 3 alternating, 4 white, 5 red-blue, 6 off, a-h individual");
}

void loop() {
  while (Serial.available()) {
    const char key = Serial.read();
    if (key == '?') {
      Serial.printf("P303 GPIO%d leds=%d mode=%c uptime=%lu ms\n", RING_PIN, count, mode, millis());
    }
    if ((key >= '0' && key <= '6') || (key >= 'a' && key <= 'h')) {
      mode = key;
      start = millis();
    }
  }
  const uint32_t t = millis() - start;
  const char state = mode == '0' ? '1' + ((t / 4800) % 5) : mode;
  const uint32_t white = leds.Color(32,32,32);
  leds.clear();
  for (uint8_t i = 0; i < count; ++i) {
    if ((state == '1' && i == 0) || (state == '2' && i == (t / 300) % count) ||
        (state == '3' && i % 2 == 0) || state == '4' || state == 'a' + i)
      leds.setPixelColor(i, white);
    if (state == '5')
      leds.setPixelColor(i, i % 2 ? leds.Color(0,0,32) : leds.Color(32,0,0));
  }
  leds.show();
  delay(15);
}
