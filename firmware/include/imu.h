// IMU interface and drivers. SYSTEMS_SPEC names no IMU model (section 11 lists "ESP32-S3 DevKitC-1 and IMU", 3.3 V on
// GPIO 8 / 9, docs/electrical/pinout.md); docs/parts/BOM.md carries an Adafruit BNO085 as a STAND-IN that is NOT selected.
// So: one interface (ImuDriver), the MPU-6050 that the V0.8 balance controller already uses as the working driver, and
// a BNO08x placeholder that fails begin() until the part is selected. Pure C++, host-tested in test/firmware/test_imu.py.
#pragma once
#include <stddef.h>
#include <stdint.h>

struct ImuSample {
    float accel_g[3];        // x, y, z in g
    float gyro_dps[3];       // x, y, z in deg/s
    float temp_c;
    bool  has_quat;          // orientation from the sensor itself (BNO08x class); the MPU-6050 has none
    float quat[4];           // w, x, y, z
};

// I2C bus abstraction (the Arduino Wire adapter is written at bring-up: docs/build/BRINGUP_GUIDE.md step 5).
class I2cBus {
public:
    virtual ~I2cBus() {}
    virtual bool write(uint8_t addr, const uint8_t *data, size_t n) = 0;
    // write `nw` bytes (a register address) without a stop, then read `nr` bytes
    virtual bool writeRead(uint8_t addr, const uint8_t *w, size_t nw, uint8_t *r, size_t nr) = 0;
};

class ImuDriver {
public:
    virtual ~ImuDriver() {}
    virtual const char *name() const = 0;
    virtual bool begin() = 0;                       // false = absent, wrong chip or not implemented
    virtual bool read(ImuSample &out) = 0;          // false = bus error; out is untouched
};
