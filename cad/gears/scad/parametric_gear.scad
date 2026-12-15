// =============================================================================
// HUMAN ON DISPLAY — Parametric Involute Gear Generator (OpenSCAD)
// Worker W5 — Gear System CAD Package
//
// Produces mathematically exact ISO 53 (20 deg pressure angle) involute spur,
// helical, and herringbone gears with FDM backlash compensation, hubs,
// D-shaft motor bores, keyways, set-screws, and lightening holes/spokes.
//
// Meshing center distance: a = (z1 + z2) * module / 2 + 0.15 mm
// Paired helical/herringbone gears MUST use opposite-sign helix_angle (+20/-20).
// =============================================================================

/* [Gear Parameters] */
module_mm       = 2.0;      // Transverse module (mm): 1.5, 2.0, or 2.5
teeth           = 20;       // Tooth count (>= 10 recommended)
thickness       = 7.0;      // Face width (mm)
gear_type       = "herringbone"; // ["spur", "helical", "herringbone"]
helix_angle     = 20.0;     // Signed helix angle in degrees (+20 or -20 for mating pair)
pressure_angle  = 20.0;     // Standard ISO 20 deg
tooth_thinning  = 0.10;     // Per-gear circular tooth thinning (mm) for FDM backlash

/* [Bore & Hub] */
bore_type       = "round";  // ["round", "d_shaft", "hex"]
bore_diameter   = 4.2;      // Nominal shaft + clearance (3.2, 4.2, 5.2 idler; 3.1/4.1 press)
d_flat          = 3.6;      // Across-flat dimension for D-shaft (2.6 for N20, 3.6 for JGA25)
hub_style       = "flush";  // ["flush", "raised", "flanged"]
hub_diameter    = 12.0;
hub_height      = 12.0;
setscrew_dia    = 0.0;      // Set >0 (e.g. 3.1 for M3, 2.3 for M2.5) on raised/flanged hub
keyway_width    = 0.0;      // Set >0 to cut radial keyway slot
keyway_depth    = 0.0;

/* [Spokes / Lightening] */
spoke_style     = "holes";  // ["solid", "holes"]
n_spokes        = 5;

$fn = 48;

// Involute math helpers
function inv_rad(a_deg) = tan(a_deg) - a_deg * PI / 180;
function involute_pt(rb, t) = [
    rb * (cos(t * 180 / PI) + t * sin(t * 180 / PI)),
    rb * (sin(t * 180 / PI) - t * cos(t * 180 / PI))
];

function gear_2d_points(m, z, pa=20, thinning=0.10, steps=7) =
    let(
        rp = m * z / 2,
        rb = rp * cos(pa),
        ra = rp + m,
        rf = max(rp - 1.25 * m, 0.5 * m),
        pitch_tooth = PI * m / 2 - thinning,
        half_tp = (pitch_tooth / 2) / rp,
        half_tb = half_tp + inv_rad(pa),
        t_max = sqrt(max((ra / rb) * (ra / rb) - 1, 0.0001)),
        t_min = rf < rb ? 0 : sqrt(max((rf / rb) * (rf / rb) - 1, 0)),
        step_ang = 360 / z
    )
    [
        for (k = [0 : z - 1])
            let(c = k * step_ang)
            each concat(
                // Root leading point
                [[rf * cos(c - step_ang * 0.48), rf * sin(c - step_ang * 0.48)]],
                // Ascending flank (negative side)
                [for (i = [0 : steps])
                    let(
                        t = t_min + (t_max - t_min) * i / steps,
                        r = rb * sqrt(1 + t * t),
                        ang = c - (half_tb - (t - atan(t) * PI / 180)) * 180 / PI
                    )
                    [r * cos(ang), r * sin(ang)]
                ],
                // Descending flank (positive side)
                [for (i = [steps : -1 : 0])
                    let(
                        t = t_min + (t_max - t_min) * i / steps,
                        r = rb * sqrt(1 + t * t),
                        ang = c + (half_tb - (t - atan(t) * PI / 180)) * 180 / PI
                    )
                    [r * cos(ang), r * sin(ang)]
                ],
                // Root trailing point
                [[rf * cos(c + step_ang * 0.48), rf * sin(c + step_ang * 0.48)]]
            )
    ];

module bore_2d(d, type="round", flat=3.6, kw_w=0, kw_d=0) {
    union() {
        if (type == "d_shaft") {
            intersection() {
                circle(d = d);
                translate([-d, -d]) square([d + (flat - d/2), 2 * d]);
            }
        } else if (type == "hex") {
            circle(d = d / cos(30), $fn = 6);
        } else {
            circle(d = d);
        }
        if (kw_w > 0 && kw_d > 0) {
            translate([-kw_w/2, 0]) square([kw_w, d/2 + kw_d]);
        }
    }
}

module involute_gear(
    m = module_mm,
    z = teeth,
    h = thickness,
    type = gear_type,
    beta = helix_angle,
    pa = pressure_angle,
    thinning = tooth_thinning,
    b_type = bore_type,
    b_dia = bore_diameter,
    b_flat = d_flat,
    h_style = hub_style,
    h_dia = hub_diameter,
    h_h = hub_height,
    ss_dia = setscrew_dia,
    kw_w = keyway_width,
    kw_d = keyway_depth,
    spokes = spoke_style,
    n_sp = n_spokes
) {
    rp = m * z / 2;
    rf = max(rp - 1.25 * m, 0.5 * m);
    pts = gear_2d_points(m, z, pa, thinning);

    difference() {
        union() {
            if (type == "spur" || abs(beta) < 0.01) {
                linear_extrude(height = h) polygon(pts);
            } else if (type == "helical") {
                twist_deg = (h * tan(beta) / rp) * 180 / PI;
                linear_extrude(height = h, twist = -twist_deg, slices = max(10, ceil(abs(twist_deg))))
                    polygon(pts);
            } else if (type == "herringbone") {
                half_h = h / 2;
                twist_deg = (half_h * tan(beta) / rp) * 180 / PI;
                sl = max(8, ceil(abs(twist_deg)));
                linear_extrude(height = half_h + 0.01, twist = -twist_deg, slices = sl)
                    polygon(pts);
                translate([0, 0, h]) mirror([0, 0, 1])
                    linear_extrude(height = half_h + 0.01, twist = -twist_deg, slices = sl)
                        polygon(pts);
            }

            if ((h_style == "raised" || h_style == "flanged") && h_h > h) {
                cylinder(h = h_h, d = h_dia);
                if (h_style == "flanged") {
                    translate([0, 0, h_h - 2.0]) cylinder(h = 2.0, d = min(rf * 2 - 1.0, h_dia + 5.0));
                }
            }
        }

        // Center bore
        translate([0, 0, -1])
            linear_extrude(height = max(h, h_h) + 2)
                bore_2d(b_dia, b_type, b_flat, kw_w, kw_d);

        // Lightening holes
        if (spokes == "holes") {
            rim_in = rf - max(3.2, 1.4 * m);
            hub_out = max(h_dia / 2, b_dia / 2 + 3.0) + 2.0;
            if (rim_in - hub_out >= 5.0) {
                mid_r = (rim_in + hub_out) / 2;
                hole_r = min(0.38 * (rim_in - hub_out), 0.35 * (2 * PI * mid_r / n_sp));
                for (i = [0 : n_sp - 1]) {
                    ang = i * 360 / n_sp;
                    translate([mid_r * cos(ang), mid_r * sin(ang), -1])
                        cylinder(h = h + 2, r = hole_r);
                }
            }
        }

        // Radial set-screw hole on +X side (presses onto D-shaft flat)
        if (ss_dia > 0 && h_h > h + 2) {
            translate([0, 0, h + (h_h - h) / 2])
                rotate([0, 90, 0])
                    cylinder(h = h_dia, d = ss_dia);
        }
    }
}

// Render default preview gear
involute_gear();
