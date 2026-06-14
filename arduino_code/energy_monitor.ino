/*
 * Smart Home Energy Monitoring System
 * ESP32 Firmware — ACS712 Current Sensor + Wi-Fi + Serial Output
 *
 * Author  : Anupam Santra
 * GitHub  : https://github.com/Anupam-Santra
 * Platform: ESP32-DevKitC (Arduino Core)
 *
 * Hardware Connections:
 *   ACS712 OUT  → GPIO34 (ADC1_CH6)
 *   ACS712 VCC  → 3.3V
 *   ACS712 GND  → GND
 *   Potentiometer → GPIO35 (simulate load changes for Wokwi)
 *
 * Libraries Required:
 *   - WiFi.h       (built-in)
 *   - PubSubClient (install via Library Manager)
 *   - ArduinoJson  (install via Library Manager)
 *   - Preferences  (built-in ESP32 NVS)
 *
 * MQTT Topics:
 *   home/energy/node1/c1  →  { Irms, apparent_w, wh_total, voltage, pf, ts }
 */

#include <WiFi.h>
#include <PubSubClient.h>
#include <ArduinoJson.h>
#include <Preferences.h>

// ─── Wi-Fi & MQTT Configuration ────────────────────────────
const char* WIFI_SSID    = "YOUR_WIFI_SSID";
const char* WIFI_PASS    = "YOUR_WIFI_PASSWORD";
const char* MQTT_HOST    = "192.168.1.10";   // IP of your MQTT broker (Mosquitto)
const int   MQTT_PORT    = 1883;
const char* MQTT_TOPIC   = "home/energy/node1/c1";
const char* CLIENT_ID    = "esp32-energy-node1";

// ─── Pin Definitions ───────────────────────────────────────
const int ACS712_PIN     = 34;   // Analog input from ACS712
const int POT_PIN        = 35;   // Potentiometer (Wokwi load simulator)
const int LED_NORMAL     = 2;    // Onboard LED — normal
const int LED_ALERT      = 4;    // External LED — alert/overload
const int BUZZER_PIN     = 5;    // Buzzer for overload alert

// ─── Calibration Constants ─────────────────────────────────
const float V_REF        = 3.3;    // ESP32 ADC reference voltage
const float ADC_MAX      = 4095.0; // 12-bit ADC
const float V_NOM        = 230.0;  // Indian mains nominal voltage (V)
const float SENSITIVITY  = 0.066;  // ACS712-30A: 66 mV/A
const float ZERO_CURRENT = 1.65;   // Midpoint voltage at 0A (V_REF / 2)
const float OVERLOAD_A   = 10.0;   // Alert threshold (Amperes)

// ─── Sampling ──────────────────────────────────────────────
const int   SAMPLES      = 2000;    // Samples per RMS calculation
const int   SAMPLE_US    = 250;     // ~4 kHz sample rate

// ─── State ─────────────────────────────────────────────────
WiFiClient   espClient;
PubSubClient mqtt(espClient);
Preferences  prefs;

float    calOffset = 0.0;   // calibration bias offset (stored in NVS)
double   wh_total  = 0.0;   // cumulative energy (Wh)
uint64_t lastPost  = 0;
uint64_t lastBlink = 0;
bool     alertActive = false;

// ─── Function Prototypes ───────────────────────────────────
void     setupWiFi();
void     setupMQTT();
void     reconnectMQTT();
float    readIrms();
float    readVoltage();
void     publishData(float Irms, float apparentW, float voltage);
void     handleAlert(float Irms);
String   getTimestamp();

// ─────────────────────────────────────────────────────────────
void setup() {
  Serial.begin(115200);
  delay(500);

  Serial.println("\n========================================");
  Serial.println("  Smart Home Energy Monitoring System");
  Serial.println("  Author: Anupam Santra");
  Serial.println("========================================\n");

  // GPIO setup
  pinMode(LED_NORMAL, OUTPUT);
  pinMode(LED_ALERT,  OUTPUT);
  pinMode(BUZZER_PIN, OUTPUT);
  analogReadResolution(12);      // 0–4095
  analogSetAttenuation(ADC_11db); // 0–3.3V range

  // Load calibration from NVS
  prefs.begin("energy_cal", false);
  calOffset = prefs.getFloat("offset", 0.0);
  Serial.printf("Loaded cal offset: %.4f V\n", calOffset);

  setupWiFi();
  setupMQTT();

  // Startup blink
  for (int i = 0; i < 3; i++) {
    digitalWrite(LED_NORMAL, HIGH); delay(200);
    digitalWrite(LED_NORMAL, LOW);  delay(200);
  }
  Serial.println("System ready. Starting energy monitoring...\n");
}

// ─────────────────────────────────────────────────────────────
void loop() {
  // Maintain MQTT connection
  if (!mqtt.connected()) reconnectMQTT();
  mqtt.loop();

  // ── Sample ACS712 for Irms ──────────────────────────────
  float Irms     = readIrms();
  float voltage  = readVoltage();
  float apparentW = Irms * voltage;

  // ── Energy accumulation (crude — assumes 1-second intervals) ──
  wh_total += apparentW * (1.0 / 3600.0);

  // ── Alert handling ─────────────────────────────────────
  handleAlert(Irms);

  // ── Publish to MQTT every second ────────────────────────
  if (millis() - lastPost > 1000) {
    publishData(Irms, apparentW, voltage);
    lastPost = millis();
  }

  // ── Serial monitor output ───────────────────────────────
  Serial.printf("[%s] V=%.1fV  I=%.3fA  P=%.1fW  E=%.4fWh  %s\n",
    getTimestamp().c_str(),
    voltage, Irms, apparentW, wh_total,
    alertActive ? "⚠️ ALERT" : "OK"
  );

  delay(1000);
}

// ─────────────────────────────────────────────────────────────
/*
 * readIrms()
 * Samples the ACS712 output at ~4 kHz, removes DC bias,
 * and returns RMS current in Amperes.
 * In Wokwi: potentiometer on POT_PIN maps 0–3.3V → 0–15A simulation.
 */
float readIrms() {
  double sumSq = 0.0;

  for (int i = 0; i < SAMPLES; i++) {
    int   raw  = analogRead(ACS712_PIN);
    float vRaw = (raw / ADC_MAX) * V_REF;
    // Remove DC midpoint bias
    float vCentered = vRaw - ZERO_CURRENT - calOffset;
    // Convert voltage → current (ACS712 sensitivity)
    float iSample   = vCentered / SENSITIVITY;
    sumSq += (double)(iSample * iSample);
    delayMicroseconds(SAMPLE_US);
  }

  float Irms = sqrt(sumSq / SAMPLES);
  // Clamp negative noise to 0
  return max(0.0f, Irms);
}

// ─────────────────────────────────────────────────────────────
/*
 * readVoltage()
 * In a real deployment: use a voltage transformer module (ZMPT101B).
 * In Wokwi simulation: potentiometer on POT_PIN simulates load;
 * voltage is modelled as nominal ± small noise.
 */
float readVoltage() {
  // Simulate ±2% voltage variation around 230V
  float noise = ((float)random(-20, 20)) / 1000.0; // ±0.02
  return V_NOM * (1.0 + noise);
}

// ─────────────────────────────────────────────────────────────
void publishData(float Irms, float apparentW, float voltage) {
  StaticJsonDocument<256> doc;
  doc["Irms"]       = round(Irms * 1000.0) / 1000.0;
  doc["apparent_w"] = round(apparentW * 10.0) / 10.0;
  doc["voltage"]    = round(voltage * 10.0) / 10.0;
  doc["wh_total"]   = round(wh_total * 10000.0) / 10000.0;
  doc["pf"]         = 0.92;   // assumed PF (upgrade with PZEM for true PF)
  doc["alert"]      = alertActive ? "OVERLOAD" : "NORMAL";
  doc["node"]       = "node1";

  char payload[256];
  serializeJson(doc, payload);
  mqtt.publish(MQTT_TOPIC, payload, true);  // retained = true
}

// ─────────────────────────────────────────────────────────────
void handleAlert(float Irms) {
  alertActive = (Irms > OVERLOAD_A);

  if (alertActive) {
    // Pulse buzzer and alert LED
    if (millis() - lastBlink > 500) {
      digitalWrite(LED_ALERT, !digitalRead(LED_ALERT));
      digitalWrite(BUZZER_PIN, !digitalRead(BUZZER_PIN));
      lastBlink = millis();
    }
    digitalWrite(LED_NORMAL, LOW);
  } else {
    digitalWrite(LED_ALERT,  LOW);
    digitalWrite(BUZZER_PIN, LOW);
    digitalWrite(LED_NORMAL, HIGH);
  }
}

// ─────────────────────────────────────────────────────────────
void setupWiFi() {
  Serial.printf("Connecting to Wi-Fi: %s", WIFI_SSID);
  WiFi.mode(WIFI_STA);
  WiFi.begin(WIFI_SSID, WIFI_PASS);
  int attempts = 0;
  while (WiFi.status() != WL_CONNECTED && attempts < 30) {
    delay(500);
    Serial.print(".");
    attempts++;
  }
  if (WiFi.status() == WL_CONNECTED) {
    Serial.printf("\nWi-Fi connected! IP: %s\n", WiFi.localIP().toString().c_str());
  } else {
    Serial.println("\nWi-Fi failed — running in offline mode.");
  }
}

// ─────────────────────────────────────────────────────────────
void setupMQTT() {
  mqtt.setServer(MQTT_HOST, MQTT_PORT);
  reconnectMQTT();
}

void reconnectMQTT() {
  int attempts = 0;
  while (!mqtt.connected() && attempts < 5) {
    Serial.printf("Connecting to MQTT broker %s...", MQTT_HOST);
    if (mqtt.connect(CLIENT_ID)) {
      Serial.println(" connected.");
    } else {
      Serial.printf(" failed (rc=%d). Retrying in 2s...\n", mqtt.state());
      delay(2000);
    }
    attempts++;
  }
}

// ─────────────────────────────────────────────────────────────
String getTimestamp() {
  unsigned long ms = millis();
  unsigned long s  = ms / 1000;
  return String(s / 3600) + "h " + String((s % 3600) / 60) + "m " + String(s % 60) + "s";
}
