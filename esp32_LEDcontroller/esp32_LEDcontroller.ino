#include <FastLED.h>

#define LED_PIN    14
#define NUM_LEDS   200
#define BRIGHTNESS 128
#define LED_TYPE   WS2812
#define COLOR_ORDER GRB

CRGB leds[NUM_LEDS];

int currentMode = 0;
CRGB currentColor = CRGB::Black;
int strumEvent = 0; // 0=no strum, 1=up, -1=down
int whammyValue = 255; // 0-255, from python analog scaling

// --- Ripple variables ---
int ripplePos = 0;

// --- Pulse variables ---
int pulseDir = 1;
uint8_t pulseBrightness = 128;

void setup() {
  Serial.begin(115200);
  FastLED.addLeds<LED_TYPE, LED_PIN, COLOR_ORDER>(leds, NUM_LEDS);
  FastLED.clear();
  FastLED.show();
}

void loop() {
  // --- Handle serial input ---
  while (Serial.available()) {
    String line = Serial.readStringUntil('\n');
    line.trim();
    if (line.startsWith("MODE")) {
      currentMode = line.substring(5).toInt();
      // reset mode variables if needed
      ripplePos = 0;
      pulseBrightness = 128;
    } 
    else if (line.startsWith("STRUM")) {
      String s = line.substring(6);
      if (s == "UP") strumEvent = 1;
      else if (s == "DOWN") strumEvent = -1;
    } 
    else {
      // Assume R G B
      int r, g, b;
      sscanf(line.c_str(), "%d %d %d", &r, &g, &b);
      currentColor = CRGB(r, g, b);
      // Optionally scale whammy based on max color channel
      whammyValue = max(r, max(g,b));
    }
  }

  // --- Run mode logic ---
  switch (currentMode) {
    case 0: // Static color
      fill_solid(leds, NUM_LEDS, currentColor);
      break;

    case 1: // Ripple
      if (strumEvent != 0) {
        ripplePos = (strumEvent == 1) ? 0 : NUM_LEDS - 1;
      }
      FastLED.clear();
      for (int i = 0; i < 5; i++) { // small ripple
        int pos = (ripplePos + i*2) % NUM_LEDS;
        leds[pos] = currentColor;
      }
      ripplePos = (ripplePos + 1) % NUM_LEDS;
      break;

    case 2: // Rainbow chase
      {
        static uint8_t hue = 0;
        if (strumEvent != 0) {
          hue += (strumEvent == 1) ? 20 : -20;
        }
        uint8_t brightness = max(currentColor.r, max(currentColor.g, currentColor.b));
        for (int i = 0; i < NUM_LEDS; i++) {
          leds[i] = CHSV((hue + i*5) % 255, 255, brightness);
        }
        hue++;
      }
      break;

    case 3: // Pulse blink
      pulseBrightness += pulseDir*5;
      if (pulseBrightness >= whammyValue) pulseDir = -1;
      if (pulseBrightness <= 0) pulseDir = 1;
      fill_solid(leds, NUM_LEDS, currentColor.nscale8_video(pulseBrightness));
      if (strumEvent != 0) pulseBrightness = whammyValue; // trigger pulse
      break;
  }

  strumEvent = 0; // reset after handling
  FastLED.show();
  delay(20);
}
