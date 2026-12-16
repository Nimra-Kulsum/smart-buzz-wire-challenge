/*
 * Smart Buzz Wire Challenge — Arduino Uno USB Serial Controller
 * Connects to Windows 11 laptop over USB (115200 baud).
 *
 * Proposed Pin Mapping (Safe 5V Arduino Uno Digital Pins, avoiding D0/D1 USB Serial):
 *   D2  -> Zone 1 (Easy Curve)        [INPUT_PULLUP]
 *   D3  -> Zone 2 (Sharp Corner)      [INPUT_PULLUP]
 *   D4  -> Zone 3 (Narrow Zig-Zag)    [INPUT_PULLUP]
 *   D5  -> Zone 4 (Final Challenge)   [INPUT_PULLUP] (leave unconnected for 3-zone track)
 *   D6  -> Finish Pad                 [INPUT_PULLUP]
 *   D7  -> Optional START Button      [INPUT_PULLUP]
 *   D8  -> Optional PAUSE Button      [INPUT_PULLUP]
 *   D9  -> Optional RESET Button      [INPUT_PULLUP]
 *   D13 -> Built-in Status LED        [OUTPUT]
 *   GND -> Handheld Metal Loop Wand & button common ground
 *
 * Includes TEST_MODE (jumper-wire pin test without building the physical track):
 *   Send "TEST:ON" over Serial -> touching GND to D2..D6 emits "TEST:ZONE:1..4" or "TEST:FINISH".
 *   Send "TEST:OFF" to return to normal gameplay mode.
 */

const uint8_t ZONE_PINS[4] = {2, 3, 4, 5};
const uint8_t FINISH_PIN = 6;
const uint8_t BTN_START_PIN = 7;
const uint8_t BTN_PAUSE_PIN = 8;
const uint8_t BTN_RESET_PIN = 9;

const unsigned long DEBOUNCE_MS = 45;
const unsigned long HIT_COOLDOWN_MS = 900;
const unsigned long HEARTBEAT_MS = 4000;

unsigned long lastHitTime = 0;
unsigned long lastFinishTime = 0;
unsigned long lastHeartbeatTime = 0;
unsigned long lastBtnTime = 0;

bool lastBtnStart = HIGH;
bool lastBtnPause = HIGH;
bool lastBtnReset = HIGH;
bool testMode = false;

void setup() {
  Serial.begin(115200);
  for (uint8_t i = 0; i < 4; i++) {
    pinMode(ZONE_PINS[i], INPUT_PULLUP);
  }
  pinMode(FINISH_PIN, INPUT_PULLUP);
  pinMode(BTN_START_PIN, INPUT_PULLUP);
  pinMode(BTN_PAUSE_PIN, INPUT_PULLUP);
  pinMode(BTN_RESET_PIN, INPUT_PULLUP);
  pinMode(LED_BUILTIN, OUTPUT);
  digitalWrite(LED_BUILTIN, LOW);

  delay(200);
  Serial.println("READY");
}

void handleSerialCommands() {
  if (Serial.available() > 0) {
    String cmd = Serial.readStringUntil('\n');
    cmd.trim();
    cmd.toUpperCase();
    if (cmd == "PING") {
      Serial.println("PONG");
    } else if (cmd == "TEST:ON") {
      testMode = true;
      digitalWrite(LED_BUILTIN, HIGH);
      Serial.println("TEST_MODE:ON");
    } else if (cmd == "TEST:OFF") {
      testMode = false;
      digitalWrite(LED_BUILTIN, LOW);
      Serial.println("TEST_MODE:OFF");
    }
  }
}

bool isStableLow(uint8_t pin) {
  if (digitalRead(pin) != LOW) {
    return false;
  }
  delay(DEBOUNCE_MS);
  return digitalRead(pin) == LOW;
}

void loop() {
  handleSerialCommands();
  unsigned long now = millis();

  if (now - lastHeartbeatTime >= HEARTBEAT_MS) {
    lastHeartbeatTime = now;
    Serial.println("HEARTBEAT");
  }

  // First-touch priority scan across Zones 1..4
  if (now - lastHitTime >= HIT_COOLDOWN_MS) {
    for (uint8_t i = 0; i < 4; i++) {
      if (isStableLow(ZONE_PINS[i])) {
        lastHitTime = millis();
        digitalWrite(LED_BUILTIN, HIGH);
        if (testMode) {
          Serial.print("TEST:ZONE:");
        } else {
          Serial.print("ZONE:");
        }
        Serial.println(i + 1);
        delay(80);
        digitalWrite(LED_BUILTIN, testMode ? HIGH : LOW);
        return;
      }
    }
  }

  // Dedicated Finish Pad detection
  if (now - lastFinishTime >= HIT_COOLDOWN_MS && isStableLow(FINISH_PIN)) {
    lastFinishTime = millis();
    Serial.println(testMode ? "TEST:FINISH" : "FINISH");
    return;
  }

  // Optional physical Start, Pause and Reset buttons
  if (now - lastBtnTime >= 250) {
    bool sState = digitalRead(BTN_START_PIN);
    if (lastBtnStart == HIGH && sState == LOW && isStableLow(BTN_START_PIN)) {
      lastBtnTime = millis();
      Serial.println("BTN:START");
    }
    lastBtnStart = sState;

    bool pState = digitalRead(BTN_PAUSE_PIN);
    if (lastBtnPause == HIGH && pState == LOW && isStableLow(BTN_PAUSE_PIN)) {
      lastBtnTime = millis();
      Serial.println("BTN:PAUSE");
    }
    lastBtnPause = pState;

    bool rState = digitalRead(BTN_RESET_PIN);
    if (lastBtnReset == HIGH && rState == LOW && isStableLow(BTN_RESET_PIN)) {
      lastBtnTime = millis();
      Serial.println("BTN:RESET");
    }
    lastBtnReset = rState;
  }
}
