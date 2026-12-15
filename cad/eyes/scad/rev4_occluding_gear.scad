// ============================================================================
// HUMAN ON DISPLAY — W7 REV4 Wide-Toothed Occluding Gear & Offset Hub Mount
// Position on board: REV4 eye at (795, 330)
// Offset hub: X = +26.0 mm, Y = 0 from REV4 eyeball center, front gear face at Z = +7.5..+10.5 mm
// Geometry:
//   - 5 wide paddle teeth (OD 72 mm, root dia 42 mm, 3.0 mm thin profile)
//     * Tooth pointing -X reaches X = -10 mm (covers 22/24 mm of eyeball!)
//     * Gap pointing -X sits at X = +5 mm (exposes 11 mm iris cleanly!)
//   - Integrated rear 24T module-1.0 passive drive pinion (pitch dia 24 mm)
//     so an adjacent gear train spins it slowly without an extra motor.
//
// Printable parts (set PART):
//   "gear_mount"     : Offset hub bracket bolting onto REV4 eye front bezel
//   "occluding_gear" : 5-tooth thin wide occluding gear + rear 24T drive pinion
//   "gear_cap"       : Retaining cap washer (M3 screw into stub axle)
//   "assembly"       : REV4 eye + occluding gear posed visualisation
// ============================================================================

include <eye_params.scad>
use <eye_simple_pantilt.scad>

PART     = "assembly";
GEAR_ANG = 18;   // degrees (0 = tooth covering eye, 36 = gap exposing eye)
PAN_ANG  = -12;
TILT_ANG = 6;

HUB_X       = 26.0;    // offset from REV4 eyeball center
AXLE_D      = 8.0;     // printed bushing journal OD
BORE_D      = 8.4;     // running clearance bore (0.2 mm radial)
GEAR_Z0     = 7.5;     // 1.5 mm clear of eyeball front pole (+6.0 mm)
GEAR_T      = 3.0;     // thin wide-toothed front profile
PINION_T    = 4.0;     // rear passive drive pinion thickness (Z = 3.5 .. 7.5)
N_WIDE      = 5;       // 5 wide occluding teeth
R_OUT       = 36.0;    // 72 mm OD
R_ROOT      = 21.0;    // 42 mm root dia

// --- 1. Offset Hub Bracket (bolts to REV4 bezel right holes at X=+23.5, Y=+/-12.0) ---
module rev4_gear_mount() {
    difference() {
        union() {
            // Mounting flange resting on Z = 0..3.2 mm
            hull() {
                translate([23.5, -12.0, 0]) cylinder(d=9.0, h=3.2);
                translate([23.5,  12.0, 0]) cylinder(d=9.0, h=3.2);
                translate([HUB_X,  0.0, 0]) cylinder(d=14.0, h=3.2);
            }
            // Stepped thrust shoulder (Z = 3.2..3.5 mm)
            translate([HUB_X, 0, 3.0])
                cylinder(d=11.5, h=0.6);
            // Stub axle journal (Z = 3.5..10.6 mm, length 7.1 mm)
            translate([HUB_X, 0, 3.5])
                cylinder(d=AXLE_D, h=7.1);
        }

        // 2x M3 mounting holes matching REV4 bezel (X=+23.5, Y=+/-12.0)
        for (sy = [-1, 1]) {
            translate([23.5, sy * 12.0, -1.0])
                cylinder(d=M3_CLEAR_D, h=6.0);
        }

        // Central M3 self-tapping hole down the stub axle for retaining cap
        translate([HUB_X, 0, -0.5])
            cylinder(d=M3_TAP_D, h=12.0);
    }
}

// --- 2. Wide-Toothed 5-Tooth Occluding Gear + Rear 24T Passive Drive Pinion ---
module simple_spur_2d(teeth=24, mod=1.0) {
    r_pitch = teeth * mod / 2.0;
    r_add   = r_pitch + 0.9 * mod;
    r_ded   = r_pitch - 1.15 * mod;
    step    = 360.0 / teeth;

    union() {
        circle(r=r_ded, $fn=teeth*3);
        for (i = [0 : teeth - 1]) {
            rotate([0, 0, i * step])
                polygon([
                    [r_ded * cos(-step*0.30), r_ded * sin(-step*0.30)],
                    [r_pitch * cos(-step*0.23), r_pitch * sin(-step*0.23)],
                    [r_add * cos(-step*0.14), r_add * sin(-step*0.14)],
                    [r_add * cos( step*0.14), r_add * sin( step*0.14)],
                    [r_pitch * cos( step*0.23), r_pitch * sin( step*0.23)],
                    [r_ded * cos( step*0.30), r_ded * sin( step*0.30)]
                ]);
        }
    }
}

module wide_occluding_profile_2d() {
    step = 360.0 / N_WIDE; // 72 deg per tooth
    difference() {
        union() {
            circle(r=R_ROOT, $fn=64);
            for (i = [0 : N_WIDE - 1]) {
                rotate([0, 0, i * step])
                    // Wide industrial paddle tooth (~34 deg wide at tip, 40 deg at root)
                    polygon([
                        [(R_ROOT - 1.0)*cos(-21), (R_ROOT - 1.0)*sin(-21)],
                        [R_OUT*cos(-15),          R_OUT*sin(-15)],
                        [R_OUT*cos(  0),          R_OUT*sin(  0)],
                        [R_OUT*cos( 15),          R_OUT*sin( 15)],
                        [(R_ROOT - 1.0)*cos( 21), (R_ROOT - 1.0)*sin( 21)]
                    ]);
            }
        }
        // Lightening holes between hub and root (industrial clockwork aesthetic)
        for (i = [0 : N_WIDE - 1]) {
            rotate([0, 0, i * step + step/2])
                translate([13.5, 0, 0])
                    circle(d=6.2, $fn=24);
        }
    }
}

module rev4_occluding_gear() {
    difference() {
        union() {
            // Front thin 5-tooth wide occluding wheel (Z = 0 .. GEAR_T in local coords)
            linear_extrude(height=GEAR_T)
                wide_occluding_profile_2d();

            // Rear integrated 24T mod-1.0 passive drive pinion (Z = -PINION_T .. 0)
            translate([0, 0, -PINION_T])
                linear_extrude(height=PINION_T + 0.2)
                    simple_spur_2d(teeth=24, mod=1.0);
        }

        // Running clearance bore through full hub
        translate([0, 0, -PINION_T - 1.0])
            cylinder(d=BORE_D, h=GEAR_T + PINION_T + 2.0);
    }
}

// --- 3. Retaining Cap Washer ---
module rev4_gear_cap() {
    difference() {
        cylinder(d=12.5, h=2.0);
        translate([0, 0, -0.5]) cylinder(d=M3_CLEAR_D, h=3.0);
    }
}

// --- Assembly Visualisation (REV4 eye + occluding gear) ---
module rev4_full_assembly(gear_ang=0, pan=0, tilt=0) {
    simple_assembly(pan=pan, tilt=tilt);

    color([0.38, 0.36, 0.32]) rev4_gear_mount();
    translate([HUB_X, 0, GEAR_Z0])
        rotate([0, 0, 180 + gear_ang])
            color([0.48, 0.44, 0.38]) rev4_occluding_gear();
    translate([HUB_X, 0, GEAR_Z0 + GEAR_T + 0.2])
        color([0.30, 0.30, 0.32]) rev4_gear_cap();
}

if (PART == "gear_mount") {
    rev4_gear_mount();
} else if (PART == "occluding_gear") {
    // Print flat on rear pinion face (Z=0)
    translate([0, 0, PINION_T]) rev4_occluding_gear();
} else if (PART == "gear_cap") {
    rev4_gear_cap();
} else {
    rev4_full_assembly(GEAR_ANG, PAN_ANG, TILT_ANG);
}
