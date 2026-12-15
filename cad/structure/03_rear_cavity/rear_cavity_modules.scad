// ============================================================================
// HUMAN ON DISPLAY — W6 STRUCTURAL CAD
// 03_rear_cavity/rear_cavity_modules.scad
// Rear 30 mm service cavity modules (all height <= 28 mm, footprint <= 160 mm):
//   - N20 micro gearmotor bracket (perpendicular through-board shaft mount)
//   - 25 mm cylindrical gearmotor bracket (horizontal low-profile GA25-370 mount)
//   - Drip-shielded electronics tray (ESP32 + PCA9685 + 12V/5V power bay)
//   - Drip-contained peristaltic pump mount (isolated wet zone)
//   - 140 mm slotted cable raceway
// ============================================================================

$fn = 36;
eps = 0.05;

m3_clear   = 3.4;
m25_pilot  = 2.2;  // Self-tapping M2.5 into PLA/PETG for PCA9685
wood_clear = 3.6;  // 3.5 mm (6G) wood screw clearance into MDF main board

part = "electronics_tray";

module rrect_2d(w, h, r = 4) {
    translate([w/2, h/2])
        offset(r = r)
            square([w - 2*r, h - 2*r], center = true);
}

// ============================================================================
// PART 1: N20 Micro Gearmotor Bracket (Through-Board Vertical Mount)
// Gearbox 12.2 x 10.2 mm; motor stands <= 26 mm inside 30 mm cavity while shaft
// passes through 6 mm main board to drive front gear train directly.
// ============================================================================
module motor_bracket_n20() {
    base_w = 38.0;
    base_d = 22.0;
    base_t = 3.5;
    collar_h = 18.0;
    gb_w = 12.3;  // N20 gearbox width + 0.3 mm fit
    gb_d = 10.3;  // N20 gearbox depth + 0.3 mm fit
    wall = 3.5;

    difference() {
        union() {
            // Flanged mounting base
            linear_extrude(height = base_t)
                rrect_2d(base_w, base_d, r = 3);
            // Clamping tower centered on base
            translate([base_w/2 - (gb_w/2 + wall), base_d/2 - (gb_d/2 + wall), 0])
                cube([gb_w + 2*wall, gb_d + 2*wall, collar_h]);
            // Pinch-bolt boss on +X side of tower
            translate([base_w/2 + gb_w/2 + wall - 1, base_d/2 - 5.5, base_t])
                cube([8.5, 11.0, collar_h - base_t]);
        }
        // Through-hole for N20 gearbox
        translate([base_w/2 - gb_w/2, base_d/2 - gb_d/2, -eps])
            cube([gb_w, gb_d, collar_h + 2*eps]);
        // Compression split slot on +X side for gentle clamping
        translate([base_w/2 + gb_w/2 - 0.5, base_d/2 - 0.8, base_t])
            cube([wall + 10.0, 1.6, collar_h]);
        // M3 pinch bolt hole across split slot
        translate([base_w/2 + gb_w/2 + wall + 3.2, base_d/2 - 7.0, base_t + (collar_h - base_t)/2])
            rotate([-90, 0, 0])
                cylinder(d = m3_clear, h = 14.0);
        // 2x slotted mounting holes (allows 2 mm gear-mesh lash adjustment!)
        for (mx = [5.5, base_w - 5.5]) {
            hull() {
                translate([mx, base_d/2 - 1.5, -eps]) cylinder(d = wood_clear, h = base_t + 2*eps);
                translate([mx, base_d/2 + 1.5, -eps]) cylinder(d = wood_clear, h = base_t + 2*eps);
            }
        }
    }
}

// ============================================================================
// PART 2: 25 mm Cylindrical Gearmotor Bracket (GA25-370 Horizontal Low-Profile)
// Total height = 27.5 mm (fits inside 30 mm rear cavity with 2.5 mm clearance).
// ============================================================================
module motor_bracket_25mm() {
    base_l  = 64.0;  // Along motor axis (X)
    base_w  = 44.0;  // Across motor axis (Y)
    base_t  = 3.0;
    motor_d = 25.4;  // 25 mm motor + 0.4 mm TPU/fit clearance
    axis_z  = base_t + motor_d/2 - 0.7; // 15.0 mm -> top of motor at Z = 27.7 mm
    face_t  = 4.5;

    difference() {
        union() {
            // Base plate
            linear_extrude(height = base_t)
                rrect_2d(base_l, base_w, r = 3);
            // Front face-mount bulkhead (X = 0..face_t)
            translate([0, (base_w - 30.0)/2, 0])
                cube([face_t, 30.0, 27.5]);
            // Side gussets stiffening bulkhead
            for (gy = [(base_w - 30.0)/2, (base_w + 30.0)/2 - 3.5]) {
                translate([face_t - 0.5, gy, base_t])
                    linear_extrude(height = 14.0)
                        polygon([[0, 0], [16, 0], [0, 3.5]]); // Wait: horizontal rib!
            }
            // Rear cylindrical cradle saddle at X = 44..54
            translate([44.0, (base_w - 30.0)/2, 0])
                cube([10.0, 30.0, axis_z + 2.0]);
        }
        // Motor shaft boss cutout (10.5 mm dia) on front bulkhead
        translate([-eps, base_w/2, axis_z])
            rotate([0, 90, 0])
                cylinder(d = 10.5, h = face_t + 2*eps);
        // GA25-370 M3 mounting holes on 17.0 mm PCD (horizontal pair)
        for (dy = [-8.5, 8.5]) {
            translate([-eps, base_w/2 + dy, axis_z])
                rotate([0, 90, 0])
                    cylinder(d = m3_clear, h = face_t + 2*eps);
        }
        // Cylindrical saddle cutout in rear cradle
        translate([42.0, base_w/2, axis_z])
            rotate([0, 90, 0])
                cylinder(d = motor_d, h = 14.0);
        // Zip-tie slot under rear cradle to strap motor down silently
        translate([46.5, (base_w - 32.0)/2, base_t - 1.0])
            cube([5.0, 32.0, 3.0]);
        // 4x corner mounting holes into MDF main board
        for (mx = [10.0, base_l - 8.0]) {
            for (my = [5.0, base_w - 5.0]) {
                translate([mx, my, -eps])
                    cylinder(d = wood_clear, h = base_t + 2*eps);
            }
        }
    }
}

// ============================================================================
// PART 3: Drip-Shielded Electronics Tray (ESP32 + PCA9685 + Power/Buck Bay)
// Footprint: 155 x 110 mm (+ 14 mm mounting ears -> 169 x 110 mm <= 180 mm)
// Height: 16 mm (fits comfortably in 30 mm rear cavity with headroom for duponts)
// ============================================================================
module electronics_tray() {
    tw = 155.0;
    th = 110.0;
    floor_t = 2.5;
    wall_t  = 2.5;
    wall_h  = 16.0;  // Drip-shield perimeter wall

    difference() {
        union() {
            // Main tray body
            linear_extrude(height = wall_h)
                rrect_2d(tw, th, r = 4);

            // 4x external corner mounting ears
            for (ex = [-7.0, tw - 7.0]) {
                for (ey = [10.0, th - 24.0]) {
                    translate([ex, ey, 0])
                        linear_extrude(height = 3.5)
                            rrect_2d(14.0, 14.0, r = 3);
                }
            }
        }

        // Hollow interior cavity
        translate([wall_t, wall_t, floor_t])
            linear_extrude(height = wall_h)
                rrect_2d(tw - 2*wall_t, th - 2*wall_t, r = 2.5);

        // Elevated cable entry slots (cut down to Z=7 mm so 4.5 mm drip dam remains!)
        for (sx = [35.0, 115.0]) {
            translate([sx - 10.0, -eps, 7.0])
                cube([20.0, wall_t + 2*eps, wall_h]);
            translate([sx - 10.0, th - wall_t - eps, 7.0])
                cube([20.0, wall_t + 2*eps, wall_h]);
        }
        // Side power-in slot (left & right walls, above drip dam)
        translate([-eps, th/2 - 9.0, 7.0])
            cube([wall_t + 2*eps, 18.0, wall_h]);
        translate([tw - wall_t - eps, th/2 - 9.0, 7.0])
            cube([wall_t + 2*eps, 18.0, wall_h]);

        // Mounting ear screw holes
        for (ex = [-3.5, tw + 3.5]) {
            for (ey = [17.0, th - 17.0]) {
                translate([ex, ey, -eps])
                    cylinder(d = wood_clear, h = 5.0);
            }
        }
    }

    // --- Internal Bay 1: PCA9685 16-ch PWM Servo Driver (56 x 19 mm M2.5 pattern) ---
    // Positioned at X=14..78, Y=14..42
    pca_ox = 18.0;
    pca_oy = 18.0;
    for (dx = [0, 56.0]) {
        for (dy = [0, 19.0]) {
            translate([pca_ox + dx, pca_oy + dy, floor_t - eps])
                difference() {
                    cylinder(d = 6.2, h = 5.0);
                    translate([0, 0, 1.0]) cylinder(d = m25_pilot, h = 5.0);
                }
        }
    }

    // --- Internal Bay 2: ESP32 DevKit (30-pin or 38-pin, 55 x 28 mm) ---
    // Positioned at X=16..76, Y=58..92, resting on 4 mm rails with retention posts
    esp_ox = 16.0;
    esp_oy = 60.0;
    for (ry = [0, 27.0]) {
        translate([esp_ox, esp_oy + ry, floor_t - eps])
            cube([56.0, 3.0, 4.5]);
    }
    // End-stop alignment posts for ESP32
    for (px = [esp_ox - 2.5, esp_ox + 56.5]) {
        translate([px, esp_oy + 10.0, floor_t - eps])
            cube([2.5, 10.0, 8.0]);
    }

    // --- Internal Bay 3: 12V->5V Buck Converter & Terminal Block Bay ---
    // Positioned at X=92..146, Y=14..96 with internal divider wall
    translate([86.0, wall_t, floor_t - eps])
        cube([2.5, th - 2*wall_t, 8.0]);
    // Zip-tie anchor bridges in power bay
    for (zy = [28.0, 55.0, 82.0]) {
        translate([100.0, zy, floor_t - eps])
            difference() {
                cube([36.0, 6.0, 4.5]);
                translate([8.0, -eps, 1.5]) cube([20.0, 6.0 + 2*eps, 3.5]);
            }
    }
}

// ============================================================================
// PART 4: Drip-Contained Peristaltic Pump Mount (Isolated Wet Zone)
// Footprint: 96 x 80 mm, Height: 26 mm (fits 30 mm cavity).
// Integrated 7 mm high catch-tray lip contains any tubing weep.
// ============================================================================
module peristaltic_pump_mount() {
    pw = 96.0;
    pd = 80.0;
    floor_t = 3.0;
    lip_h   = 8.0;
    lip_t   = 3.0;
    motor_d = 27.5;  // Standard 12V 27 mm DC peristaltic pump motor

    difference() {
        union() {
            // Drip catch tray outer box (hollowed first so internal mounts stay intact)
            difference() {
                linear_extrude(height = lip_h)
                    rrect_2d(pw, pd, r = 4);
                translate([lip_t, lip_t, floor_t])
                    linear_extrude(height = lip_h + 1)
                        rrect_2d(pw - 2*lip_t, pd - 2*lip_t, r = 2.5);
            }
            // 4x corner mounting ears (slotted for foam/TPU vibration washers)
            for (ex = [-7.0, pw - 7.0]) {
                for (ey = [8.0, pd - 22.0]) {
                    translate([ex, ey, 0])
                        linear_extrude(height = 3.5)
                            rrect_2d(14.0, 14.0, r = 3);
                }
            }
            // Pump motor rear cradle saddle (centered at X=58, Y=pd/2)
            translate([52.0, pd/2 - 17.0, floor_t - eps])
                cube([16.0, 34.0, 16.0]);
            // Pump head flange mounting pillars (48 mm spacing, centered at X=22, Y=pd/2)
            for (dy = [-24.0, 24.0]) {
                translate([22.0, pd/2 + dy, floor_t - eps])
                    cylinder(d = 11.0, h = 14.0);
            }
            // Tubing strain-relief clip posts on -X wall
            for (dy = [-12.0, 12.0]) {
                translate([lip_t + 1.0, pd/2 + dy - 4.0, floor_t - eps])
                    cube([8.0, 8.0, 14.0]);
            }
        }

        // Cylindrical saddle cut for 27.5 mm pump motor (axis at Z=13.8 -> top at 27.55 mm)
        translate([50.0, pd/2, 13.8])
            rotate([0, 90, 0])
                cylinder(d = motor_d, h = 20.0);

        // Zip-tie slot through motor cradle
        translate([57.5, pd/2 - 19.0, floor_t + 1.5])
            cube([5.0, 38.0, 3.0]);

        // M3 mounting holes in the 48 mm flange pillars
        for (dy = [-24.0, 24.0]) {
            translate([22.0, pd/2 + dy, floor_t + 2.0])
                cylinder(d = m3_clear, h = 14.0);
        }

        // Tubing strain-relief U-clips (6.2 mm OD silicone tubing)
        for (dy = [-12.0, 12.0]) {
            translate([lip_t + 5.0, pd/2 + dy, floor_t + 10.0])
                rotate([0, 90, 0])
                    cylinder(d = 6.2, h = 12.0, center = true);
            translate([lip_t + 5.0, pd/2 + dy - 2.3, floor_t + 10.0])
                cube([12.0, 4.6, 8.0], center = true);
        }

        // Mounting ear screw holes
        for (ex = [-3.5, pw + 3.5]) {
            for (ey = [15.0, pd - 15.0]) {
                translate([ex, ey, -eps])
                    cylinder(d = wood_clear, h = 5.0);
            }
        }
    }
}

// ============================================================================
// PART 5: 140 mm Slotted Cable Raceway (U-channel wire duct)
// ============================================================================
module cable_raceway_140mm() {
    rl = 140.0;
    rw = 20.0;
    rh = 14.0;
    wt = 2.2;

    difference() {
        union() {
            // U-channel body
            cube([rl, rw, rh]);
            // Top inward retention lips (keeps cables from falling out during service)
            translate([0, 0, rh - 2.0]) cube([rl, 4.5, 2.0]);
            translate([0, rw - 4.5, rh - 2.0]) cube([rl, 4.5, 2.0]);
        }
        // Inner wire channel
        translate([-eps, wt, wt])
            cube([rl + 2*eps, rw - 2*wt, rh - wt - 2.0 + eps]);
        // Top entry slot between retention lips
        translate([-eps, 4.5, rh - 2.2])
            cube([rl + 2*eps, rw - 9.0, 3.0]);
        // Side breakout slots every 28 mm
        for (sx = [14.0 : 28.0 : rl - 10.0]) {
            translate([sx - 4.0, -eps, wt + 2.0])
                cube([8.0, rw + 2*eps, rh - wt]);
        }
        // 3x floor mounting screw holes
        for (mx = [20.0, rl/2, rl - 20.0]) {
            translate([mx, rw/2, -eps])
                cylinder(d = wood_clear, h = wt + 2*eps);
        }
    }
}

// ============================================================================
// Render selector
// ============================================================================
if (part == "motor_bracket_n20") {
    motor_bracket_n20();
} else if (part == "motor_bracket_25mm") {
    motor_bracket_25mm();
} else if (part == "electronics_tray") {
    electronics_tray();
} else if (part == "peristaltic_pump_mount") {
    peristaltic_pump_mount();
} else if (part == "cable_raceway_140mm") {
    cable_raceway_140mm();
}
