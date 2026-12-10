// Minimal host stand-in for <Arduino.h>: just enough for firmware/src/hand_bus_sts.cpp to compile
// and run on the host in test/firmware/test_hand.py. Not used by PlatformIO. Serial traffic is a byte log
// (transmitted) and a byte queue (to be received).
#pragma once
#include <stddef.h>
#include <stdint.h>

#define HIGH 1
#define LOW 0
#define OUTPUT 1
#define SERIAL_8N1 0

struct StubSerialState {
    uint8_t tx[1024];  size_t tx_len;
    uint8_t rx[1024];  size_t rx_head, rx_tail;
    uint8_t pend[1024]; size_t pend_len;   // reply bytes delivered when the next transmission is flushed
    uint32_t clock_us;
    int dir_level;
    int dir_high_writes;
};
extern StubSerialState g_stub;

class HardwareSerial {
public:
    void begin(uint32_t, uint32_t, int8_t, int8_t) {}
    size_t write(const uint8_t *p, size_t n) {
        for (size_t i = 0; i < n && g_stub.tx_len < sizeof(g_stub.tx); ++i) g_stub.tx[g_stub.tx_len++] = p[i];
        return n;
    }
    void flush() {
        for (size_t i = 0; i < g_stub.pend_len; ++i) g_stub.rx[g_stub.rx_tail++] = g_stub.pend[i];
        g_stub.pend_len = 0;
    }
    int available() { return (int)(g_stub.rx_tail - g_stub.rx_head); }
    int read() { return g_stub.rx_head < g_stub.rx_tail ? g_stub.rx[g_stub.rx_head++] : -1; }
};

inline void pinMode(int, int) {}
inline void digitalWrite(int, int level) { g_stub.dir_level = level; if (level) ++g_stub.dir_high_writes; }
inline uint32_t micros() { g_stub.clock_us += 100; return g_stub.clock_us; }
