#include <Wire.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>

#define SCREEN_WIDTH 128
#define SCREEN_HEIGHT 64
#define OLED_ADDR 0x3C
#define IR_PIN 2

Adafruit_SSD1306 display(SCREEN_WIDTH, SCREEN_HEIGHT, &Wire, -1);

float lin_vel = 0.0;
float ang_vel = 0.0;
bool obstacle = false;
bool prev_obstacle = false;
bool link_active = false;
unsigned long last_rx_ms = 0;
unsigned long last_tx_ms = 0;
String input_buf = "";

void drawScreen() {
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
  display.print(obstacle ? 0.00 : lin_vel, 2);

  display.setCursor(0, 38);
  display.print("W:");
  display.print(obstacle ? 0.00 : ang_vel, 2);

  // Footer
  display.setTextSize(1);
  display.setCursor(0, 56);
  if (obstacle) {
    display.print("!! E-STOP: OBSTACLE !!");
  } else if (link_active) {
    display.print("STATUS: LINK ACTIVE");
  } else {
    display.print("STATUS: WAITING...");
  }

  display.display();
}

void setup() {
  pinMode(LED_BUILTIN, OUTPUT);
  pinMode(IR_PIN, INPUT);
  Serial.begin(115200);

  if (!display.begin(SSD1306_SWITCHCAPVCC, OLED_ADDR)) {
    while (true) {
      digitalWrite(LED_BUILTIN, !digitalRead(LED_BUILTIN));
      delay(150);
    }
  }

  drawScreen();
}

void loop() {
  // 1. Read IR sensor (Active LOW: LOW = obstacle detected)
  obstacle = (digitalRead(IR_PIN) == LOW);
  if (obstacle != prev_obstacle) {
    prev_obstacle = obstacle;
    drawScreen();
  }

  // 2. Send IR status back to ROS 2 at 10 Hz
  if (millis() - last_tx_ms >= 100) {
    last_tx_ms = millis();
    Serial.print("OBS:");
    Serial.println(obstacle ? 1 : 0);
  }

  // 3. Receive /cmd_vel from ROS 2
  while (Serial.available() > 0) {
    char c = Serial.read();
    if (c == '\n') {
      int comma = input_buf.indexOf(',');
      if (comma > 0) {
        lin_vel = input_buf.substring(0, comma).toFloat();
        ang_vel = input_buf.substring(comma + 1).toFloat();
        last_rx_ms = millis();
        link_active = true;
        digitalWrite(LED_BUILTIN, !digitalRead(LED_BUILTIN));
        drawScreen();
      }
      input_buf = "";
    } else if (c != '\r') {
      input_buf += c;
    }
  }

  // 4. Timeout to WAITING if no ROS 2 packet for 1.5s
  if (link_active && (millis() - last_rx_ms > 1500)) {
    lin_vel = 0.0;
    ang_vel = 0.0;
    link_active = false;
    drawScreen();
  }
}
