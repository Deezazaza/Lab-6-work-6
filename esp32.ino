
#include <WiFi.h>
#include <HTTPClient.h>

const char* ssid = "KOSEN-IOT";
const char* password = "k0sen-10T";

const char* serverURL =
  "http://10.10.5.70:5000/api/esp32";

const char* apiKey = "FallGuard_2026_Local";

unsigned long lastSend = 0;
const unsigned long interval = 5000;

void setup() {
  Serial.begin(115200);
  delay(1000);

  WiFi.begin(ssid, password);

  Serial.print("Connecting to WiFi");

  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }

  Serial.println("\nWiFi Connected");
  Serial.print("ESP32 IP: ");
  Serial.println(WiFi.localIP());

  Serial.print("Gateway: ");
  Serial.println(WiFi.gatewayIP());

  Serial.print("Subnet: ");
  Serial.println(WiFi.subnetMask());
}

void loop() {
  if (WiFi.status() != WL_CONNECTED) {
    Serial.println("WiFi disconnected");
    WiFi.reconnect();
    delay(1000);
    return;
  }

  if (millis() - lastSend >= interval) {
    lastSend = millis();

    WiFiClient client;
    HTTPClient http;

    http.setConnectTimeout(5000);
    http.setTimeout(5000);

    Serial.println("\nConnecting to Flask...");

    if (http.begin(client, serverURL)) {
      http.addHeader("X-API-Key", apiKey);

      int responseCode = http.POST("");

      Serial.print("HTTP response: ");
      Serial.println(responseCode);

      if (responseCode > 0) {
        Serial.println(http.getString());
      } else {
        Serial.print("HTTP error: ");
        Serial.println(http.errorToString(responseCode));
      }

      http.end();
    } else {
      Serial.println("HTTP begin failed");
    }
  }

  delay(100);
}
