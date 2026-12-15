// ============================================================================
// HUMAN ON DISPLAY — W15 HEART RIBCAGE + TAKEOVER CLAMP
// Shared Parametric Constants & Kinematic Functions
//
// Coordinate Convention (Local CAD, centered on Heart Center):
//   Origin (0, 0, 0) = Heart Center (190, 240) on Main Board front face (P0)
//   +X = right on board face (toward ratchet at local (+90, -70))
//   +Y = UP on board face (board Y_down = 240 - Y_local)
//   +Z = OUT from front face of Main Board (rear cavity is Z = -6..-36 mm)
//
// All dimensions in millimetres (mm), metric hardware (M2/M3/M4).
// ============================================================================

$fn = 48;

// --- Board & Z-Stack ---
MAIN_BOARD_T       = 6.0;    // 6 mm store-cut MDF main board (Z = -6..0)
REAR_CAVITY_DEPTH  = 30.0;   // Rear service cavity (Z = -36..-6)
BACKPLATE_T        = 5.0;    // Backplate base thickness (Z = 0..5)

// --- Heart Reference Envelope (half-relief silicone heart) ---
// ~130 mm tall (Y = -65..+65), ~92 mm wide (X = -46..+46), protrudes ~40 mm
HEART_H            = 130.0;
HEART_W            = 92.0;
HEART_D            = 40.0;   // Max protrusion (+Z) above board front face
HEART_TILT_DEG     = -14.0;  // Anatomical tilt: apex down-left (-X, -Y)

// --- Backplate Frame Geometry (fits A1 Mini 180x180x180 mm in 1 piece) ---
BP_W               = 134.0;  // X = -67 .. +67 (board X = 123..257)
BP_H               = 156.0;  // Y = -78 .. +78 (board Y = 162..318)
LEFT_RAIL_X        = -54.0;  // Left spine rail centerline (active ribs)
RIGHT_RAIL_X       = +54.0;  // Right spine rail centerline (empty mounts)
RAIL_W             = 20.0;   // Width of spine rails
CROSSBAR_W         = 14.0;   // Top & bottom crossbar height

// --- 10 Rib Mounting Stations (5 Left + 5 Right) ---
// Active ribs: L1..L4. Empty planned posts: L5 + R1..R5 (6 empty stations).
STATION_YS         = [46.0, 20.0, -6.0, -32.0, -56.0];
ACTIVE_RIB_YS      = [46.0, 20.0, -6.0, -32.0];

// --- Pivot & Rear Crank Tail Geometry ---
PIVOT_X            = LEFT_RAIL_X; // -54.0 mm
PIVOT_Z            = 12.0;        // Pivot bolt axis height above board face
TAIL_Z             = -14.0;       // Actuator bar pin axis in rear cavity
TAIL_ARM_R         = PIVOT_Z - TAIL_Z; // 26.0 mm moment arm below pivot

// --- Hardware Dimensions (FDM tolerances for Bambu A1 Mini 0.4mm nozzle) ---
M3_CLEAR_D         = 3.4;    // M3 clearance bore
M3_PILOT_D         = 2.8;    // M3 self-tap / pilot hole
M3_INSERT_D        = 4.6;    // Brass M3x5 heat-set insert bore (standard)
M3_INSERT_DEPTH    = 5.5;
M3_HEX_AF          = 5.7;    // M3 nut / hex head across-flats pocket
M3_HEAD_D          = 6.0;    // M3 socket/pan head clearance
M4_CLEAR_D         = 4.4;
M2_PILOT_D         = 1.85;   // M2 screw into 9g servo horn

// --- 9g Servo (SG90 / MG90S) Dimensions ---
SERVO_BODY_L       = 23.2;   // 22.8 mm nominal + 0.4 mm clearance
SERVO_BODY_W       = 12.6;   // 12.2 mm nominal + 0.4 mm clearance
SERVO_FLANGE_L     = 32.5;
SERVO_HOLE_PITCH   = 27.5;   // Mounting ear hole spacing
SERVO_SHAFT_OFF    = 5.9;    // Shaft offset from one end of body

// --- Rear Cavity Mechanism Layout ---
// All rear mechanism sits in Z = -34..-7 mm (inside 30 mm rear cavity)
SERVO_MOUNT_X      = -14.0;  // Local X of servo shaft in rear cavity
SERVO_MOUNT_Y      = 12.0;   // Local Y of servo shaft (well clear of pump & ratchet)
SERVO_CAM_Z        = -22.0;  // Mid-plane of dual-stage cam

ROCKER_PIVOT_X     = -36.0;  // 4:1 reduction rocker pivot
ROCKER_PIVOT_Y     = -46.0;
ROCKER_L_IN        = 44.0;   // Input arm from pivot to Cam Track A follower
ROCKER_L_OUT       = 11.0;   // Output arm from pivot to spring compliance stage (4:1)

// --- Two-Stage Single-Servo Kinematics (matches firmware behaviour.h) ---
// Firmware SERVO_RIBCAGE = ribcage_tighten * 55.0 deg:
//   Stage 1: 0.0 .. 38.5 deg -> Normal tension (ribcage_tighten 0.00..0.70)
//            Ribs close inward smoothly; takeover clamp dwells at 0.
//   Stage 2: 38.5 .. 55.0 deg -> Takeover attempt (ribcage_tighten 0.70..1.00)
//            Ribs hold near full close (+0.4 deg gentle extra); takeover clamp
//            engages via Cam Track B, pressing soft pad toward heart surface.
SERVO_STAGE1_DEG   = 38.5;
SERVO_MAX_DEG      = 55.0;

function clamp_val(v, lo, hi) = max(lo, min(hi, v));
function smoothstep(t) = let(u = clamp_val(t, 0, 1)) u * u * (3 - 2 * u);

// Cam Track A lift (mm): 0..6.4 mm over 0..38.5 deg, gentle +0.5 mm dwell to 55 deg
function cam_a_lift(sdeg) =
    (sdeg <= SERVO_STAGE1_DEG)
        ? 6.4 * smoothstep(sdeg / SERVO_STAGE1_DEG)
        : 6.4 + 0.5 * smoothstep((sdeg - SERVO_STAGE1_DEG) / (SERVO_MAX_DEG - SERVO_STAGE1_DEG));

// Cam Track B lift (mm): 0 mm dwell over 0..38.5 deg, 0..7.5 mm pull over 38.5..55 deg
function cam_b_lift(sdeg) =
    (sdeg <= SERVO_STAGE1_DEG)
        ? 0.0
        : 7.5 * smoothstep((sdeg - SERVO_STAGE1_DEG) / (SERVO_MAX_DEG - SERVO_STAGE1_DEG));

// Actuator bar X displacement (mm) via 4:1 rocker (negative X = pulls tail left -> closes ribs)
function bar_disp_x(sdeg) = -(cam_a_lift(sdeg) / (ROCKER_L_IN / ROCKER_L_OUT));

// Rib closing rotation angle (degrees, positive = tips close inward toward -Z / heart)
function rib_close_deg(sdeg) = atan2(-bar_disp_x(sdeg), TAIL_ARM_R);

// Takeover clamp lever downward rotation (degrees, positive = presses pad toward heart)
function clamp_press_deg(sdeg) = 19.0 * (cam_b_lift(sdeg) / 7.5);
