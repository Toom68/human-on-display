// ============================================================================
// HUMAN ON DISPLAY — Phase-0 A4 Study Piece (W17)
// Mini Shallow-Depth 2-Axis Pan/Tilt Eye Mechanism
// Fits 25 mm glass dome cabochon + printed iris OR 24 mm acrylic reborn eye
// Compatible with 1x Feetech FS90MG/SG90 (swap pan/tilt) OR 2x simultaneous
// ============================================================================

include <params.scad>

// 1. Hollow 25 mm Eyeball with front cabochon seat + orthogonal pivot holes + rear linkage boss
module eye_eyeball_25mm() {
    r_out = EYE_OD / 2;
    r_in  = r_out - EYE_WALL;
    difference() {
        union() {
            // Print flat on rear face (truncated back for support-free printing!)
            intersection() {
                sphere(r=r_out);
                translate([0, 0, -r_out + 3.0])
                    cylinder(r=r_out + 2, h=EYE_OD);
            }
            // Rear pushrod clevis lug (protrudes cleanly out back)
            translate([0, 0, -r_out + 3.0])
                cylinder(d=7.0, h=4.0);
        }
        // Hollow interior to keep mass < 4 g (low servo load & quietness)
        sphere(r=r_in);
        // Front flat recess to seat a 25 mm glass dome cabochon or 24 mm reborn eye
        translate([0, 0, r_out - 3.6])
            cylinder(d=CABOCHON_D - 2.2, h=5.0);
        // Left/Right horizontal tilt-axis pivot holes (M2 screw or 1.2 mm steel wire)
        rotate([0, 90, 0])
            cylinder(d=M2_CLEAR, h=EYE_OD + 4, center=true);
        // Rear pushrod attachment hole (horizontal cross-hole in clevis)
        translate([0, 0, -r_out + 5.0])
            rotate([90, 0, 0])
                cylinder(d=1.6, h=10, center=true);
    }
}

// 2. Inner Gimbal Ring (pivots on pan axis vertically; carries eyeball on tilt axis horizontally)
module eye_gimbal_ring() {
    r_id = EYE_OD/2 + GIMBAL_GAP;
    r_od = r_id + 3.2;
    ring_h = 8.0;
    difference() {
        union() {
            cylinder(r=r_od, h=ring_h);
            // Top & bottom pan-pivot trunnions (fit into housing base)
            for (ang = [90, 270]) {
                rotate([0, 0, ang])
                    translate([r_od - 1.0, 0, ring_h/2])
                        rotate([0, 90, 0])
                            cylinder(d=6.0, h=4.5);
            }
            // Side pan-horn linkage tab (1.2 mm pushrod from pan servo)
            translate([r_od - 0.5, -2.5, 1.5])
                cube([6.5, 5.0, 5.0]);
        }
        // Inner clearance bore around eyeball
        translate([0, 0, -1]) cylinder(r=r_id, h=ring_h + 2);
        // Horizontal tilt-axis pivot holes (Left/Right, X-axis)
        translate([0, 0, ring_h/2])
            rotate([0, 90, 0])
                cylinder(d=M2_TAP, h=r_od*2 + 6, center=true);
        // Vertical pan-axis pivot bores inside trunnions (Y-axis)
        translate([0, 0, ring_h/2])
            rotate([90, 0, 0])
                cylinder(d=M2_CLEAR, h=r_od*2 + 12, center=true);
        // Pushrod hole in side tab
        translate([r_od + 3.5, 0, ring_h/2])
            cylinder(d=1.6, h=10, center=true);
    }
}

// 3. Compact Shallow Eye Housing Base (48 x 48 x 24 mm)
// Includes:
//  - Front perforated flesh-anchor rim (silicone flows through holes to mechanically rivet!)
//  - Two micro-servo pockets (Pan + Tilt) for Feetech FS90MG / SG90
//  - 4 corner M3 mounting holes to bolt to A4 backing board
module eye_housing_base() {
    base_w = 52.0;
    base_h = 52.0;
    base_t = 4.0;
    cradle_h = 22.0;
    r_gimbal = EYE_OD/2 + GIMBAL_GAP + 3.2;

    difference() {
        union() {
            // Base mounting flange
            translate([-base_w/2, -base_h/2, 0])
                cube([base_w, base_h, base_t]);
            // Two opposing vertical cradle uprights (hold gimbal pan-trunnions along Y)
            for (sy = [-1, 1]) {
                translate([-5.0, sy*(r_gimbal + 4.2) - 3.0, 0])
                    cube([10.0, 6.0, cradle_h]);
            }
            // Perforated front flesh/eyelid anchor ring (1.5 mm rivet holes around perimeter)
            translate([0, 0, 0])
                cylinder(d=44.0, h=base_t + 2.5);
            // Servo 1 mount bracket (Pan — left side, flat/low-profile)
            translate([-base_w/2 - 15.0, -SERVO_L/2 - 5.0, 0])
                cube([16.0, SERVO_L + 10.0, 14.0]);
            // Servo 2 mount bracket (Tilt — bottom side, optional 2nd servo)
            translate([-SERVO_L/2 - 5.0, -base_h/2 - 15.0, 0])
                cube([SERVO_L + 10.0, 16.0, 14.0]);
        }
        // Central clearance cutout for eyeball + rear pushrod travel
        translate([0, 0, -1]) cylinder(d=33.0, h=base_t + 6);
        // Pan-axis M2 pivot holes in cradle uprights
        translate([0, 0, cradle_h - 5.0])
            rotate([90, 0, 0])
                cylinder(d=M2_TAP, h=base_h + 10, center=true);
        // 12x 2.0 mm silicone flesh mechanical rivet holes around anchor ring
        for (i = [0:11]) {
            ang = i * 30;
            translate([19.0*cos(ang), 19.0*sin(ang), -1])
                cylinder(d=2.0, h=base_t + 5);
        }
        // Servo 1 pocket (Pan)
        translate([-base_w/2 - 15.0 + 1.5, -SERVO_L/2, -1])
            cube([SERVO_W, SERVO_L, 18.0]);
        for (sy = [-SERVO_EAR_CC/2, SERVO_EAR_CC/2])
            translate([-base_w/2 - 15.0 + 1.5 + SERVO_W/2, sy, -1])
                cylinder(d=M2_TAP, h=18.0);
        // Servo 2 pocket (Tilt)
        translate([-SERVO_L/2, -base_h/2 - 15.0 + 1.5, -1])
            cube([SERVO_L, SERVO_W, 18.0]);
        for (sx = [-SERVO_EAR_CC/2, SERVO_EAR_CC/2])
            translate([sx, -base_h/2 - 15.0 + 1.5 + SERVO_W/2, -1])
                cylinder(d=M2_TAP, h=18.0);
        // 4 corner M3 board-mounting holes
        for (sx = [-1, 1], sy = [-1, 1])
            translate([sx*(base_w/2 - 4.5), sy*(base_h/2 - 4.5), -1])
                cylinder(d=M3_CLEAR, h=base_t + 4);
    }
}

PART = "ALL_PREVIEW";

if (PART == "EYEBALL") eye_eyeball_25mm();
else if (PART == "GIMBAL") eye_gimbal_ring();
else if (PART == "HOUSING") eye_housing_base();
else {
    color("darkslategray") eye_housing_base();
    translate([0, 0, 13]) color("silver") eye_gimbal_ring();
    translate([0, 0, 17]) color("ivory") eye_eyeball_25mm();
}
