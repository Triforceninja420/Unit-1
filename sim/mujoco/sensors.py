"""Sensor and bus timing model for the Unit-1 controller (sim). Every number has a source or is marked ESTIMATE.

Controller loop: 100 Hz (firmware/include/config.h LOOP_PERIOD_MS = 10). At each tick the controller sees:

IMU, BNO085 game rotation vector (Craig-decided IMU, docs/overview/SYSTEMS_SPEC.md switch note), configured at 200 Hz:
  * typical latency 3.7 ms at 200 Hz (6.6 ms at 100 Hz): CEVA BNO08X datasheet 1000-3927 v1.17, section 6.8, Figure 6-15
    (https://www.ceva-ip.com/wp-content/uploads/BNO080_085-Datasheet.pdf); max game-RV rate 400 Hz (Figure 6-16)
  * a new sample every 5 ms (zero-order hold), so the age at the tick is 3.7 to 8.7 ms
  * gyro (calibrated gyroscope report) on the same timing: ESTIMATE (the datasheet table lists rotation vectors only)
  * orientation: 0.05 deg RMS white per sample on roll / pitch plus a fixed tilt bias of 1.5 deg (the datasheet's game
    rotation vector static non-heading error, Figure 6-14; the per-sample noise is an ESTIMATE, not published)
  * gyro: 0.005 rad/s (0.29 deg/s) RMS white per sample plus a 0.01 rad/s constant bias after the BNO08X's own ZRO
    calibration: ESTIMATE (the datasheet gives only a 3.1 deg/s "dynamic accuracy" and no noise density; typical MEMS
    gyros are 0.1-0.3 deg/s RMS at this bandwidth). Sensitivity at 0.02 rad/s is reported in the step-2 results.
  * the step-2 controller uses the IMU only for its gyro; tilt comes from leg kinematics + gyro (TiltEstimator)

Joint encoders, 4096 counts / rev on every servo (docs/electrical/pinout.md protocol locks for STS; ROBOTIS e-Manual X-series and
MX(2.0) Present Position resolution), read once per tick by SYNC READ at 1 Mbps (docs/electrical/pinout.md), 10 bits per byte:
  * Dynamixel line, 14 servos (docs/electrical/pinout.md totals), Protocol 2.0 Sync Read of Present Position (4 bytes):
    instruction 14 + N bytes, one 15-byte status packet per servo. With Return Delay Time 0 that is 2.4 ms for the last
    servo; with the factory default (250 x 2 us = 500 us per servo, ROBOTIS e-Manual X-series item 9) it is 9.4 ms.
    The model uses Return Delay Time 0 (a firmware setting, see README); ages: first servo ~0.3 ms, last 2.4 ms -> 1.4 ms mean
  * STS leg bus A, 14 servos (4 ankles + 10 toes): Feetech sync read, ~8 + N byte request, 8 + 2 byte reply per servo,
    response delay 0: ~1.3 ms for the last servo -> 0.8 ms mean age (ESTIMATE of the Feetech packet sizes)
  * arms / head on STS B are read the same way (B is 45 servos after the thumb-opposition change, docs/electrical/pinout.md): ESTIMATE 2 ms mean age

Command path: targets reach the servos after read + compute + write. Dynamixel SYNC WRITE of Goal Position for 14
servos ~ 0.9 ms; STS A SYNC WRITE 1.1 ms (docs/electrical/pinout.md); compute 1 ms ESTIMATE. Command delay after the tick:
2.4 + 1.3 (both reads, sequential on one core: ESTIMATE) + 1 + 1.1 = 5.8 ms -> 6 ms (rounded to the 1 ms physics step).

Servo internal position loops run inside the servos on their own encoders (no bus delay) - harness.servo_tau.
"""
import collections
import math

import mujoco
import numpy as np

LOOP_S = 0.010
IMU_PERIOD_S = 0.005
IMU_LAT_S = 0.0037
ENC_AGE_S = {"dxl": 0.0014, "sts_a": 0.0008, "sts_b": 0.002}
CMD_DELAY_S = 0.006
COUNTS = 4096
IMU_NOISE_DEG = 0.05
GYRO_NOISE = 0.005
GYRO_BIAS = 0.01                # rad/s, both tilt axes, ESTIMATE
IMU_BIAS_DEG = (1.5, 1.5)       # (roll, pitch): datasheet static non-heading error, worst case on both axes


def bus_of(servo, joint):
    if servo.startswith(("XM", "XH", "MX")):
        return "dxl"
    if joint[:2] in ("L_", "R_") and ("ankle" in joint or "toe" in joint):
        return "sts_a"
    return "sts_b"


class Sensors:
    """Keeps a short history of the true state (one entry per physics step) and returns what the controller would
    read at the current tick: delayed, quantized joint angles and a delayed, noisy IMU orientation + gyro."""

    def __init__(self, robot, seed=0, realistic=True, bias_deg=IMU_BIAS_DEG):
        self.r = robot
        self.realistic = realistic
        self.rng = np.random.default_rng(seed)
        self.hist = collections.deque(maxlen=64)
        dt = robot.m.opt.timestep
        self.dt = dt
        self.enc_lag = np.array([int(round(ENC_AGE_S[bus_of(a["servo"], a["joint"])] / dt)) for a in robot.acts])
        self.cmd_lag = int(round(CMD_DELAY_S / dt))
        self.bias = np.radians(bias_deg)
        self.imu_val = None
        self.imu_next = 0.0

    def record(self):
        d = self.r.d
        R = d.xmat[1].reshape(3, 3).copy()
        w = d.qvel[3:6].copy()                       # body-frame angular velocity (MuJoCo free joint)
        self.hist.append((d.time, self.r.encoder_pos(), R, w))

    def _at(self, lag_steps):
        lag = min(int(lag_steps), len(self.hist) - 1)
        return self.hist[-1 - lag]

    def joints(self):
        if not self.realistic:
            return self.r.d.qpos[self.r.qadr].copy()
        n = len(self.r.names)
        q = np.array([self._at(self.enc_lag[i])[1][i] for i in range(n)])
        res = 2 * math.pi / COUNTS / self.r.enc_ratio      # geared ankle: the encoder turns ratio x per output turn
        return np.round(q / res) * res

    def imu(self):
        """(R_meas 3x3 world-from-pelvis, gyro body rad/s). Sampled at 200 Hz, delivered 3.7 ms later, held."""
        if not self.realistic:
            d = self.r.d
            return d.xmat[1].reshape(3, 3).copy(), d.qvel[3:6].copy()
        t = self.r.d.time
        # newest sample whose delivery time (sample + latency) has passed
        while self.imu_next + IMU_LAT_S <= t + 1e-9:
            lag = int(round((t - self.imu_next) / self.dt))
            _, _, R, w = self._at(lag)
            e = self.rng.normal(0, math.radians(IMU_NOISE_DEG), 2) + self.bias
            Rn = R @ _rx(e[0]) @ _ry(e[1])
            wn = w + self.rng.normal(0, GYRO_NOISE, 3) + np.array([GYRO_BIAS, GYRO_BIAS, 0.0])
            self.imu_val = (Rn, wn)
            self.imu_next += IMU_PERIOD_S
        if self.imu_val is None:
            _, _, R, w = self._at(0)
            self.imu_val = (R, w)
        return self.imu_val


def _rx(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])


def _ry(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])


def estimate_com(robot, q_meas, R_imu, support, w_left):
    """CoM (world xy) from encoders + IMU only: pose the kinematic copy with the measured joints and IMU orientation,
    then place it so the loaded foot (or the load-weighted mid-point of both) sits at its commanded floor position.
    support = {side: planned foot position (3,)}. Returns (com_xy, foot_xy_in_kin {side: (3,)} relative positions)."""
    k = robot.k
    k.qpos[:3] = 0.0
    k.qpos[3:7] = _quat(R_imu)
    k.qpos[robot.qadr] = q_meas
    mujoco.mj_kinematics(robot.m, k)
    mujoco.mj_comPos(robot.m, k)
    fk = {s: k.xpos[robot.body(f"{s}_foot")].copy() for s in ("L", "R")}
    w = {"L": w_left, "R": 1.0 - w_left}
    anchor_world = sum(w[s] * support[s] for s in ("L", "R"))
    anchor_kin = sum(w[s] * fk[s] for s in ("L", "R"))
    com = k.subtree_com[1].copy() - anchor_kin + anchor_world
    return com, fk


def _quat(R):
    q = np.zeros(4)
    mujoco.mju_mat2Quat(q, np.asarray(R, float).reshape(9))
    return q


class TiltEstimator:
    """Pelvis roll / pitch from leg kinematics + gyro (complementary filter), used instead of the BNO085 tilt.

    Low frequency: with the loaded foot flat on the floor, the pelvis orientation follows from the encoders alone
    (foot assumed level at its planned yaw). High frequency: integrated gyro rate. Time constant TAU_C.
    Why: the BNO085 game rotation vector has a 1.5 deg static / 2.5 deg dynamic non-heading error (CEVA datasheet
    Figure 6-14), and per-sample orientation noise drove the ankle torque (step 2 finding); the encoders do not drift
    and the gyro is clean at high frequency. When the foot itself tips (heel or toe off the floor), the kinematic tilt is
    wrong by the foot's tilt; the gyro carries the estimate over that (it is short)."""
    TAU_C = 0.3

    def __init__(self, robot, tau_c=None):
        self.r = robot
        self.tau_c = tau_c or self.TAU_C
        self.ang = None          # (roll, pitch)

    def kin_tilt(self, q_meas, stance, foot_yaw):
        k = self.r.k
        k.qpos[:3] = 0.0
        k.qpos[3:7] = (1, 0, 0, 0)
        k.qpos[self.r.qadr] = q_meas
        mujoco.mj_kinematics(self.r.m, k)
        Rf = k.xmat[self.r.body(f"{stance}_foot")].reshape(3, 3)
        c, s = math.cos(foot_yaw), math.sin(foot_yaw)
        Rz = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.0]])
        Rp = Rz @ Rf.T
        roll = math.atan2(Rp[2, 1], Rp[2, 2])
        pitch = math.atan2(-Rp[2, 0], math.hypot(Rp[2, 1], Rp[2, 2]))
        return np.array([roll, pitch])

    def update(self, q_meas, gyro, stance, foot_yaw, yaw, dt):
        a_k = self.kin_tilt(q_meas, stance, foot_yaw)
        if self.ang is None:
            self.ang = a_k.copy()
        self.ang = self.ang + np.array([gyro[0], gyro[1]]) * dt
        self.ang += (dt / (self.tau_c + dt)) * (a_k - self.ang)
        roll, pitch = self.ang
        c, s = math.cos(yaw), math.sin(yaw)
        Rz = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.0]])
        return Rz @ _ry(pitch) @ _rx(roll)
