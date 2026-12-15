// ============================================================================
// HUMAN ON DISPLAY — W15 HEART RIBCAGE + TAKEOVER CLAMP
// Multi-Pose Assembly & Visualization Model
//
// Usage:
//   openscad -D SERVO_DEG=0    -o renders/pose_rest.png      scad/ribcage_assembly.scad
//   openscad -D SERVO_DEG=38.5 -o renders/pose_tightened.png scad/ribcage_assembly.scad
//   openscad -D SERVO_DEG=55.0 -o renders/pose_clamped.png   scad/ribcage_assembly.scad
// ============================================================================

include <ribcage_params.scad>
use <ribcage_parts.scad>

SERVO_DEG      = 0.0;   // 0 = REST, 38.5 = TIGHTENED (Stage 1), 55.0 = CLAMPED (Stage 2)
SHOW_HEART     = true;
SHOW_BOARD     = true;
SHOW_RATCHET   = true;
SHOW_REAR_MECH = true;

// --- Reference Half-Relief Anatomical Silicone Heart (visual envelope only) ---
// ~130 mm tall, ~92 mm wide, protrudes ~40 mm in +Z, apex down-left
module heart_reference() {
    color([0.62, 0.14, 0.16, 0.88])
    intersection() {
        union() {
            // Main ventricular body (tilted ovoid, apex down-left)
            rotate([0, 0, HEART_TILT_DEG])
                scale([42.0, 62.0, 38.5])
                    sphere(r = 1.0, $fn = 48);
            // Upper-left atrial bulge
            translate([-14, 34, 4])
                scale([24.0, 26.0, 28.0])
                    sphere(r = 1.0, $fn = 36);
            // Upper-right aortic arch stub
            translate([12, 46, 2])
                rotate([0, 15, -20])
                    cylinder(d1 = 20, d2 = 14, h = 24, $fn = 24);
            // Lower-left apex lobe
            translate([-16, -44, 0])
                scale([18.0, 22.0, 22.0])
                    sphere(r = 1.0, $fn = 32);
        }
        // Clip to half-relief (+Z >= 0)
        translate([0, 0, 50]) cube([200, 200, 100], center = true);
    }
}

// --- Reference 6 mm MDF Main Board Cutaway (with crank-tail pass-through slot) ---
module main_board_reference() {
    color([0.22, 0.20, 0.18, 0.45])
    difference() {
        translate([10, -5, -MAIN_BOARD_T/2])
            cube([240, 200, MAIN_BOARD_T], center = true);
        // Vertical slot at Left Spine Rail for the 4 rib crank tails
        translate([LEFT_RAIL_X, 7.0, -MAIN_BOARD_T/2])
            cube([16.0, 106.0, MAIN_BOARD_T + 2.0], center = true);
        // Small 4mm pass-through hole for Bowden tendon
        translate([LEFT_RAIL_X + 18.0, 32.0, -MAIN_BOARD_T/2])
            cylinder(d = 4.0, h = MAIN_BOARD_T + 2.0, center = true, $fn = 16);
    }
}

// --- Reference Ghost: Ratchet/Escapement Interface Keep-Out at (280,310) -> local (+90,-70) ---
module ratchet_keepout_ghost() {
    color([0.85, 0.65, 0.15, 0.35])
    translate([90.0, -70.0, 18.0]) {
        cylinder(r = 28.0, h = 8.0, center = true, $fn = 36);
        translate([0, 31.0, 0]) cylinder(r = 8.0, h = 8.0, center = true, $fn = 20);
    }
}

// --- Reference 9g Servo Body (visual only) ---
module sg90_reference() {
    color([0.12, 0.35, 0.72, 0.90]) {
        cube([12.2, 22.8, 22.5], center = true);
        translate([0, 0, 4.5]) cube([12.2, 32.2, 2.5], center = true);
        translate([0, 5.9, 13.0]) cylinder(d = 4.8, h = 4.0, center = true, $fn = 20);
    }
}

// --- Place a single rib in assembled 3D pose, rotated by theta_close around its Y-axis pivot ---
module place_rib(y_pos, theta_close) {
    translate([PIVOT_X, y_pos, PIVOT_Z])
        rotate([0, theta_close, 0])          // +Y rotation tilts +X arch toward -Z (CLOSING INWARD!)
            rotate([90, 0, 0])               // Map local 2D arch (X, Y) -> assembly (X, Z)
                translate([0, 0, -RIB_W/2])  // Center rib width on y_pos
                    children();
}

// --- Full Assembly ---
module full_assembly(sdeg = SERVO_DEG) {
    theta_rib   = rib_close_deg(sdeg);
    theta_clamp = clamp_press_deg(sdeg);
    dx_bar      = bar_disp_x(sdeg);

    // 1. Backplate frame (dark weathered gunmetal steel)
    color([0.28, 0.30, 0.33])
        part_backplate();

    // 2. 4x Pivot Clevis Mounts at L1..L4 (slightly darker steel)
    color([0.22, 0.24, 0.27])
    for (y = ACTIVE_RIB_YS) {
        translate([PIVOT_X, y, BACKPLATE_T + 2.5])
            part_pivot_clevis();
    }

    // 3. 4x Curved Steel-Look Ribs (active, closing by theta_rib)
    // Rib 1 (upper)
    color([0.52, 0.54, 0.56])
        place_rib(ACTIVE_RIB_YS[0], theta_rib) part_rib_01_upper();

    // Rib 2 (main + takeover clamp + V1 boss)
    color([0.58, 0.60, 0.63])
        place_rib(ACTIVE_RIB_YS[1], theta_rib) part_rib_02_main_clamp();

    // Rib 3 (mid)
    color([0.50, 0.52, 0.55])
        place_rib(ACTIVE_RIB_YS[2], theta_rib) part_rib_03_mid();

    // Rib 4 (bent / misfit — slightly rustier tint to highlight)
    color([0.54, 0.44, 0.38])
        place_rib(ACTIVE_RIB_YS[3], theta_rib) part_rib_04_bent_misfit();

    // 4. Takeover Clamp Arm & Compliant Pad mounted on Rib 2 crest
    // Follows Rib 2 rotation AND adds Stage-2 clamp_press_deg!
    crest_u = 42.0;
    crest_v = 36.5; // matches has_clamp_boss in rib_02_main_clamp
    translate([PIVOT_X, ACTIVE_RIB_YS[1], PIVOT_Z])
        rotate([0, theta_rib, 0])
            translate([crest_u, 0, crest_v])
                rotate([0, theta_clamp, 0]) {
                    color([0.72, 0.32, 0.22])
                        rotate([90, 0, 0])
                            translate([0, 0, -3.5])
                                part_takeover_clamp_arm();
                    // Compliant TPU clamp pad at arm tip (22, +2.0) in rib local plane
                    color([0.18, 0.18, 0.20])
                        translate([22.0, 0, 2.0])
                            rotate([0, -theta_clamp * 0.4, 0]) // self-aligning swivel
                                rotate([90, 0, 0])
                                    translate([0, -8.0, -7.0])
                                        part_takeover_clamp_pad();
                }

    // 5. Rear-Cavity Mechanism (Z = -6 .. -34 mm)
    if (SHOW_REAR_MECH) {
        // Actuator Bar linking all 4 rib crank tails at Z = TAIL_Z (-14 mm)
        color([0.75, 0.58, 0.22])
        translate([PIVOT_X + dx_bar, 0, TAIL_Z - 3.0])
            part_actuator_bar();

        // Spring Compliance Stage linking Actuator Bar to 4:1 Rocker output
        color([0.22, 0.68, 0.55])
        translate([PIVOT_X + 13.0 + dx_bar, -35.0, TAIL_Z - 3.0])
            part_spring_compliance_stage();

        // Rear Servo Mount bolted to back of 6 mm MDF main board (Z = -6 facing -Z)
        color([0.30, 0.33, 0.38])
        translate([0.0, -12.0, -MAIN_BOARD_T])
            rotate([0, 180, 0])
                part_servo_mount_rear();

        // 4:1 Reduction Rocker on rocker pivot at (-5, -46) -> output at (-9, -35), follower at (-5, -2)
        rocker_ang = atan2(cam_a_lift(sdeg), ROCKER_L_IN);
        color([0.82, 0.48, 0.18])
        translate([-5.0, -46.0, -MAIN_BOARD_T - 15.0])
            rotate([0, 0, rocker_ang])
                part_reduction_rocker();

        // 9g Servo Reference + Dual-Stage Cam (shaft at (+10.5, -2) pointing -Z into cam)
        translate([10.5, -7.9, -MAIN_BOARD_T - 15.0]) {
            rotate([180, 0, 0]) sg90_reference();
            color([0.88, 0.25, 0.25])
            translate([0, 5.9, -11.0])
                rotate([0, 0, 180 - sdeg])
                    part_servo_dual_cam();
        }

        // 2x Damped Endstop Bumpers at assembly (-24, -20) and (-24, +2)
        color([0.15, 0.15, 0.17])
        for (py = [-20.0, 2.0]) {
            translate([-24.0, py, -MAIN_BOARD_T - 12.0])
                rotate([0, 180, 0])
                    part_endstop_bumper();
        }
    }

    // 6. Reference Context (Heart, MDF Board, Ratchet Keep-Out)
    if (SHOW_HEART)   heart_reference();
    if (SHOW_BOARD)   main_board_reference();
    if (SHOW_RATCHET) ratchet_keepout_ghost();
}

full_assembly(SERVO_DEG);
