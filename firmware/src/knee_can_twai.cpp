// ESP32-S3 TWAI port for the AK45-10 knee bus. See include/knee_can_twai.h.
// ESP-IDF TWAI driver (driver/twai.h, as shipped with the Arduino-ESP32 core): normal mode, 1 Mbps,
// accept-all filter (the bus carries only the two knees), zero-tick (non-blocking) send and receive.
// The CI platform (espressif32, unpinned; 9.0.0 on 2026-12-09) warns that this legacy driver is deprecated in
// favour of esp_twai.h; it still builds and runs. Port to esp_twai.h if a platform update removes it.
#if defined(ARDUINO_ARCH_ESP32)
#include <Arduino.h>
#include "driver/twai.h"
#include "knee_can_twai.h"
#include "knee_ak45_config.h"

bool KneeCanTwai::begin() {
    static_assert(KneeAk45Config::CAN_BITRATE == 1000000, "timing config below is the 1 Mbps one");
    twai_general_config_t g = TWAI_GENERAL_CONFIG_DEFAULT((gpio_num_t)KneeAk45Config::PIN_CAN_TX,
                                                          (gpio_num_t)KneeAk45Config::PIN_CAN_RX,
                                                          TWAI_MODE_NORMAL);
    g.tx_queue_len = 8;
    g.rx_queue_len = 32;
    twai_timing_config_t t = TWAI_TIMING_CONFIG_1MBITS();
    twai_filter_config_t f = TWAI_FILTER_CONFIG_ACCEPT_ALL();
    if (twai_driver_install(&g, &t, &f) != ESP_OK) return false;
    if (twai_start() != ESP_OK) {
        twai_driver_uninstall();
        return false;
    }
    started_ = true;
    return true;
}

bool KneeCanTwai::send(const AkCan::Frame &f) {
    if (!started_) return false;
    twai_message_t m = {};
    m.extd = 1;
    m.rtr = 0;
    m.identifier = f.id & 0x1FFFFFFFu;
    m.data_length_code = f.len > 8 ? 8 : f.len;
    for (int i = 0; i < m.data_length_code; i++) m.data[i] = f.data[i];
    return twai_transmit(&m, 0) == ESP_OK;
}

bool KneeCanTwai::receive(AkCan::Frame &f) {
    if (!started_) return false;
    twai_message_t m;
    if (twai_receive(&m, 0) != ESP_OK) return false;
    if (!m.extd || m.rtr) return false;          // AK V3 frames are extended data frames
    f.id = m.identifier;
    f.len = m.data_length_code > 8 ? 8 : m.data_length_code;
    for (int i = 0; i < 8; i++) f.data[i] = i < f.len ? m.data[i] : 0;
    return true;
}

bool KneeCanTwai::busOff() {
    if (!started_) return false;
    twai_status_info_t s;
    if (twai_get_status_info(&s) != ESP_OK) return false;
    if (s.state == TWAI_STATE_STOPPED && recovering_) {   // recovery finished: restart
        recovering_ = false;
        twai_start();
        return false;
    }
    return s.state == TWAI_STATE_BUS_OFF;
}

bool KneeCanTwai::recover() {
    if (!started_) return false;
    recovering_ = (twai_initiate_recovery() == ESP_OK);
    return recovering_;
}
#endif
