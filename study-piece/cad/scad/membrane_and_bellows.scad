// ============================================================================
// HUMAN ON DISPLAY — Phase-0 A4 Study Piece (W17)
// Silicone Membrane/Lung Master Mould + Flesh Texture Tray + Clamp Ring +
// Mini TPU Accordion Bellows + PLA Mechanical Crank Link
// ============================================================================

include <params.scad>

// 1. Combo Silicone Casting Mould:
//    Left:  Half-relief Mini Lung Dome (52 mm active dia, 14 mm deep, organic alveolar lobes)
//           with 9 mm perimeter flange shelf (pour 3 mm wall or brush-in 2 coats of PlatSil/Ecoflex!)
//    Right: 46 x 46 mm Textured Adipose Flesh Patch Tray (cast both organs in one 85 g pour!)
module membrane_master_mould() {
    mould_w = 132.0;
    mould_h = 78.0;
    mould_z = 20.0;
    lung_cx = -27.0;
    flesh_cx = 36.0;

    difference() {
        // Outer mould block with rounded corners
        translate([-mould_w/2, -mould_h/2, 0])
            cube([mould_w, mould_h, mould_z]);

        // --- CAVITY A: Mini Lung Half-Relief Dome + Flange Shelf ---
        // Perimeter flange shelf (3.5 mm deep, 70 mm OD)
        translate([lung_cx, 0, mould_z - 3.5])
            cylinder(d=LUNG_DOME_D + 2*LUNG_FLANGE_W, h=4.5);
        // Main inflated lung dome cavity (ellipsoid bowl, 52 mm dia x 14 mm deep)
        translate([lung_cx, 0, mould_z - 3.5])
            scale([1, 1, LUNG_DOME_H / (LUNG_DOME_D/2)])
                sphere(d=LUNG_DOME_D);
        // Subtle organic alveolar lobules & bronchial furrow inside the dome
        for (lob = [
            [-10,  10, 11], [11,  9, 10], [-12, -9, 10],
            [ 10, -10, 11], [ 0,  0, 13], [  0, 14,  8], [0, -14, 8]
        ]) {
            translate([lung_cx + lob[0], lob[1], mould_z - 12.5])
                scale([1, 1, 0.55])
                    sphere(r=lob[2]);
        }

        // --- CAVITY B: Adipose Flesh Patch Texture Tray (46 x 46 x 6 mm) ---
        translate([flesh_cx - 23.0, -23.0, mould_z - 6.0])
            cube([46.0, 46.0, 7.0]);
        // Organic fatty dimples/lobules recessed into tray floor
        for (gx = [-14, -4, 6, 15], gy = [-14, -4, 6, 15]) {
            r_blob = 4.2 + ((gx*gy) % 3) * 0.6;
            translate([flesh_cx + gx, gy, mould_z - 5.5])
                scale([1, 1, 0.45])
                    sphere(r=abs(r_blob));
        }

        // --- CAVITY C: 10 g Cure-Inhibition Test Well (top-right corner, 16 mm dia x 5 mm) ---
        translate([flesh_cx - 12.0, 31.0, mould_z - 5.0])
            cylinder(d=14.0, h=6.0);
    }
}

// 2. Airtight Clamping Ring + Backing Plate with 6 mm Barbed Air Nipple
//    Sandwiches the cured silicone lung flange against the backing plate with 6x M3 bolts
module membrane_clamp_ring() {
    flange_od = LUNG_DOME_D + 2*LUNG_FLANGE_W;
    ring_t = 4.0;
    bolt_r = LUNG_DOME_D/2 + LUNG_FLANGE_W/2;
    difference() {
        union() {
            cylinder(d=flange_od, h=ring_t);
            // Raised grip ridge to pinch silicone airtight without tearing
            translate([0, 0, ring_t])
                difference() {
                    cylinder(d=LUNG_DOME_D + 4.0, h=1.0);
                    translate([0, 0, -0.5]) cylinder(d=LUNG_DOME_D + 1.6, h=2.0);
                }
        }
        translate([0, 0, -1]) cylinder(d=LUNG_DOME_D, h=ring_t + 3);
        for (i = [0:5]) {
            ang = i * 60;
            translate([bolt_r*cos(ang), bolt_r*sin(ang), -1])
                cylinder(d=M3_CLEAR, h=ring_t + 3);
        }
    }
}

module membrane_backplate() {
    flange_od = LUNG_DOME_D + 2*LUNG_FLANGE_W;
    plate_t = 4.0;
    bolt_r = LUNG_DOME_D/2 + LUNG_FLANGE_W/2;
    difference() {
        union() {
            cylinder(d=flange_od, h=plate_t);
            // Barbed 6 mm air inlet nipple on rear (for 5-6 mm aquarium/silicone tubing)
            translate([0, 0, plate_t]) {
                cylinder(d=6.2, h=12.0);
                translate([0, 0, 5.0]) cylinder(d1=7.4, d2=6.0, h=3.0);
                translate([0, 0, 9.0]) cylinder(d1=7.4, d2=6.0, h=3.0);
            }
        }
        // Central air passage bore (3.5 mm)
        translate([0, 0, -1]) cylinder(d=3.5, h=plate_t + 14.0);
        // 6x M3 bolt holes matching clamp ring
        for (i = [0:5]) {
            ang = i * 60;
            translate([bolt_r*cos(ang), bolt_r*sin(ang), -1])
                cylinder(d=M3_TAP, h=plate_t + 2);
        }
    }
}

// 3. Mini Printable TPU 95A Accordion Bellows (42 deg pleats, 0.85 mm 2-wall, zero supports)
//    46 mm OD / 30 mm ID, 5 pleats -> ~20 mm stroke -> ~25-30 mL air displacement
module mini_tpu_bellows() {
    r_out = BELLOWS_OD / 2;
    r_in  = BELLOWS_ID / 2;
    pleat_h = (r_out - r_in) * 0.9; // ~42 deg wall angle (safe for A1 Mini TPU!)
    base_h = 3.5;

    difference() {
        union() {
            // Bottom mounting flange with air barb
            cylinder(r=r_out, h=base_h);
            // Stacked accordion pleats
            for (i = [0:BELLOWS_PLEATS-1]) {
                z0 = base_h + i * 2 * pleat_h;
                translate([0, 0, z0])
                    cylinder(r1=r_out, r2=r_in, h=pleat_h);
                translate([0, 0, z0 + pleat_h])
                    cylinder(r1=r_in, r2=r_out, h=pleat_h);
            }
            // Top closed cap with crank-link boss
            z_top = base_h + BELLOWS_PLEATS * 2 * pleat_h;
            translate([0, 0, z_top]) {
                cylinder(r=r_out, h=2.5);
                translate([0, 0, 2.5]) cylinder(d=10.0, h=5.0);
            }
        }
        // Hollow interior matching pleats (wall thickness = BELLOWS_WALL)
        translate([0, 0, -1]) cylinder(d=4.0, h=base_h + 2);
        for (i = [0:BELLOWS_PLEATS-1]) {
            z0 = base_h + i * 2 * pleat_h;
            translate([0, 0, z0])
                cylinder(r1=r_out - BELLOWS_WALL*1.4, r2=r_in - BELLOWS_WALL*1.4, h=pleat_h + 0.05);
            translate([0, 0, z0 + pleat_h])
                cylinder(r1=r_in - BELLOWS_WALL*1.4, r2=r_out - BELLOWS_WALL*1.4, h=pleat_h + 0.05);
        }
        // Top M3 screw hole for crank-link attachment
        z_top = base_h + BELLOWS_PLEATS * 2 * pleat_h;
        translate([0, 0, z_top + 2.5]) cylinder(d=M3_TAP, h=6.0);
    }
}

// 4. PLA Crank-to-Bellows Connecting Rod (connects G3 eccentric pin to bellows or mechanical pusher)
module mini_lung_crank_link() {
    link_len = 55.0;
    difference() {
        linear_extrude(4.5)
            hull() {
                circle(r=5.5);
                translate([link_len, 0]) circle(r=5.5);
            }
        // Fits over G3 4.6 mm eccentric pin
        translate([0, 0, -1]) cylinder(d=5.0, h=6.5);
        // Fits M3 bolt into bellows top cap (or mechanical lung dome pusher)
        translate([link_len, 0, -1]) cylinder(d=M3_CLEAR, h=6.5);
    }
}

PART = "ALL_PREVIEW";

if (PART == "MOULD") membrane_master_mould();
else if (PART == "CLAMP") membrane_clamp_ring();
else if (PART == "BACKPLATE") membrane_backplate();
else if (PART == "BELLOWS") mini_tpu_bellows();
else if (PART == "LINK") mini_lung_crank_link();
else {
    color("tan") membrane_master_mould();
    translate([-27, 80, 0]) color("dimgray") membrane_clamp_ring();
    translate([36, 80, 0]) color("gray") membrane_backplate();
    translate([100, 0, 0]) color("lightblue") mini_tpu_bellows();
    translate([100, 60, 0]) color("silver") mini_lung_crank_link();
}
