#pragma once
#include <Arduino.h>

enum OpMode : int {
  MODE_USB  = 0,
  MODE_WIFI = 1,
  MODE_BT   = 2
};

// Pinout base (verificar contra esquema KiCad definitivo)
constexpr int PIN_CS_ADS = 5;
constexpr int PIN_DRDY   = 16;
constexpr int PIN_RST    = 17;
constexpr int PIN_START  = 4;
constexpr int PIN_SCLK   = 18;
constexpr int PIN_MISO   = 19;
constexpr int PIN_MOSI   = 23;

// SPI ADS1299 (ajustar frecuencia tras validar integridad en banco)
constexpr uint32_t ADS_SPI_HZ = 4000000;

// Protocolo Cyton (33 bytes: 0xA0, counter, 24B EEG, 6B aux, 0xC0)
constexpr size_t CYTON_PACKET_SIZE = 33;

// NVS keys (<= 15 chars)
constexpr const char* NVS_NS       = "pina_eeg";
constexpr const char* NVS_KEY_SSID = "wifi_ssid";
constexpr const char* NVS_KEY_PASS = "wifi_pass";
constexpr const char* NVS_KEY_IP   = "host_ip";
constexpr const char* NVS_KEY_PORT = "host_port";
constexpr const char* NVS_KEY_MODE = "op_mode";

// Logging seguro: nunca mezclar texto con el stream binario USB
#define LOG_INFO(mode, streaming, msg) do { \
  if (!((streaming) && (mode) == MODE_USB)) { \
    Serial.println(msg); \
  } \
} while (0)
