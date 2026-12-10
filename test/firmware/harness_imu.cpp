// C ABI over imu.h / imu_mpu6050.h with a fake I2C device for test/firmware/test_imu.py.
#include "imu_mpu6050.h"
#include <string.h>

extern "C" {

// ---- IMU with a fake I2C device ----
struct FakeBus : I2cBus {
    uint8_t who; bool fail; uint8_t regs[256]; int writes; uint8_t last_cfg[2];
    uint8_t burst[14];
    FakeBus() : who(0x68), fail(false), writes(0) { memset(regs, 0, sizeof regs); memset(burst, 0, sizeof burst); last_cfg[0] = last_cfg[1] = 0; }
    bool write(uint8_t, const uint8_t *d, size_t n) override {
        if (fail || n != 2) return false;
        regs[d[0]] = d[1]; writes++;
        return true;
    }
    bool writeRead(uint8_t, const uint8_t *w, size_t nw, uint8_t *r, size_t nr) override {
        if (fail || nw != 1) return false;
        if (w[0] == Mpu6050Reg::WHO_AM_I && nr == 1) { r[0] = who; return true; }
        if (w[0] == Mpu6050Reg::ACCEL_XOUT_H && nr == 14) { memcpy(r, burst, 14); return true; }
        return false;
    }
};
static FakeBus g_bus;
void i_setup(int who, int fail, const uint8_t *burst) { g_bus.who = (uint8_t)who; g_bus.fail = fail != 0; if (burst) memcpy(g_bus.burst, burst, 14); }
int i_regs(int reg) { return g_bus.regs[reg & 0xFF]; }
int i_writes() { return g_bus.writes; }
int i_mpu_begin() { Mpu6050 m(g_bus); return m.begin(); }
int i_mpu_read_without_begin() { Mpu6050 m(g_bus); ImuSample s; return m.read(s); }
int i_mpu_read(float *o) {   // begin + read: accel[3], gyro[3], temp, has_quat
    Mpu6050 m(g_bus); ImuSample s;
    if (!m.begin() || !m.read(s)) return 0;
    for (int i = 0; i < 3; i++) { o[i] = s.accel_g[i]; o[3 + i] = s.gyro_dps[i]; }
    o[6] = s.temp_c; o[7] = s.has_quat ? 1.0f : 0.0f;
    return 1;
}
int i_bno_begin() { Bno08xUnselected b; ImuSample s; return b.begin() || b.read(s); }


}  // extern "C"
