"""
W11 Hydraulics Hardware CAD — Parametric Configuration
Project: HUMAN ON DISPLAY (Bambu Lab A1 Mini, 180x180x180 mm)

Source alignment:
- Aligned with W2 fluids research (logs/workers/W2.log, 2026-12-16) AND W11 fallback spec:
  * Clear rigid mains: 12.0 mm OD (10.0 mm ID) clear acrylic tube
  * Organic vessels: 4.0 mm ID x 6.0 mm OD translucent silicone tubing
  * Pump leads: 3.0 mm ID x 5.0 mm OD silicone/BPT tubing (compatible with 4 mm barbs)
  * Peristaltic pump: accommodates both generic 60x40x40 mm AND Kamoer KPHM100 ~79x42.5x42.5 mm
- To adapt to different pipe/tube sizes (e.g. 16 mm OD mains), edit values below and re-run build_all.py.
"""

# Bambu Lab A1 Mini build volume (mm)
PRINTER_MAX_X = 180.0
PRINTER_MAX_Y = 180.0
PRINTER_MAX_Z = 180.0
SAFE_MAX_DIM = 170.0  # comfortable margin for skirt/brim

# FDM tolerances (0.4 mm nozzle, PETG / TPU 95A on Bambu A1 Mini)
FIT_SLIP = 0.25          # radial/diametral slip clearance (mm, added to diameter)
FIT_TIGHT = 0.15         # snug press-fit clearance (mm)
THREAD_CLEARANCE = 0.40  # diametral clearance for printable coarse threads (mm)
CHAMFER_STD = 1.0        # standard external industrial chamfer (mm)
ELEPHANT_CHAMFER = 0.4   # bottom-edge elephant-foot chamfer (mm)

# Pipe Highway (rigid clear acrylic/PC mains)
MAIN_PIPE_OD = 12.0      # mm (10 mm ID x 12 mm OD clear acrylic per W2 & W11)
MAIN_PIPE_ID = 10.0      # mm
HIGHWAY_RAIL_SPACING = 26.0  # centre-to-centre vertical spacing between supply & return (mm)
HIGHWAY_CLAMP_SPACING = 100.0  # nominal clamp spacing along mains (mm)

# Organic Tubing (flexible silicone vessels)
ORGANIC_TUBE_ID = 4.0    # mm
ORGANIC_TUBE_OD = 6.0    # mm

# Barbed port geometry for 4 mm ID silicone tubing (chunky, printable PETG)
BARB_BORE_ID = 2.6       # mm internal fluid bore (leaves >=0.95 mm wall at root)
BARB_ROOT_OD = 4.5       # mm valley diameter (slight stretch on 4 mm ID silicone)
BARB_CREST_OD = 5.4      # mm barb peak diameter (~35% interference on 4 mm silicone)
BARB_COUNT = 3           # 3-tier industrial sawtooth barbs
BARB_PITCH = 3.2         # mm per barb tier
JUBILEE_LAND_LEN = 9.5   # mm width for 8-12 mm mini stainless jubilee / worm-drive clamp
JUBILEE_LAND_OD = 4.8    # mm cylindrical seating land under hose clamp

# Fasteners (metric stainless — matches W4 mechanical BOM M3/M4/M5 kit)
M3_CLEAR_D = 3.4         # through-hole clearance
M3_TAP_D = 2.8           # self-tap / thread-forming hole in PETG
M3_HEAD_D = 6.2          # socket/button head clearance
M3_NUT_AF = 5.75         # captive hex nut across-flats (5.5 mm nominal + 0.25 mm)
M3_NUT_H = 2.7           # captive hex nut pocket depth

M4_CLEAR_D = 4.5         # mounting through-hole to layer plate / MDF
M4_HEAD_D = 8.2          # M4 screw head / washer clearance
M4_NUT_AF = 7.3          # captive M4 hex nut across-flats

# Backing board & cavity constraints
BOARD_THICKNESS = 12.0   # mm (9 mm MDF or 12 mm ply — bulkhead fits 6-15 mm)
REAR_CAVITY_DEPTH = 30.0 # mm available behind backing board

# Peristaltic pump envelope (fits BOTH generic 60x40x40 AND Kamoer KPHM100 79x42.5x42.5)
PUMP_CRADLE_LEN = 82.0   # accommodates up to 80 mm long pump; shorter 60 mm pumps centre cleanly
PUMP_CRADLE_W = 44.0     # accommodates 40-43 mm wide pump head/body
PUMP_CRADLE_H = 44.0     # accommodates 40-43 mm height

# Printed TPU 95A gasket wall / compression
TPU_LINER_THICK = 1.6    # mm nominal printed TPU gasket thickness
TPU_CRUSH = 0.25         # mm radial/axial compression for sealing
