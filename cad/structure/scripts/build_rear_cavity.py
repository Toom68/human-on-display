#!/usr/bin/env python3
"""
W24 CAD Builder — 03_rear_cavity
Builds all rear 30 mm cavity modules:
  - motor_bracket_n20.stl
  - motor_bracket_28byj48.stl
  - motor_bracket_25mm.stl (horizontal JGA25-370, 27.5 mm tall)
  - motor_bracket_jgy370_rightangle.stl (flat right-angle worm gearmotor, <=27 mm tall)
  - motor_bracket_37mm_horiz.stl (37 mm motor recessed 6 mm into Main Board cutout)
  - electronics_tray_logic.stl (and electronics_tray.stl alias: fits 69 mm ESP32-S3 + PCA9685)
  - electronics_tray_power.stl (3x XL4015 + 3x TB6612/ULN2003 + fuse + WAGO)
  - cable_raceway_140mm.stl
Removes duplicate W6 peristaltic_pump_mount.stl (W11 04_pump_cradle.stl is authoritative).
"""
import os
import sys
sys.path.insert(0, os.path.dirname(__file__))

import manifold3d as m3d
from build_frame_and_adapter import (
    BASE, EPS, M3_CLEAR, box, cyl_x, cyl_y, cyl_z, export_checked, rrect_cs, slot_y, union_all
)

M25_PILOT = 2.2
WOOD_CLEAR = 3.6


def build_motor_n20():
    bw, bd, bt, ch = 38.0, 22.0, 3.5, 16.0
    gb_w, gb_d, wall = 12.3, 10.3, 3.5
    body = (
        m3d.Manifold.extrude(rrect_cs(bw, bd, 3.0), bt)
        + box(gb_w + 2 * wall, gb_d + 2 * wall, ch, bw / 2 - (gb_w / 2 + wall), bd / 2 - (gb_d / 2 + wall), 0)
        + box(8.5, 11.0, ch - bt, bw / 2 + gb_w / 2 + wall - 1.0, bd / 2 - 5.5, bt)
    )
    cuts = [
        box(gb_w, gb_d, ch + 2 * EPS, bw / 2 - gb_w / 2, bd / 2 - gb_d / 2, -EPS),
        box(wall + 10.0, 1.6, ch, bw / 2 + gb_w / 2 - 0.5, bd / 2 - 0.8, bt),
        cyl_y(M3_CLEAR, 14.0, bw / 2 + gb_w / 2 + wall + 3.2, bd / 2 - 7.0, bt + (ch - bt) / 2),
        slot_y(5.5, bd / 2 - 1.5, bd / 2 + 1.5, WOOD_CLEAR, bt + 2 * EPS, -EPS),
        slot_y(bw - 5.5, bd / 2 - 1.5, bd / 2 + 1.5, WOOD_CLEAR, bt + 2 * EPS, -EPS),
    ]
    return body - union_all(cuts)


def build_motor_28byj48():
    bw, bd, bt = 54.0, 42.0, 4.0
    parts = [m3d.Manifold.extrude(rrect_cs(bw, bd, 4.0), bt)]
    for dx in (-17.5, 17.5):
        parts.append(cyl_z(9.0, 3.0, bw / 2 + dx, bd / 2, bt - EPS))
    cuts = [cyl_z(12.0, bt + 2 * EPS, bw / 2, bd / 2 + 8.0, -EPS)]
    for dx in (-17.5, 17.5):
        cuts.append(cyl_z(M3_CLEAR, bt + 4.0, bw / 2 + dx, bd / 2, -EPS))
    for mx in (6.5, bw - 6.5):
        for my in (6.5, bd - 6.5):
            cuts.append(cyl_z(WOOD_CLEAR, bt + 2 * EPS, mx, my, -EPS))
    return union_all(parts) - union_all(cuts)


def build_motor_25mm():
    bl, bw, bt, motor_d, axis_z, face_t = 68.0, 44.0, 3.0, 25.4, 14.8, 4.5
    parts = [
        m3d.Manifold.extrude(rrect_cs(bl, bw, 3.0), bt),
        box(face_t, 30.0, 27.5, 0, (bw - 30.0) / 2, 0),
        box(14.0, 3.5, 12.0, face_t - 0.5, (bw - 30.0) / 2, bt),
        box(14.0, 3.5, 12.0, face_t - 0.5, (bw + 30.0) / 2 - 3.5, bt),
        box(10.0, 30.0, axis_z + 2.0, 46.0, (bw - 30.0) / 2, 0),
    ]
    cuts = [
        cyl_x(10.5, face_t + 2 * EPS, -EPS, bw / 2, axis_z),
        cyl_x(M3_CLEAR, face_t + 2 * EPS, -EPS, bw / 2 - 8.5, axis_z),
        cyl_x(M3_CLEAR, face_t + 2 * EPS, -EPS, bw / 2 + 8.5, axis_z),
        cyl_x(motor_d, 14.0, 44.0, bw / 2, axis_z),
        box(5.0, 32.0, 3.0, 48.5, (bw - 32.0) / 2, bt - 1.0),
    ]
    for mx in (10.0, bl - 8.0):
        for my in (5.0, bw - 5.0):
            cuts.append(cyl_z(WOOD_CLEAR, bt + 2 * EPS, mx, my, -EPS))
    return union_all(parts) - union_all(cuts)


def build_motor_jgy370():
    bw, bd, bt = 86.0, 52.0, 4.0
    body = m3d.Manifold.extrude(rrect_cs(bw, bd, 4.0), bt) + box(12.0, 30.0, 15.0, 58.0, bd / 2 - 15.0, 0)
    cuts = [
        cyl_z(14.0, bt + 2 * EPS, 22.0, bd / 2, -EPS),
        cyl_x(25.0, 16.0, 56.0, bd / 2, 16.5),
        box(5.0, 34.0, 3.0, 61.5, bd / 2 - 17.0, 1.5),
    ]
    for dx in (-16.5, 16.5):
        for dy in (-9.0, 9.0):
            cuts.append(cyl_z(M3_CLEAR, bt + 2 * EPS, 27.0 + dx, bd / 2 + dy, -EPS))
    for mx in (7.0, bw - 7.0):
        for my in (6.5, bd - 6.5):
            cuts.append(cyl_z(WOOD_CLEAR, bt + 2 * EPS, mx, my, -EPS))
    return body - union_all(cuts)


def build_motor_37mm_horiz():
    bl, bw, bt, motor_d, axis_z, face_t = 84.0, 56.0, 3.5, 37.5, 11.0, 5.0
    body = (
        m3d.Manifold.extrude(rrect_cs(bl, bw, 4.0), bt)
        + box(face_t, 42.0, 28.5, 0, (bw - 42.0) / 2, 0)
        + box(12.0, 42.0, 22.0, 58.0, (bw - 42.0) / 2, 0)
    )
    cuts = [
        box(bl - face_t - 10.0, 38.0, bt + 2 * EPS, face_t + 2.0, (bw - 38.0) / 2, -EPS),
        cyl_x(12.5, face_t + 2 * EPS, -EPS, bw / 2, axis_z),
        cyl_x(M3_CLEAR, face_t + 2 * EPS, -EPS, bw / 2 - 15.5, axis_z),
        cyl_x(M3_CLEAR, face_t + 2 * EPS, -EPS, bw / 2 + 15.5, axis_z),
        cyl_x(motor_d, 16.0, 56.0, bw / 2, axis_z),
    ]
    for mx in (10.0, bl - 8.0):
        for my in (5.0, bw - 5.0):
            cuts.append(cyl_z(WOOD_CLEAR, bt + 2 * EPS, mx, my, -EPS))
    return body - union_all(cuts)


def _tray_shell(tw=155.0, th=110.0, floor_t=2.5, wall_t=2.5, wall_h=16.0, usb_y=65.0):
    parts = [m3d.Manifold.extrude(rrect_cs(tw, th, 4.0), wall_h)]
    for ex in (-7.0, tw - 7.0):
        for ey in (10.0, th - 24.0):
            parts.append(m3d.Manifold.extrude(rrect_cs(14.0, 14.0, 3.0), 3.5).translate([ex, ey, 0]))
    cuts = [
        m3d.Manifold.extrude(rrect_cs(tw - 2 * wall_t, th - 2 * wall_t, 2.5), wall_h).translate([wall_t, wall_t, floor_t]),
        box(wall_t + 2 * EPS, 18.0, wall_h, -EPS, usb_y, 7.0),
        box(wall_t + 2 * EPS, 18.0, wall_h, tw - wall_t - EPS, th / 2 - 9.0, 7.0),
    ]
    for sx in (38.0, 118.0):
        cuts.append(box(20.0, wall_t + 2 * EPS, wall_h, sx - 10.0, -EPS, 7.0))
        cuts.append(box(20.0, wall_t + 2 * EPS, wall_h, sx - 10.0, th - wall_t - EPS, 7.0))
    for ex in (-3.5, tw + 3.5):
        for ey in (17.0, th - 17.0):
            cuts.append(cyl_z(WOOD_CLEAR, 5.0, ex, ey, -EPS))
    return union_all(parts) - union_all(cuts)


def build_tray_logic():
    tw, th, floor_t, wall_t = 155.0, 110.0, 2.5, 2.5
    shell = _tray_shell(tw, th, floor_t, wall_t, 16.0, usb_y=65.0)
    adds = [shell]
    # PCA9685 bosses (56 x 19 mm)
    for dx in (0.0, 56.0):
        for dy in (0.0, 19.0):
            boss = cyl_z(6.2, 5.0, 16.0 + dx, 16.0 + dy, floor_t - EPS) - cyl_z(M25_PILOT, 5.0, 16.0 + dx, 16.0 + dy, floor_t + 1.0)
            adds.append(boss)
    # ESP32-S3-DevKitC-1 rails (71 x 27 mm!)
    for ry in (0.0, 27.0):
        adds.append(box(71.0, 3.0, 4.5, 14.0, 60.0 + ry, floor_t - EPS))
    for px in (11.5, 85.5):
        adds.append(box(2.5, 11.0, 8.0, px, 68.0, floor_t - EPS))
    # Divider + tie-down bridges
    adds.append(box(2.5, th - 2 * wall_t, 8.0, 96.0, wall_t, floor_t - EPS))
    for zy in (26.0, 54.0, 82.0):
        bridge = box(36.0, 6.0, 4.5, 106.0, zy, floor_t - EPS) - box(20.0, 6.0 + 2 * EPS, 3.5, 114.0, zy - EPS, floor_t + 1.5)
        adds.append(bridge)
    return union_all(adds)


def build_tray_power():
    tw, th, floor_t, wall_t = 155.0, 110.0, 2.5, 2.5
    shell = _tray_shell(tw, th, floor_t, wall_t, 16.0, usb_y=th / 2 - 9.0)
    adds = [shell, box(2.5, th - 2 * wall_t, 8.0, 80.0, wall_t, floor_t - EPS)]
    for zy in (22.0, 52.0, 82.0):
        b1 = box(52.0, 6.0, 4.5, 16.0, zy, floor_t - EPS) - box(32.0, 6.0 + 2 * EPS, 3.5, 26.0, zy - EPS, floor_t + 1.5)
        b2 = box(46.0, 6.0, 4.5, 94.0, zy, floor_t - EPS) - box(30.0, 6.0 + 2 * EPS, 3.5, 102.0, zy - EPS, floor_t + 1.5)
        adds.extend([b1, b2])
    return union_all(adds)


def build_cable_raceway():
    rl, rw, rh, wt = 140.0, 20.0, 14.0, 2.2
    body = box(rl, rw, rh) + box(rl, 4.5, 2.0, 0, 0, rh - 2.0) + box(rl, 4.5, 2.0, 0, rw - 4.5, rh - 2.0)
    cuts = [
        box(rl + 2 * EPS, rw - 2 * wt, rh - wt - 2.0 + EPS, -EPS, wt, wt),
        box(rl + 2 * EPS, rw - 9.0, 3.0, -EPS, 4.5, rh - 2.2),
    ]
    sx = 14.0
    while sx <= rl - 10.0:
        cuts.append(box(8.0, rw + 2 * EPS, rh - wt, sx - 4.0, -EPS, wt + 2.0))
        sx += 28.0
    for mx in (20.0, rl / 2, rl - 20.0):
        cuts.append(cyl_z(WOOD_CLEAR, wt + 2 * EPS, mx, rw / 2, -EPS))
    return body - union_all(cuts)


def main():
    # Remove duplicate W6 pump mount (W11 04_pump_cradle.stl is authoritative)
    dup_pump = os.path.join(BASE, "03_rear_cavity/peristaltic_pump_mount.stl")
    if os.path.exists(dup_pump):
        os.remove(dup_pump)
        print("Removed duplicate:", dup_pump)

    export_checked(build_motor_n20(), "03_rear_cavity/motor_bracket_n20.stl")
    export_checked(build_motor_28byj48(), "03_rear_cavity/motor_bracket_28byj48.stl")
    export_checked(build_motor_25mm(), "03_rear_cavity/motor_bracket_25mm.stl")
    export_checked(build_motor_jgy370(), "03_rear_cavity/motor_bracket_jgy370_rightangle.stl")
    export_checked(build_motor_37mm_horiz(), "03_rear_cavity/motor_bracket_37mm_horiz.stl")
    logic = build_tray_logic()
    export_checked(logic, "03_rear_cavity/electronics_tray_logic.stl")
    export_checked(logic, "03_rear_cavity/electronics_tray.stl")
    export_checked(build_tray_power(), "03_rear_cavity/electronics_tray_power.stl")
    export_checked(build_cable_raceway(), "03_rear_cavity/cable_raceway_140mm.stl")


if __name__ == "__main__":
    main()
