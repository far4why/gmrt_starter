#include <Wire.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>

#define SCREEN_WIDTH 128
#define SCREEN_HEIGHT 64
#define OLED_ADDR 0x3C

Adafruit_SSD1306 display(SCREEN_WIDTH, SCREEN_HEIGHT, &Wire, -1);

float lin_vel = 0.0;
float ang_vel = 0.0;
unsigned long last_rx_ms = 0;
String input_buf = "";

void drawScreen(bool connected) {
  display.clearDisplay();
  display.setTextColor(SSD1306_WHITE);

  // Header
  display.setTextSize(1);
  display.setCursor(0, 0);
  display.print("GMRT ROS2 TELEMETRY");
  display.drawLine(0, 10, 127, 10, SSD1306_WHITE);

  // Velocities
  display.setTextSize(2);
  display.setCursor(0, 18);
  display.print("V:");
  display.print(lin_vel, 2);

  display.setCursor(0, 38);
  display.print("W:");
  display.print(ang_vel, 2);

  // Link status footer
  display.setTextSize(1);
  display.setCursor(0, 56);
  if (connected) {
    display.print("STATUS: LINK ACTIVE");
  } else {
    display.print("STATUS: WAITING...");
  }

  display.display();
}

void setup() {
  pinMode(LED_BUILTIN, OUTPUT);
  Serial.begin(115200);

  if (!display.begin(SSD1306_SWITCHCAPVCC, OLED_ADDR)) {
    // Blink fast if OLED not found
    while (true) {
      digitalWrite(LED_BUILTIN, !digitalRead(LED_BUILTIN));
      delay(150);
    }
  }

  drawScreen(false);
}

void loop() {
  while (Serial.available() > 0) {
    char c = Serial.read();
    if (c == '\n') {
      int comma = input_buf.indexOf(',');
      if (comma > 0) {
        lin_vel = input_buf.substring(0, comma).toFloat();
        ang_vel = input_buf.substring(comma + 1).toFloat();
        last_rx_ms = millis();
        digitalWrite(LED_BUILTIN, !digitalRead(LED_BUILTIN));
        drawScreen(true);
      }
      input_buf = "";
    } else if (c != '\r') {
      input_buf += c;
    }
  }

  // Timeout to WAITING if no ROS 2 packet for 1.5s
  if (last_rx_ms > 0 && (millis() - last_rx_ms > 1500)) {
    lin_vel = 0.0;
    ang_vel = 0.0;
    last_rx_ms = 0;
    drawScreen(false);
  }
}
