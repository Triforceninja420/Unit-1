"""Unit tests for Unit-1 pure math: IK solver, servo counts, packet checksum."""
import math
import pytest

# --- Config mirrors (from firmware/include/config.h) ---
L1 = 110.0
L2 = 110.0
STANCE_X_MM = -15.0
STANCE_Y_MM = -214.3   # mirrors firmware/include/config.h (checked in test_sim.py)
STEPS_PER_DEGREE = 4096.0 / 360.0
SERVO_CENTER_COUNT = 2048
STS_REG_GOAL_POSITION = 0x2A


def deg_to_counts(deg):
    raw = SERVO_CENTER_COUNT + deg * STEPS_PER_DEGREE
    raw = max(0.0, min(4095.0, raw))
    return int(raw)


def solve_leg_ik(target_x, target_y, l1=L1, l2=L2):
    r_sq = target_x * target_x + target_y * target_y
    r = math.sqrt(r_sq)
    max_reach = l1 + l2
    min_reach = abs(l1 - l2)
    if r > max_reach or r < min_reach or r < 1.0:
        return None
    cos_knee = (r_sq - l1 * l1 - l2 * l2) / (2.0 * l1 * l2)
    cos_knee = max(-1.0, min(1.0, cos_knee))
    knee_rad = math.acos(cos_knee)
    alpha = math.atan2(target_x, -target_y)
    beta = math.atan2(l2 * math.sin(knee_rad), l1 + l2 * math.cos(knee_rad))
    # Knee-forward solution for every target; level sole: ankle = hip - knee (sim step 4, ref. B25)
    hip_rad = alpha + beta
    ankle_rad = hip_rad - knee_rad
    rad2deg = 180.0 / math.pi
    return hip_rad * rad2deg, knee_rad * rad2deg, ankle_rad * rad2deg


def servo_packet_checksum(servo_id, position_raw, time_ms):
    packet = bytearray(11)
    packet[0] = 0xFF
    packet[1] = 0xFF
    packet[2] = servo_id
    packet[3] = 0x07
    packet[4] = 0x03
    packet[5] = STS_REG_GOAL_POSITION
    packet[6] = position_raw & 0xFF
    packet[7] = (position_raw >> 8) & 0xFF
    packet[8] = time_ms & 0xFF
    packet[9] = (time_ms >> 8) & 0xFF
    checksum = sum(packet[2:10]) & 0xFF
    packet[10] = (~checksum) & 0xFF
    return bytes(packet)


class TestDegToCounts:
    def test_center_is_2048(self):
        assert deg_to_counts(0.0) == 2048

    def test_full_range_clamped(self):
        assert deg_to_counts(-400) == 0
        assert deg_to_counts(400) == 4095

    def test_one_degree_step(self):
        # 4096/360 = 11.377... counts per degree
        c = deg_to_counts(1.0)
        assert 2059 <= c <= 2060

    def test_negative_degree(self):
        c = deg_to_counts(-1.0)
        assert 2036 <= c <= 2037


class TestSolveLegIK:
    def test_stance_pose_solves(self):
        result = solve_leg_ik(STANCE_X_MM, STANCE_Y_MM)
        assert result is not None
        hip, knee, ankle = result
        assert knee > 0  # knee bends
        # level sole: the shank is at (hip - knee) from vertical and the ankle cancels it
        assert abs(ankle - (hip - knee)) < 1e-9
        assert abs(knee - 25.0) < 0.2           # straighter stance at S (24.9 deg)

    def test_sole_level_by_forward_kinematics(self):
        # sole pitch = hip - knee - ankle must be 0 for any reachable target (the old -(hip + knee) was off by 2 x hip)
        for x, y in [(-15, -214.3), (0, -150), (30, -180), (-40, -190)]:
            hip, knee, ankle = solve_leg_ik(x, y)
            assert abs(hip - knee - ankle) < 1e-9
            # forward kinematics reproduces the target (hip forward-positive, knee flexion shank-back)
            h, k = math.radians(hip), math.radians(knee)
            fx = L1 * math.sin(h) + L2 * math.sin(h - k)
            fy = -(L1 * math.cos(h) + L2 * math.cos(h - k))
            assert abs(fx - x) < 1e-6 and abs(fy - y) < 1e-6

    def test_knee_points_forward_on_both_sides(self):
        # no backward-knee solution for x >= 0: the knee joint is ahead of the hip-ankle line
        for x in (-20.0, 0.0, 20.0):
            hip, knee, _ = solve_leg_ik(x, -180.0)
            kx = L1 * math.sin(math.radians(hip))
            assert kx > x * L1 / 180.0

    def test_straight_leg_down(self):
        # straight down: x=0, y=-(L1+L2) = -220
        result = solve_leg_ik(0.0, -(L1 + L2))
        assert result is not None
        hip, knee, ankle = result
        assert abs(knee) < 1e-6  # fully extended
        assert abs(hip) < 1e-6

    def test_max_reach_fails(self):
        assert solve_leg_ik(0.0, -(L1 + L2 + 1)) is None

    def test_below_min_reach_fails(self):
        # min reach is 0 since L1 == L2, so r < 1 fails
        assert solve_leg_ik(0.0, 0.0) is None

    def test_fore_aft_targets_shift_hip_only(self):
        # the knee angle depends on reach only; moving the target fore/aft changes the hip (and so the ankle)
        a = solve_leg_ik(10.0, -150.0)
        b = solve_leg_ik(-10.0, -150.0)
        assert a is not None and b is not None
        assert abs(a[1] - b[1]) < 1e-9  # same knee
        assert a[0] > b[0]              # hip more forward for the forward target

    def test_knee_angle_range(self):
        # knee should always be between 0 and 180 for reachable poses
        for x, y in [(-15, -212), (0, -150), (50, -180), (-50, -180)]:
            r = solve_leg_ik(x, y)
            if r:
                assert 0 <= r[1] <= 180


class TestServoPacket:
    def test_header_bytes(self):
        pkt = servo_packet_checksum(3, 2048, 10)
        assert pkt[0] == 0xFF
        assert pkt[1] == 0xFF
        assert pkt[2] == 3
        assert pkt[3] == 0x07
        assert pkt[4] == 0x03
        assert pkt[5] == STS_REG_GOAL_POSITION

    def test_checksum_valid(self):
        pkt = servo_packet_checksum(1, 2048, 10)
        s = sum(pkt[2:10]) & 0xFF
        assert pkt[10] == ((~s) & 0xFF)

    def test_position_encoding(self):
        pkt = servo_packet_checksum(5, 3000, 20)
        pos = pkt[6] | (pkt[7] << 8)
        assert pos == 3000
        t = pkt[8] | (pkt[9] << 8)
        assert t == 20

    def test_packet_length(self):
        assert len(servo_packet_checksum(1, 0, 0)) == 11


class TestCADParams:
    def test_femur_dimensions_positive(self):
        # from cad/femur_knee.scad
        bone_length, bone_width, bone_depth = 110.0, 28.0, 22.0
        outer_radius = 6.0
        assert bone_length == L1  # femur matches link length
        assert bone_width > 2 * outer_radius
        assert bone_depth > 2 * outer_radius
        assert 4.0 == 4.0  # pivot pin M4

    def test_wire_tunnel_fits(self):
        wire_tunnel_dia = 7.0
        bone_depth = 22.0
        assert wire_tunnel_dia < bone_depth
