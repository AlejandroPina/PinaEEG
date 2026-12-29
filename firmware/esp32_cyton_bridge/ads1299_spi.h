#pragma once
#include <Arduino.h>
#include <SPI.h>
#include "config.h"

// Comandos ADS1299
constexpr uint8_t ADS_CMD_WAKEUP  = 0x02;
constexpr uint8_t ADS_CMD_STANDBY = 0x04;
constexpr uint8_t ADS_CMD_RESET   = 0x06;
constexpr uint8_t ADS_CMD_START   = 0x08;
constexpr uint8_t ADS_CMD_STOP    = 0x0A;
constexpr uint8_t ADS_CMD_RDATAC  = 0x10;
constexpr uint8_t ADS_CMD_SDATAC  = 0x11;
constexpr uint8_t ADS_CMD_WREG    = 0x40;

// Registros ADS1299
constexpr uint8_t ADS_REG_CONFIG1 = 0x01;
constexpr uint8_t ADS_REG_CONFIG2 = 0x02;
constexpr uint8_t ADS_REG_CONFIG3 = 0x03;
constexpr uint8_t ADS_REG_CH1SET  = 0x05;

struct AdsSample {
  uint8_t status[3];
  uint8_t channels[24];
  bool valid_header;
};

class Ads1299Spi {
public:
  void begin();
  void resetHardware();
  void sendCommand(uint8_t cmd);
  void writeRegister(uint8_t reg, uint8_t val);
  void configureDefault250sps();
  void startStream();
  void stopStream();
  bool readSample(AdsSample& out);

private:
  SPISettings spiSettings_{ADS_SPI_HZ, MSBFIRST, SPI_MODE1};
};
