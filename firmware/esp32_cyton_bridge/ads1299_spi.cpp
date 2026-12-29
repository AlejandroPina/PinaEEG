#include "ads1299_spi.h"

void Ads1299Spi::begin() {
  pinMode(PIN_CS_ADS, OUTPUT);
  pinMode(PIN_RST, OUTPUT);
  pinMode(PIN_START, OUTPUT);
  pinMode(PIN_DRDY, INPUT);

  digitalWrite(PIN_CS_ADS, HIGH);
  digitalWrite(PIN_START, LOW);
  digitalWrite(PIN_RST, HIGH);

  SPI.begin(PIN_SCLK, PIN_MISO, PIN_MOSI, PIN_CS_ADS);
}

void Ads1299Spi::resetHardware() {
  digitalWrite(PIN_RST, HIGH);
  delayMicroseconds(10);
  digitalWrite(PIN_RST, LOW);
  delayMicroseconds(20);
  digitalWrite(PIN_RST, HIGH);
  delay(20); // Revisar tPOR/estabilización en datasheet ADS1299
}

void Ads1299Spi::sendCommand(uint8_t cmd) {
  SPI.beginTransaction(spiSettings_);
  digitalWrite(PIN_CS_ADS, LOW);
  SPI.transfer(cmd);
  digitalWrite(PIN_CS_ADS, HIGH);
  SPI.endTransaction();
  delayMicroseconds(4);
}

void Ads1299Spi::writeRegister(uint8_t reg, uint8_t val) {
  SPI.beginTransaction(spiSettings_);
  digitalWrite(PIN_CS_ADS, LOW);
  SPI.transfer(ADS_CMD_WREG | (reg & 0x1F));
  SPI.transfer(0x00);
  SPI.transfer(val);
  digitalWrite(PIN_CS_ADS, HIGH);
  SPI.endTransaction();
  delayMicroseconds(4);
}

void Ads1299Spi::configureDefault250sps() {
  resetHardware();
  sendCommand(ADS_CMD_SDATAC);
  writeRegister(ADS_REG_CONFIG1, 0x96);
  writeRegister(ADS_REG_CONFIG2, 0xC0);
  writeRegister(ADS_REG_CONFIG3, 0xEC);
  for (uint8_t ch = 0; ch < 8; ++ch) {
    writeRegister(ADS_REG_CH1SET + ch, 0x60);
  }
}

void Ads1299Spi::startStream() {
  digitalWrite(PIN_START, HIGH);
  sendCommand(ADS_CMD_START);
  sendCommand(ADS_CMD_RDATAC);
}

void Ads1299Spi::stopStream() {
  sendCommand(ADS_CMD_SDATAC);
  sendCommand(ADS_CMD_STOP);
  digitalWrite(PIN_START, LOW);
}

bool Ads1299Spi::readSample(AdsSample& out) {
  SPI.beginTransaction(spiSettings_);
  digitalWrite(PIN_CS_ADS, LOW);

  for (int i = 0; i < 3; ++i) {
    out.status[i] = SPI.transfer(0x00);
  }
  for (int i = 0; i < 24; ++i) {
    out.channels[i] = SPI.transfer(0x00);
  }

  digitalWrite(PIN_CS_ADS, HIGH);
  SPI.endTransaction();

  // Bits 7:4 del primer byte de estado en ADS1299 suelen ser 1100b (0xC0)
  out.valid_header = ((out.status[0] & 0xF0) == 0xC0);
  return true;
}
