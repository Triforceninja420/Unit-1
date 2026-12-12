"""Hardware-in-the-loop scaffold for the Unit-1 sim (fidelity upgrade 8; Jade, 2026-12-11; docs/sim/SIM_FIDELITY_UPGRADES.md
section 8, "For the fabricator"). SCAFFOLD ONLY: nothing here opens a port, a CAN socket or a serial device.

  * make_backend("sim", robot=...)  -> SimBackend: the controller-facing interface over a MuJoCo Robot (harness.Robot)
  * make_backend("real", ...)       -> refuses unless ALL of: the environment variable UNIT1_HIL_ARM equals ARM_PHRASE, the
                                       call passes armed=True, and every driver gets a caller-supplied transport object.
                                       There is no default transport; NullTransport raises on any send.
  * drivers (frame builders + interface stubs; the transport does the I/O):
      AK45CanDriver       CubeMars AK45-10 knees, CAN, MIT-mode 8-byte command frame (16-bit position, 12-bit velocity,
                          kp, kd, torque). Ranges P/V/T/KP/KD: TBD from the CubeMars manual (for the fabricator)
      DynamixelP2Driver   XM540-W270-T (hip roll), XM430-W350-T (hip yaw): Protocol 2.0 packets (hip pitch moved to the AK45-10
                          on CAN on 2026-12-11 9:59 PM PT, Jade's delegated pick: it takes the AK45CanDriver frames like the knees)
                          (header FF FF FD 00, byte stuffing, CRC-16 poly 0x8005 as firmware/src/dxl2.cpp)
      DMJ6248PDriver      DAMIAO DM-J6248P-2EC RSU ankle pair, CAN, MIT-mode frame (same bit layout); ranges TBD from the
                          DAMIAO manual (for the fabricator)
No hardware library (python-can, dynamixel_sdk, pyserial) is imported anywhere in this file."""
import os

ARM_PHRASE = "I-have-the-robot-on-a-stand-and-the-e-stop-in-hand"


class HILDisarmed(RuntimeError):
    pass


class NullTransport:
    """Default transport: refuses every send / receive (so no driver can talk to hardware by accident)."""

    def send(self, *a, **k):
        raise HILDisarmed("NullTransport: no hardware transport configured (scaffold)")

    def recv(self, *a, **k):
        raise HILDisarmed("NullTransport: no hardware transport configured (scaffold)")


# ---------------------------------------------------------------- Dynamixel Protocol 2.0
INST_PING, INST_READ, INST_WRITE, INST_SYNC_READ, INST_SYNC_WRITE = 0x01, 0x02, 0x03, 0x82, 0x83
ADDR = dict(torque_enable=64, goal_current=102, goal_position=116, present_current=126, present_velocity=128, present_position=132)  # X / MX(2.0) tables (ROBOTIS e-Manual)


def dxl_crc(data):
    crc = 0
    for byte in data:
        crc ^= byte << 8
        for _ in range(8):
            crc = ((crc << 1) ^ 0x8005) if crc & 0x8000 else (crc << 1)
            crc &= 0xFFFF
    return crc


def dxl_stuff(params):
    out = []
    for b in params:
        out.append(b)
        if len(out) >= 3 and out[-3:] == [0xFF, 0xFF, 0xFD]:
            out.append(0xFD)
    return out


def dxl_packet(dxl_id, inst, params=()):
    p = dxl_stuff(list(params))
    n = len(p) + 3
    body = [0xFF, 0xFF, 0xFD, 0x00, dxl_id & 0xFF, n & 0xFF, n >> 8, inst] + p
    c = dxl_crc(body)
    return bytes(body + [c & 0xFF, c >> 8])


# ---------------------------------------------------------------- CAN MIT-mode frame (CubeMars AK series, DAMIAO DM-J)
def _f2u(x, lo, hi, bits):
    x = min(max(x, lo), hi)
    return int(round((x - lo) * ((1 << bits) - 1) / (hi - lo)))


def _u2f(u, lo, hi, bits):
    return u * (hi - lo) / ((1 << bits) - 1) + lo


def mit_pack(p, v, kp, kd, t, R):
    """R = dict(P=(lo, hi), V=(lo, hi), KP=(lo, hi), KD=(lo, hi), T=(lo, hi)): the motor's ranges (TBD per manual)."""
    pu, vu = _f2u(p, *R["P"], 16), _f2u(v, *R["V"], 12)
    kpu, kdu, tu = _f2u(kp, *R["KP"], 12), _f2u(kd, *R["KD"], 12), _f2u(t, *R["T"], 12)
    return bytes([pu >> 8, pu & 0xFF, vu >> 4, ((vu & 0xF) << 4) | (kpu >> 8), kpu & 0xFF, kdu >> 4, ((kdu & 0xF) << 4) | (tu >> 8), tu & 0xFF])


def mit_unpack(b, R):
    pu = b[0] << 8 | b[1]
    vu = b[2] << 4 | b[3] >> 4
    kpu = (b[3] & 0xF) << 8 | b[4]
    kdu = b[5] << 4 | b[6] >> 4
    tu = (b[6] & 0xF) << 8 | b[7]
    return (_u2f(pu, *R["P"], 16), _u2f(vu, *R["V"], 12), _u2f(kpu, *R["KP"], 12), _u2f(kdu, *R["KD"], 12), _u2f(tu, *R["T"], 12))


# ---------------------------------------------------------------- drivers (interface stubs)
class Driver:
    bus = "?"

    def __init__(self, ids, transport=None, armed=False):
        self.ids = dict(ids)
        self.transport = transport or NullTransport()
        self.armed = armed

    def _send(self, frame):
        if not self.armed:
            raise HILDisarmed(f"{type(self).__name__} is not armed")
        return self.transport.send(frame)

    def frames_torque(self, cmd):
        raise NotImplementedError

    def write(self, cmd):
        """cmd: {joint: torque_nm}. Builds frames, then sends them through the transport (armed only)."""
        if not self.armed:
            raise HILDisarmed(f"{type(self).__name__} is not armed")
        return [self._send(f) for f in self.frames_torque(cmd)]

    def read_state(self):
        raise NotImplementedError("for the fabricator: decode the reply frames of this bus (scaffold)")


class AK45CanDriver(Driver):
    bus = "CAN (CubeMars AK45-10 knees, MIT mode)"
    RANGES = None       # TBD from the CubeMars AK45-10 manual (P, V, T, KP, KD): for the fabricator

    def frames_torque(self, cmd):
        if self.RANGES is None:
            raise NotImplementedError("AK45-10 MIT ranges are TBD (CubeMars manual): for the fabricator")
        return [(self.ids[j], mit_pack(0.0, 0.0, 0.0, 0.0, t, self.RANGES)) for j, t in cmd.items()]


class DMJ6248PDriver(AK45CanDriver):
    bus = "CAN (DAMIAO DM-J6248P-2EC RSU ankle pair, MIT mode)"
    RANGES = None       # TBD from the DAMIAO manual: for the fabricator. Joint torque -> motor torques via rsu_ankle (J^-T)


class DynamixelP2Driver(Driver):
    bus = "RS-485 Dynamixel Protocol 2.0 (XM540-W270-T, XM430-W350-T hips)"
    MA_PER_NM = None    # TBD current-per-torque per model (ROBOTIS N-I curve; Goal Current unit 2.69 mA on X series): for the fabricator

    def frames_torque(self, cmd):
        if self.MA_PER_NM is None:
            raise NotImplementedError("Dynamixel torque-to-current map is TBD: for the fabricator")
        out = []
        for j, t in cmd.items():
            raw = int(round(t * self.MA_PER_NM[j] / 2.69)) & 0xFFFF
            out.append(dxl_packet(self.ids[j], INST_WRITE, [ADDR["goal_current"], 0, raw & 0xFF, raw >> 8]))
        return out


# ---------------------------------------------------------------- backends
class SimBackend:
    """Controller-facing interface over a MuJoCo Robot: the same calls a real backend will take."""
    mode = "sim"

    def __init__(self, robot):
        self.r = robot

    def read_state(self):
        r = self.r
        return dict(q=r.d.qpos[r.qadr].copy(), qd=r.d.qvel[r.vadr].copy(), t=float(r.d.time))

    def write_torque(self, tau):
        self.r.d.ctrl[:] = tau


class RealBackend:
    mode = "real"

    def __init__(self, drivers):
        self.drivers = drivers

    def read_state(self):
        return {k: d.read_state() for k, d in self.drivers.items()}

    def write_torque(self, cmd_by_bus):
        return {k: self.drivers[k].write(c) for k, c in cmd_by_bus.items()}


def make_backend(mode="sim", robot=None, armed=False, transports=None, ids=None):
    if mode == "sim":
        return SimBackend(robot)
    if mode != "real":
        raise ValueError(mode)
    if os.environ.get("UNIT1_HIL_ARM") != ARM_PHRASE or armed is not True:
        raise HILDisarmed("real HIL refused: set UNIT1_HIL_ARM to ARM_PHRASE and pass armed=True (fabricator bench only)")
    if not transports or any(transports.get(k) is None for k in ("knee", "hip", "ankle")):
        raise HILDisarmed("real HIL refused: a transport per bus (knee, hip, ankle) must be supplied by the caller")
    ids = ids or {}
    return RealBackend(dict(knee=AK45CanDriver(ids.get("knee", {}), transports["knee"], True),
                            hip=DynamixelP2Driver(ids.get("hip", {}), transports["hip"], True),
                            ankle=DMJ6248PDriver(ids.get("ankle", {}), transports["ankle"], True)))
