// MPU-6050 driver (the IMU of the V0.8 balance controller, src/balance_controller.cpp). Register map and scale factors
// are the InvenSense MPU-6000/6050 register map and datasheet values: WHO_AM_I 0x75 = 0x68, PWR_MGMT_1 0x6B,
// GYRO_CONFIG 0x1B, ACCEL_CONFIG 0x1C, data burst from 0x3B (accel xyz, temperature, gyro xyz, big endian),
// temperature = raw / 340 + 36.53 deg C. The full-scale ranges are the ones the V0.8 balance controller already sets
// (src/balance_controller.cpp writes 0x08 to both config registers): +-500 deg/s = 65.5 LSB/(deg/s) and +-4 g =
// 8192 LSB/g. [doc: InvenSense register map, not re-fetched on 2026-12-10; step 5 of docs/build/BRINGUP_GUIDE.md reads
// WHO_AM_I and the gravity vector on the real part before the driver is trusted.]
#pragma once
#include "imu.h"

namespace Mpu6050Reg {
constexpr uint8_t ADDR_AD0_LOW = 0x68, ADDR_AD0_HIGH = 0x69;
constexpr uint8_t WHO_AM_I = 0x75, WHO_AM_I_VALUE = 0x68;
constexpr uint8_t PWR_MGMT_1 = 0x6B, GYRO_CONFIG = 0x1B, ACCEL_CONFIG = 0x1C, ACCEL_XOUT_H = 0x3B;
constexpr uint8_t GYRO_FS_500DPS = 0x08, ACCEL_FS_4G = 0x08;     // FS_SEL / AFS_SEL = 1 in bits 4:3
constexpr float   ACCEL_LSB_PER_G = 8192.0f, GYRO_LSB_PER_DPS = 65.5f;
}

// Decode the 14-byte burst read from ACCEL_XOUT_H.
inline void mpu6050Decode(const uint8_t *b, ImuSample &o) {
    auto s16 = [](const uint8_t *p) { return (int16_t)(uint16_t)((uint16_t)p[0] << 8 | p[1]); };
    for (int i = 0; i < 3; i++) o.accel_g[i] = s16(b + 2 * i) / Mpu6050Reg::ACCEL_LSB_PER_G;
    o.temp_c = s16(b + 6) / 340.0f + 36.53f;
    for (int i = 0; i < 3; i++) o.gyro_dps[i] = s16(b + 8 + 2 * i) / Mpu6050Reg::GYRO_LSB_PER_DPS;
    o.has_quat = false;
    o.quat[0] = 1.0f; o.quat[1] = o.quat[2] = o.quat[3] = 0.0f;
}

class Mpu6050 : public ImuDriver {
public:
    explicit Mpu6050(I2cBus &bus, uint8_t addr = Mpu6050Reg::ADDR_AD0_LOW) : bus_(bus), addr_(addr), ok_(false) {}
    const char *name() const override { return "MPU-6050"; }
    bool begin() override {
        const uint8_t who = Mpu6050Reg::WHO_AM_I;
        uint8_t id = 0;
        ok_ = false;
        if (!bus_.writeRead(addr_, &who, 1, &id, 1) || id != Mpu6050Reg::WHO_AM_I_VALUE) return false;
        const uint8_t wake[2] = {Mpu6050Reg::PWR_MGMT_1, 0x00};     // leave sleep, internal 8 MHz clock
        const uint8_t gyro[2] = {Mpu6050Reg::GYRO_CONFIG, Mpu6050Reg::GYRO_FS_500DPS};
        const uint8_t accel[2] = {Mpu6050Reg::ACCEL_CONFIG, Mpu6050Reg::ACCEL_FS_4G};
        ok_ = bus_.write(addr_, wake, 2) && bus_.write(addr_, gyro, 2) && bus_.write(addr_, accel, 2);
        return ok_;
    }
    bool read(ImuSample &out) override {
        if (!ok_) return false;
        const uint8_t reg = Mpu6050Reg::ACCEL_XOUT_H;
        uint8_t b[14];
        if (!bus_.writeRead(addr_, &reg, 1, b, 14)) return false;
        mpu6050Decode(b, out);
        return true;
    }
private:
    I2cBus &bus_;
    uint8_t addr_;
    bool ok_;
};

// BNO08x placeholder: the part is not selected (BOM stand-in BNO085). begin() fails so nothing can silently run on an
// unwritten driver; the SHTP protocol layer is TBD until the part and its mounting are chosen.
class Bno08xUnselected : public ImuDriver {
public:
    const char *name() const override { return "BNO08x (TBD, not selected)"; }
    bool begin() override { return false; }
    bool read(ImuSample &) override { return false; }
};
