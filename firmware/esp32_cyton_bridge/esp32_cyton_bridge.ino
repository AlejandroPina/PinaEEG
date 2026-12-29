#include <WiFi.h>
#include <WiFiUdp.h>
#include <BluetoothSerial.h>
#include <Preferences.h>
#include "config.h"
#include "ads1299_spi.h"

Preferences prefs;
BluetoothSerial serialBt;
WiFiUDP udp;
Ads1299Spi ads;

String wifiSsid = "";
String wifiPass = "";
String hostIp   = "192.168.1.10";
int    hostPort = 12345;
int    opMode   = MODE_USB;

volatile bool drdyFlag = false;
bool streamingActive = false;
bool btStarted       = false;
uint8_t sampleCounter  = 0;
uint8_t packetBuffer[CYTON_PACKET_SIZE];

void IRAM_ATTR onDrdyFalling() {
  drdyFlag = true;
}

void loadConfig() {
  prefs.begin(NVS_NS, true);
  wifiSsid = prefs.getString(NVS_KEY_SSID, "");
  wifiPass = prefs.getString(NVS_KEY_PASS, "");
  hostIp   = prefs.getString(NVS_KEY_IP, "192.168.1.10");
  hostPort = prefs.getInt(NVS_KEY_PORT, 12345);
  opMode   = prefs.getInt(NVS_KEY_MODE, MODE_USB);
  prefs.end();
}

void saveWifiConfig(const String& ssid, const String& pass) {
  prefs.begin(NVS_NS, false);
  prefs.putString(NVS_KEY_SSID, ssid);
  prefs.putString(NVS_KEY_PASS, pass);
  prefs.end();
  wifiSsid = ssid;
  wifiPass = pass;
}

void saveHostIp(const String& ip) {
  prefs.begin(NVS_NS, false);
  prefs.putString(NVS_KEY_IP, ip);
  prefs.end();
  hostIp = ip;
}

void saveMode(int mode) {
  prefs.begin(NVS_NS, false);
  prefs.putInt(NVS_KEY_MODE, mode);
  prefs.end();
  opMode = mode;
}

void teardownTransports() {
  if (btStarted) {
    serialBt.end();
    btStarted = false;
  }
  WiFi.disconnect(true);
  WiFi.mode(WIFI_OFF);
}

void applyTransportMode() {
  teardownTransports();

  if (opMode == MODE_WIFI) {
    if (wifiSsid.length() == 0) {
      LOG_INFO(opMode, streamingActive, "[WARN] SSID vacio; fallback a USB");
      opMode = MODE_USB;
      return;
    }
    WiFi.mode(WIFI_STA);
    WiFi.begin(wifiSsid.c_str(), wifiPass.c_str());
    unsigned long startMs = millis();
    while (WiFi.status() != WL_CONNECTED && (millis() - startMs) < 10000) {
      delay(250);
    }
    if (WiFi.status() != WL_CONNECTED) {
      LOG_INFO(opMode, streamingActive, "[WARN] Fallo WiFi; fallback a USB");
      WiFi.disconnect(true);
      WiFi.mode(WIFI_OFF);
      opMode = MODE_USB;
    }
  } else if (opMode == MODE_BT) {
    btStarted = serialBt.begin("PinaEEG-Bridge");
    if (!btStarted) {
      LOG_INFO(opMode, streamingActive, "[WARN] Fallo BT; fallback a USB");
      opMode = MODE_USB;
    }
  }
}

void sendPacket(const uint8_t* data, size_t len) {
  switch (opMode) {
    case MODE_USB:
      Serial.write(data, len);
      break;
    case MODE_WIFI:
      if (WiFi.status() == WL_CONNECTED) {
        udp.beginPacket(hostIp.c_str(), hostPort);
        udp.write(data, len);
        udp.endPacket();
      }
      break;
    case MODE_BT:
      if (btStarted && serialBt.hasClient()) {
        serialBt.write(data, len);
      }
      break;
  }
}

void handleCommand(String rawLine) {
  rawLine.replace("\r", "");
  rawLine.trim();
  if (rawLine.length() == 0) return;

  int firstSpace = rawLine.indexOf(' ');
  String verb = (firstSpace == -1) ? rawLine : rawLine.substring(0, firstSpace);
  String rest = (firstSpace == -1) ? "" : rawLine.substring(firstSpace + 1);
  verb.toUpperCase();
  rest.trim();

  if (verb == "START") {
    ads.startStream();
    streamingActive = true;
    LOG_INFO(opMode, streamingActive, "[CMD] STREAM ON");
  } else if (verb == "STOP") {
    streamingActive = false;
    ads.stopStream();
    LOG_INFO(opMode, streamingActive, "[CMD] STREAM OFF");
  } else if (verb == "SET_WIFI") {
    int sep = rest.indexOf(' ');
    if (sep <= 0 || sep >= (int)rest.length() - 1) {
      LOG_INFO(opMode, streamingActive, "[ERR] Uso: SET_WIFI <SSID> <PASS>");
      return;
    }
    String ssid = rest.substring(0, sep);
    String pass = rest.substring(sep + 1);
    saveWifiConfig(ssid, pass);
    LOG_INFO(opMode, streamingActive, "[CFG] WiFi guardado (preserva mayusculas/minusculas)");
  } else if (verb == "SET_IP") {
    if (rest.length() == 0) {
      LOG_INFO(opMode, streamingActive, "[ERR] Uso: SET_IP <IP>");
      return;
    }
    saveHostIp(rest);
    LOG_INFO(opMode, streamingActive, "[CFG] HOST_IP actualizada");
  } else if (verb == "MODE") {
    String m = rest;
    m.toUpperCase();
    if (m == "USB") saveMode(MODE_USB);
    else if (m == "WIFI") saveMode(MODE_WIFI);
    else if (m == "BT") saveMode(MODE_BT);
    else {
      LOG_INFO(opMode, streamingActive, "[ERR] Modo valido: USB | WIFI | BT");
      return;
    }
    streamingActive = false;
    ads.stopStream();
    applyTransportMode();
  } else if (verb == "INFO") {
    if (!streamingActive || opMode != MODE_USB) {
      Serial.printf("MODE=%d SSID=%s IP=%s PORT=%d RUN=%d\n",
                    opMode, wifiSsid.c_str(), hostIp.c_str(), hostPort, streamingActive ? 1 : 0);
    }
  }
}

void setup() {
  Serial.begin(115200);
  loadConfig();
  ads.begin();
  ads.configureDefault250sps();
  applyTransportMode();
  attachInterrupt(digitalPinToInterrupt(PIN_DRDY), onDrdyFalling, FALLING);
  LOG_INFO(opMode, streamingActive, "[READY] PinaEEG bridge inicializado");
}

void loop() {
  while (Serial.available() > 0) {
    String line = Serial.readStringUntil('\n');
    handleCommand(line);
  }

  if (streamingActive && drdyFlag) {
    noInterrupts();
    drdyFlag = false;
    interrupts();

    AdsSample sample{};
    ads.readSample(sample);

    packetBuffer[0] = 0xA0;
    packetBuffer[1] = sampleCounter++;
    memcpy(&packetBuffer[2], sample.channels, 24);
    memset(&packetBuffer[26], 0, 6);
    packetBuffer[32] = 0xC0;

    sendPacket(packetBuffer, CYTON_PACKET_SIZE);
  }
}
