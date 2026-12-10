// HandBus on an STS half-duplex serial bus (Arduino HardwareSerial): STS bus B, Serial2 on
// GPIO 4 / 6 / 7 (docs/electrical/pinout.md). Blocking reads with a short timeout.
#pragma once
#include <Arduino.h>
#include "hand.h"

class HandBusSts : public HandBus {
public:
    HandBusSts(HardwareSerial &port, int8_t dir_pin) : port_(port), dir_pin_(dir_pin) {}
    void begin(uint32_t baud, int8_t rx_pin, int8_t tx_pin);   // opens the port and parks DIR in receive
    bool writeGoals(const uint8_t *ids, const uint16_t *counts, uint8_t count,
                    uint16_t speed_units, uint8_t acceleration) override;
    bool writeTorqueLimit(uint8_t id, uint16_t permille) override;
    bool writeTorqueEnable(uint8_t id, bool on) override;
    bool readFeedback(uint8_t id, bool want_current, HandJointFeedback &fb) override;

private:
    void   transmit(const uint8_t *frame, size_t len);
    size_t receive(uint8_t *buf, size_t cap, size_t want, uint32_t timeout_us);
    bool   read(uint8_t id, uint8_t addr, uint8_t n, uint8_t *out);
    HardwareSerial &port_;
    int8_t dir_pin_;
};
