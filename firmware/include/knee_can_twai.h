// ESP32-S3 TWAI (CAN 2.0B) port for the AK45-10 knees: 1 Mbps, extended frames, non-blocking.
// Hardware: an external 3.3 V CAN transceiver between GPIO 13 / 14 and the knee bus (part TBD, for the
// fabricator; docs/overview/SYSTEMS_SPEC.md section 16.2). Only built for the ESP32 target.
#pragma once
#include "knee_ak45.h"

class KneeCanTwai : public KneeCanPort {
public:
    bool begin();                                   // install and start the TWAI driver
    bool send(const AkCan::Frame &f) override;
    bool receive(AkCan::Frame &f) override;
    bool busOff() override;
    bool recover() override;
    bool started() const { return started_; }
private:
    bool started_ = false;
    bool recovering_ = false;
};
