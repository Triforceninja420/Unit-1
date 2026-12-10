// FR-3 Second contactor state (docs/overview/SAFETY.md section 13 and 9.3; docs/overview/SYSTEMS_SPEC.md 17.2): read the auxiliary
// contacts of both series main contactors and report a welded contact (commanded open, contact closed) to the log.
// No firmware action opens a contactor in the kill path: this class has no output to a coil. STUB: the logic only.
// The auxiliary-contact sense circuits, their pins and their polarity are TBD (fabricator; docs/electrical/pinout.md lists no
// auxiliary-contact pin), and the caller supplies them.
//
// Inputs per update: the commanded state of the contactor coils (both coils are held through the same kill-switch
// loop, so one flag serves both: true = commanded closed) and the auxiliary-contact reading of each contactor
// (true = contacts closed) plus a fault flag (broken sense wire).
// A contactor is welded when it is commanded open and its auxiliary contact still reads closed for
// WELD_QUALIFY_MS. Jade's call for Craig's review (conservative): the qualification time is 100 ms, because the
// contactor release time is not in the repo (TBD, B40 measures it); a shorter time could log a false weld while the
// contacts are still opening. A welded flag latches until clearLog(), so it cannot be missed between log reads.
// An auxiliary-contact fault is reported separately and is never counted as a weld.
#pragma once
#include <stdint.h>

namespace ContactorWeld {

constexpr uint32_t WELD_QUALIFY_MS = 100;
constexpr int      CONTACTOR_COUNT = 2;      // GV200 and the second series contactor (SYSTEMS_SPEC 17.2)

struct Inputs {
    bool commanded_closed;                    // coil loop: false = commanded open (kill switch, full-cut chain, service disconnect)
    bool aux_closed[CONTACTOR_COUNT];         // auxiliary contact of each contactor
    bool aux_fault[CONTACTOR_COUNT];          // broken sense wire
};

struct Outputs {
    bool welded_now[CONTACTOR_COUNT];         // condition holds now (qualified)
    bool welded_logged[CONTACTOR_COUNT];      // latched: a weld was seen since the last clearLog()
    bool aux_fault[CONTACTOR_COUNT];
    bool log_event;                           // true on the update where a weld is first latched (one-shot): write the log
};

class Monitor {
public:
    Monitor() { reset(); }
    void reset();
    void update(uint32_t now_ms, const Inputs &in);
    void clearLog();
    const Outputs &out() const { return out_; }

private:
    uint32_t since_ms_[CONTACTOR_COUNT];
    bool     timing_[CONTACTOR_COUNT];
    Outputs  out_;
};

}  // namespace ContactorWeld
