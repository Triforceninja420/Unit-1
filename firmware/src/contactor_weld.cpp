#include "contactor_weld.h"

namespace ContactorWeld {

void Monitor::reset() {
    for (int i = 0; i < CONTACTOR_COUNT; i++) {
        since_ms_[i] = 0;
        timing_[i] = false;
    }
    out_ = Outputs{{false, false}, {false, false}, {false, false}, false};
}

void Monitor::update(uint32_t now_ms, const Inputs &in) {
    out_.log_event = false;
    for (int i = 0; i < CONTACTOR_COUNT; i++) {
        const bool suspect = !in.commanded_closed && in.aux_closed[i] && !in.aux_fault[i];
        if (suspect) {
            if (!timing_[i]) { timing_[i] = true; since_ms_[i] = now_ms; }
            out_.welded_now[i] = (uint32_t)(now_ms - since_ms_[i]) >= WELD_QUALIFY_MS;
        } else {
            timing_[i] = false;
            out_.welded_now[i] = false;
        }
        out_.aux_fault[i] = in.aux_fault[i];
        if (out_.welded_now[i] && !out_.welded_logged[i]) {
            out_.welded_logged[i] = true;
            out_.log_event = true;
        }
    }
}

void Monitor::clearLog() {
    for (int i = 0; i < CONTACTOR_COUNT; i++) out_.welded_logged[i] = false;
}

}  // namespace ContactorWeld
