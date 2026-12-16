// ============================================================================
// HUMAN ON DISPLAY — STUDY EDITION (A4)  ·  W30 compression density pass
// 15-position gear field (9 driven + 6 static fossils), split carrier, fossil
// islands, eye pressure collar, bottom-left frame-pressure spill armature,
// vessel clip and printed idler axle pin.
//
// Layout numbers come from w30_layout.scad (generated + validated by
// ../layout/study_layout.py). Every centre distance here is recomputed with the
// real BOSL2 gear_dist(); `python3 study_layout.py --check-scad` diffs both.
//
// Local frame = gear_train.scad frame: G1 at origin, +Y up, Z out of the board.
// Static parts are modelled IN ASSEMBLY POSITION; ../w30_export.py moves each
// one to the bed origin for printing. W17 gears G1..G6 are reused unchanged
// (gear_train.scad); W17 G7 becomes a fused fossil on island B.
//
// Export: openscad -D 'PART="CARRIER_A"' -o out.stl w30_study_edition.scad
// ============================================================================

include <BOSL2/std.scad>
include <BOSL2/gears.scad>
include <params.scad>
use <gear_train.scad>
use <eye_mech.scad>
include <w30_layout.scad>

GEAR_Z   = 6.5;   // gear underside above backing board (carrier 4 + boss 2 + 0.5), as W17
BASE_T   = 4.0;   // carrier / island base thickness
BOSS_H   = 2.0;   // thrust boss under each live gear
LOBE_R   = 11.0;  // carrier lobe radius around an axle
SPAR_R   = 6.0;   // carrier spar half-width
TOOTH_T0 = 90;    // BOSL2 spur_gear: one tooth centred on +Y
PIN_HOLE = 4.6;   // press hole for the printed 4.85 mm idler axle pin
PIN_D    = 4.85;

function gd(z1, z2) = gear_dist(mod=GEAR_MOD, teeth1=z1, teeth2=z2,
                                pressure_angle=GEAR_PA, helical=GEAR_HELIX);
function nxt(p, z1, z2, a) = p + gd(z1, z2) * [cos(a), sin(a)];
function rpitch(z) = z * GEAR_MOD / (2 * cos(GEAR_HELIX));
function dir(a) = [cos(a), sin(a)];
// rotation of gear 2 so its teeth interleave with gear 1 (rot r1) along direction th
function mesh_rot(r1, z1, z2, th) = th + 180 - TOOTH_T0 + (180 - (r1 + TOOTH_T0 - th) * z1) / z2;

// ---- positions (BOSL2 gear_dist chain) -------------------------------------
P1  = [0, 0];
P2  = nxt(P1, 16, 24, G2_ANGLE);
P3  = nxt(P2, 24, 28, G3_ANGLE);
P4  = nxt(P1, 16, 20, G4_ANGLE);
P5  = nxt(P4, 20, 18, G5_ANGLE);
P6  = nxt(P5, 18, 22, G6_ANGLE);
P8  = nxt(P1, 16, 24, G8_ANGLE);
P9  = nxt(P4, 20, 24, G9_ANGLE);
P10 = nxt(P2, 24, 20, G10_ANGLE);
PF1 = nxt(P8, 24, 22, F1_ANGLE);
PF2 = nxt(PF1, 22, 20, F2_ANGLE);
PF3 = nxt(P10, 20, 26, F3_ANGLE);
PF4 = nxt(PF3, 26, 28, F4_ANGLE);
PG7 = nxt(PF4, 28, 20, G7_ANGLE);
PF5 = nxt(P5, 18, 26, F5_ANGLE);

// fossil phases: chained fossils are fused in true mesh (tooth into gap)
R_F1 = 0;  R_F2 = mesh_rot(R_F1, 22, 20, F2_ANGLE);
R_F3 = 0;  R_F4 = mesh_rot(R_F3, 26, 28, F4_ANGLE);  R_G7 = mesh_rot(R_F4, 28, 20, G7_ANGLE);
R_F5 = 0;

// live phases (assembly preview only — idlers are free to turn)
R1 = 0;
R2 = mesh_rot(R1, 16, 24, G2_ANGLE);   R3 = mesh_rot(R2, 24, 28, G3_ANGLE);
R4 = mesh_rot(R1, 16, 20, G4_ANGLE);   R5 = mesh_rot(R4, 20, 18, G5_ANGLE);
R6 = mesh_rot(R5, 18, 22, G6_ANGLE);   R8 = mesh_rot(R1, 16, 24, G8_ANGLE);
R9 = mesh_rot(R4, 20, 24, G9_ANGLE);   R10 = mesh_rot(R2, 24, 20, G10_ANGLE);

// fossil table: [pos, teeth, flip, rot, flesh_packed, stripped tooth angles, chewed strips]
FOSSIL_F1 = [PF1, 22, F1_FLIP, R_F1, false, [200],         [[F1_STRIP0_ANGLE, F1_STRIP0_HALF, F1_STRIP0_R]]];
FOSSIL_F2 = [PF2, 20, F2_FLIP, R_F2, true,  [75, 250],     []];
FOSSIL_F3 = [PF3, 26, F3_FLIP, R_F3, false, [140, 290],    [[F3_STRIP0_ANGLE, F3_STRIP0_HALF, F3_STRIP0_R]]];
FOSSIL_F4 = [PF4, 28, F4_FLIP, R_F4, true,  [10, 120, 215],[]];
FOSSIL_G7 = [PG7, 20, G7_FLIP, R_G7, true,  [20, 38, 195], []];   // W17 G7 stripped-tooth pattern
FOSSIL_F5 = [PF5, 26, F5_FLIP, R_F5, false, [0, 230],      [[F5_STRIP0_ANGLE, F5_STRIP0_HALF, F5_STRIP0_R]]];
ISLAND_A = [FOSSIL_F1, FOSSIL_F2];
ISLAND_B = [FOSSIL_F3, FOSSIL_F4, FOSSIL_G7];
ISLAND_C = [FOSSIL_F5];

module at(p, r=0, z=0) { translate([p[0], p[1], z]) rotate([0, 0, r]) children(); }

// ---- new driven idlers (handedness from tree parity) -----------------------
module gear_G8_idler()  study_gear(24, bore=SHAFT_M5_ID, hub_d=13, hub_h=1.5, spokes=5, flip_helix=G8_FLIP);
module gear_G9_idler()  study_gear(24, bore=SHAFT_M5_ID, hub_d=13, hub_h=1.5, spokes=5, flip_helix=G9_FLIP);
module gear_G10_idler() study_gear(20, bore=SHAFT_M5_ID, hub_d=12, hub_h=1.5, spokes=4, flip_helix=G10_FLIP);

// ---- fossils -----------------------------------------------------------------
module fossil_gear(teeth, flip, packed, stripped) {
    rp = teeth * GEAR_MOD / 2;
    difference() {
        study_gear(teeth, bore=0, hub_d=14, hub_h=packed ? 0 : 1.5, spokes=packed ? 6 : 4, flip_helix=flip);
        for (a = stripped)
            rotate([0, 0, a]) translate([rp - 0.5, -2.2, -1]) cube([5, 4.4, GEAR_THICK + 4]);
        if (packed)  // radial sinew-key grooves: silicone flesh locks into the face
            for (i = [0:5]) rotate([0, 0, i * 60 + 30])
                translate([7.5, -0.7, GEAR_THICK - 1.2]) cube([rp - 11, 1.4, 3]);
    }
}

// chewed sector (2D): teeth ground away where a live gear sweeps past
module chew2d(ang, half, r) {
    difference() {
        polygon(concat([[0, 0]], [for (a = [ang - half : 2 : ang + half]) 80 * dir(a)], [80 * dir(ang + half)]));
        circle(r=r, $fn=96);
    }
    for (a = [ang - half + 4 : 7 : ang + half - 4]) translate(r * dir(a)) circle(r=1.1, $fn=16);
}

module island_base2d(fs) {
    if (len(fs) == 1) at(fs[0][0]) circle(r=rpitch(fs[0][1]) - 5);
    else for (i = [0:len(fs) - 2]) hull() {
        at(fs[i][0]) circle(r=rpitch(fs[i][1]) - 5);
        at(fs[i + 1][0]) circle(r=rpitch(fs[i + 1][1]) - 5);
    }
}

module fossil_placed(f) at(f[0], f[3], GEAR_Z) fossil_gear(f[1], f[2], f[4], f[5]);

module w30_island(fs) {
    difference() {
        union() {
            linear_extrude(BASE_T) island_base2d(fs);
            for (f = fs) at(f[0], 0, BASE_T - 0.01) cylinder(r=rpitch(f[1]) - 5, h=GEAR_Z - BASE_T + 0.02);
            for (f = fs) fossil_placed(f);
        }
        for (f = fs) for (s = f[6])
            translate([f[0][0], f[0][1], GEAR_Z - 0.01]) linear_extrude(GEAR_THICK + 4) chew2d(s[0], s[1], s[2]);
        // rear M3 screw (from behind the backing board) into each fossil hub
        for (f = fs) at(f[0], 0, -1) cylinder(d=M3_TAP, h=11);
    }
}

// ---- split carrier ---------------------------------------------------------
JM  = (P4 + P5) / 2;                 // dovetail joint on the G4->G5 spar
JA  = G5_ANGLE;                      // spar direction P4 -> P5
function ju(u, v) = JM + u * dir(JA) + v * dir(JA + 90);
TONGUE = [ju(-7, -5), ju(-7, 5), ju(1, 3), ju(1, -3)];
EARS = [for (sy = [-1, 1]) let(e = [-STEPPER_OFFSET, sy * STEPPER_EAR_CC / 2])
        [e[0] * cos(STEPPER_ROT) - e[1] * sin(STEPPER_ROT), e[0] * sin(STEPPER_ROT) + e[1] * cos(STEPPER_ROT)]];

module spar(a, b, r=SPAR_R) hull() { at(a) circle(r=r); at(b) circle(r=r); }

module carrier_A2d() {
    difference() {
        union() {
            for (p = [P2, P3, P4, P8, P9, P10]) at(p) circle(r=LOBE_R);
            at(P1) circle(r=13);
            for (e = EARS) hull() { at(P1) circle(r=8); at(e) circle(r=5); }
            for (s = [[P1, P2], [P2, P3], [P1, P8], [P2, P8], [P2, P10], [P3, P10], [P1, P4], [P4, P9], [P4, ju(-6, 0)]])
                spar(s[0], s[1]);
            hull() for (u = [-10, 1], v = [-9.5, 9.5]) translate(ju(u, v)) circle(r=0.5);   // dovetail socket pad
        }
        offset(delta=DOVETAIL_CLEAR) polygon(TONGUE);
        translate(ju(1, -20)) rotate(JA) square([40, 40]);   // everything at u > 1 belongs to carrier B
    }
}

module carrier_B2d() {
    for (p = [P5, P6]) at(p) circle(r=LOBE_R);
    spar(P5, P6);
    difference() { spar(P5, ju(1, 0)); translate(ju(1, -20)) rotate(JA + 180) translate([0, -40]) square([40, 40]); }
    polygon(TONGUE);
}

module carrier_body(shape, bosses, m5, pins) {
    difference() {
        union() {
            linear_extrude(BASE_T) children();
            for (p = bosses) at(p, 0, BASE_T - 0.01) cylinder(d=11, h=BOSS_H + 0.01);
        }
        for (p = m5)   at(p, 0, -1) cylinder(d=SHAFT_M5_PRESS, h=BASE_T + BOSS_H + 2);
        for (p = pins) at(p, 0, -1) cylinder(d=PIN_HOLE, h=BASE_T + BOSS_H + 2);
    }
}

module w30_carrier_A() {
    difference() {
        carrier_body("A", [P2, P3, P4, P8, P9, P10], [P2, P3, P4], [P8, P9, P10]) carrier_A2d();
        at(P1, 0, -1) cylinder(d=9.5, h=BASE_T + 2);                  // 28BYJ-48 shaft boss
        for (e = EARS) at(e, 0, -1) cylinder(d=M3_CLEAR, h=BASE_T + 2);
        translate([ju(-8.5, 6.5)[0], ju(-8.5, 6.5)[1], -1]) cylinder(d=M3_CLEAR, h=BASE_T + 2);
        translate([ju(-8.5, -6.5)[0], ju(-8.5, -6.5)[1], -1]) cylinder(d=M3_CLEAR, h=BASE_T + 2);
    }
}

module w30_carrier_B() {
    difference() {
        carrier_body("B", [P5, P6], [P5, P6], []) carrier_B2d();
        translate([ju(-3, 0)[0], ju(-3, 0)[1], -1]) cylinder(d=M3_CLEAR, h=BASE_T + 2);   // tongue bolt
    }
}

// ---- printed idler axle pin (G8, G9, G10): print lying on its flat ----------
module w30_idler_axle_pin() {
    L = BASE_T + BOSS_H + 0.5 + GEAR_THICK + 1.5 + 0.3;   // 15.3 mm shank
    intersection() {
        translate([0, 0, PIN_D / 2 - 0.6]) rotate([0, 90, 0]) union() {
            translate([0, 0, -1.6]) cylinder(d=9, h=1.6, $fn=40);
            cylinder(d=PIN_D, h=L - 0.6, $fn=40);
            translate([0, 0, L - 0.6]) cylinder(d1=PIN_D, d2=PIN_D - 1.0, h=0.6, $fn=40);
        }
        translate([-5, -10, 0]) cube([L + 10, 20, 20]);
    }
}

// ---- vessel clip for 3 mm tube / acetoxy strand (print upright, 18 + spares) -
module w30_vessel_clip() {
    W = 4; zc = 1.6; ri = 1.6; ro = 2.6;
    rotate([90, 0, 90]) translate([0, 0, -W / 2]) linear_extrude(W) intersection() {
        translate([-10, 0]) square([20, 10]);   // nothing below the mounting plane: foot and heel sit flush
        difference() {
        union() {
            translate([0, zc]) circle(r=ro, $fn=40);
            translate([-3.6, 0]) square([3.6 - 1.6 + 0.01, zc]);   // closed heel
            translate([-ro, 0]) square([2 * ro, zc]);
            translate([1.6, 0]) square([5.0, 1.0]);                // glue / pin foot
        }
        translate([0, zc]) circle(r=ri, $fn=32);
        translate([-ri, -1]) square([2 * ri, zc + 1]);
        }
    }
    // sinew band across the arch
    rotate([90, 0, 90]) translate([0, 0, -0.5]) linear_extrude(1) difference() {
        translate([0, zc]) circle(r=ro + 0.45, $fn=40);
        translate([0, zc]) circle(r=ro - 0.1, $fn=40);
        translate([-5, zc - 5]) square([10, 5]);
    }
}
module w30_vessel_clip_foothole() {
    difference() { w30_vessel_clip(); translate([0, 4.1, -1]) cylinder(d=1.4, h=3, $fn=16); }
}

// ---- eye pressure collar: flesh shoved into the right rebate ----------------
LIVE = [[P1, G1_RA], [P2, G2_RA], [P3, G3_RA], [P4, G4_RA], [P5, G5_RA], [P6, G6_RA], [P8, G8_RA], [P9, G9_RA], [P10, G10_RA]];
module window2d() translate(WIN_MIN) square(WIN_MAX - WIN_MIN);
module live_clear2d(m=1.5) for (l = LIVE) at(l[0]) circle(r=l[1] + m, $fn=96);

module collar2d() {
    difference() {
        intersection() { at(EYE_C) offset(r=10) square(2 * EYE_HALF, center=true); window2d(); }
        at(EYE_C) offset(delta=0.6) square(2 * EYE_HALF, center=true);
        live_clear2d();
    }
}
module w30_eye_collar() {
    x0 = EYE_C[0] - EYE_HALF - 10;  W = WIN_MAX[0] - x0;  N = 15;
    difference() {
        union() {
            linear_extrude(1.6) collar2d();
            // pressure folds: spacing compresses and folds rise toward the right frame edge
            intersection() {
                linear_extrude(7) collar2d();
                for (i = [0:N]) let(t = i / N, x = x0 + W * (1 - pow(1 - t, 2.2)))
                    translate([x - 0.7, WIN_MIN[1] - 1, 0.4]) cube([1.4, WIN_MAX[1] - WIN_MIN[1] + 2, 2.2 + 3.2 * t]);
            }
        }
        for (x = [x0 : 5 : WIN_MAX[0]], y = [EYE_C[1] - 45 : 5 : EYE_C[1] + 45])   // silicone rivet holes
            translate([x + 2.5, y + 2.5, -1]) cylinder(d=1.8, h=3, $fn=12);
    }
}

// ---- bottom-left frame-pressure spill armature -----------------------------
module spill2d() {
    difference() {
        intersection() {
            hull() {
                translate(WIN_MIN + [9, 8]) circle(r=9);
                translate(WIN_MIN + [44, 4]) circle(r=4);
                translate(WIN_MIN + [4, 44]) circle(r=4);
                translate(WIN_MIN + [22, 20]) circle(r=12);
            }
            window2d();
        }
        at(PF4) circle(r=F4_RA + 0.8, $fn=96);
        at(PF3) circle(r=F3_RA + 0.8, $fn=96);
        live_clear2d();
    }
}
module w30_bl_spill() {
    difference() {
        union() {
            for (k = [0:3]) linear_extrude(2 + 1.5 * k) offset(delta=-3 * k) spill2d();
            // folds concentric about the crushed corner, tighter near the corner
            intersection() {
                linear_extrude(7.5) spill2d();
                for (i = [1:9]) let(r = 5 + 45 * pow(i / 9, 1.5))
                    translate([WIN_MIN[0], WIN_MIN[1], 0]) difference() {
                        cylinder(r=r + 0.8, h=7.5 - 0.35 * i, $fn=96);
                        translate([0, 0, -1]) cylinder(r=r - 0.8, h=10, $fn=96);
                    }
            }
        }
        for (x = [WIN_MIN[0] + 3 : 5 : WIN_MIN[0] + 50], y = [WIN_MIN[1] + 3 : 5 : WIN_MIN[1] + 50])
            translate([x, y, -1]) cylinder(d=1.8, h=3, $fn=12);
    }
}

// ---- assembly preview ------------------------------------------------------
module live_gear(p, r, flip) at(p, r, GEAR_Z) children();
module w30_assembly() {
    color("#1c1716") translate([BOARD_MIN[0], BOARD_MIN[1], -3]) cube([BOARD_MAX[0] - BOARD_MIN[0], BOARD_MAX[1] - BOARD_MIN[1], 3]);
    color("#4a3626") difference() {   // frame rebate lip (5 mm) - preview only
        translate([BOARD_MIN[0] - 12, BOARD_MIN[1] - 12, -3]) cube([BOARD_MAX[0] - BOARD_MIN[0] + 24, BOARD_MAX[1] - BOARD_MIN[1] + 24, 18]);
        translate([WIN_MIN[0], WIN_MIN[1], -5]) cube([WIN_MAX[0] - WIN_MIN[0], WIN_MAX[1] - WIN_MIN[1], 30]);
    }
    color("#3a3a3a") w30_carrier_A();
    color("#4a4a4a") w30_carrier_B();
    color("#6b4a2e") w30_island(ISLAND_A);
    color("#6b4a2e") w30_island(ISLAND_B);
    color("#6b4a2e") w30_island(ISLAND_C);
    color("#c98f7a") w30_eye_collar();
    color("#c98f7a") w30_bl_spill();
    color("silver") {
        at(P1, R1, GEAR_Z) gear_G1_driver();
        at(P2, R2, GEAR_Z) gear_G2_idler();
        at(P3, R3, GEAR_Z) gear_G3_crank();
        at(P4, R4, GEAR_Z) gear_G4_idler();
        at(P5, R5, GEAR_Z) gear_G5_intermittent();
        at(P6, R6, GEAR_Z) gear_G6_occluder();
        at(P8, R8, GEAR_Z) gear_G8_idler();
        at(P9, R9, GEAR_Z) gear_G9_idler();
        at(P10, R10, GEAR_Z) gear_G10_idler();
    }
    color("#2a2d36") at(EYE_AXIS) eye_housing_base();   // origin = eye axis; bbox == EYE_C +/- EYE_HALF
    color("#d8a898") at(LUNG_C) cylinder(r=LUNG_R, h=12);
    color("#a01818") for (v = VESSELS) for (i = [0:len(v) - 2]) hull() {
        translate([v[i][0], v[i][1], 1.5]) sphere(d=3, $fn=12);
        translate([v[i + 1][0], v[i + 1][1], 1.5]) sphere(d=3, $fn=12);
    }
    color("white") for (c = CLIPS) translate([c[0], c[1], 0]) rotate([0, 0, c[2]]) mirror([0, c[3] > 0 ? 0 : 1, 0]) w30_vessel_clip();
}

PART = "ASSEMBLY";

if (PART == "ECHO_LAYOUT") {
    echo("POS", "G1", P1);  echo("POS", "G2", P2);  echo("POS", "G3", P3);  echo("POS", "G4", P4);
    echo("POS", "G5", P5);  echo("POS", "G6", P6);  echo("POS", "G8", P8);  echo("POS", "G9", P9);
    echo("POS", "G10", P10); echo("POS", "F1", PF1); echo("POS", "F2", PF2); echo("POS", "F3", PF3);
    echo("POS", "F4", PF4); echo("POS", "G7", PG7); echo("POS", "F5", PF5);
    cube(1);
}
else if (PART == "G8") gear_G8_idler();
else if (PART == "G9") gear_G9_idler();
else if (PART == "G10") gear_G10_idler();
else if (PART == "CARRIER_A") w30_carrier_A();
else if (PART == "CARRIER_B") w30_carrier_B();
else if (PART == "ISLAND_A") w30_island(ISLAND_A);
else if (PART == "ISLAND_B") w30_island(ISLAND_B);
else if (PART == "ISLAND_C") w30_island(ISLAND_C);
else if (PART == "AXLE_PIN") w30_idler_axle_pin();
else if (PART == "VESSEL_CLIP") w30_vessel_clip_foothole();
else if (PART == "EYE_COLLAR") w30_eye_collar();
else if (PART == "BL_SPILL") w30_bl_spill();
// validation-only: fossil gears and live swept envelopes in assembly position
else if (PART == "FOSSIL_F1") fossil_placed(FOSSIL_F1);
else if (PART == "FOSSIL_F2") fossil_placed(FOSSIL_F2);
else if (PART == "FOSSIL_F3") fossil_placed(FOSSIL_F3);
else if (PART == "FOSSIL_F4") fossil_placed(FOSSIL_F4);
else if (PART == "FOSSIL_G7") fossil_placed(FOSSIL_G7);
else if (PART == "LIVE_SWEPT") for (l = LIVE) at(l[0], 0, GEAR_Z) cylinder(r=l[1], h=GEAR_THICK, $fn=96);
else w30_assembly();
