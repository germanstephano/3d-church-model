"""Build the church 3D model (sketch layout, 362 seats, 1.2m rows) from Stephano's plan.

Outputs (goal files/):
  church-3d-second-floor.glb   - downloadable 3D file
  church-3d-416-seats.html  - phone-safe interactive viewer (single file)
  view-gallery-aerial.png / view-gallery-interior.png - still renders
Coordinates: x = altar wall -> rear wall (m), y = up, z = across width (0..21.55).
"""
import json, math, struct, os
import numpy as np
from PIL import Image, ImageDraw

OUT = os.path.expanduser("~/workspace/goals/church-3d-model-with-seating-layout/files")
os.makedirs(OUT, exist_ok=True)

HALL_L, HALL_W, STAGE_D = 25.375, 21.55, 6.15
ANC_X0, ANC_X1 = -6.45, -1.725          # ancillary block
WALL_H = 10.8                             # assumed (gallery plan sent, no section/elevations)
GAL_Y = 3.6                               # first floor gallery level, assumed
GAL2_Y = 7.2                              # second floor gallery level (replica of first)
CUT_H = 1.1                               # cutaway wall height

# palette (linear-ish sRGB values 0..1)
C = {
    "wall": (0.18, 0.40, 0.74), "wall_ext": (0.11, 0.29, 0.60), "block": (0.78, 0.85, 0.93),
    "floor": (0.78, 0.76, 0.72), "floor_anc": (0.82, 0.80, 0.76),
    "stage": (0.62, 0.44, 0.28), "stage_front": (0.45, 0.31, 0.19),
    "carpet": (0.45, 0.13, 0.18), "aisle": (0.70, 0.68, 0.64),
    "teal": (0.10, 0.34, 0.82), "teal_dark": (0.07, 0.25, 0.64),
    "shell": (0.10, 0.10, 0.11), "wood": (0.72, 0.48, 0.26),
    "gold": (0.85, 0.65, 0.25), "glass": (0.62, 0.85, 0.95),
    "column": (0.16, 0.46, 0.92), "ground": (0.72, 0.76, 0.68),
    "white": (0.97, 0.96, 0.94), "slat": (0.55, 0.38, 0.23),
    "black": (0.07, 0.07, 0.08), "chrome": (0.75, 0.77, 0.80),
    "red": (0.62, 0.10, 0.14), "brass": (0.83, 0.62, 0.22),
    "orange": (0.85, 0.42, 0.12), "purple": (0.35, 0.18, 0.48),
    "roof": (0.05, 0.24, 0.62), "roof_rib": (0.16, 0.42, 0.82),
    "skin1": (0.36, 0.22, 0.14), "skin2": (0.48, 0.31, 0.20), "skin3": (0.28, 0.17, 0.11),
    "cloth1": (0.85, 0.30, 0.25), "cloth2": (0.95, 0.80, 0.25), "cloth3": (0.20, 0.65, 0.35),
    "cloth4": (0.95, 0.95, 0.95), "cloth5": (0.55, 0.25, 0.65), "cloth6": (0.95, 0.55, 0.20),
    "cloth7": (0.15, 0.55, 0.75), "cloth8": (0.85, 0.45, 0.65), "hair": (0.08, 0.06, 0.05),
}

boxes = []   # dict(cx,cy,cz,sx,sy,sz,color,rz,ry,group) rz=tilt about z, ry=yaw
cyls = []    # dict(cx,cz,r,y0,y1,color,group)

def box(cx, cy, cz, sx, sy, sz, color, rz=0.0, ry=0.0, rx=0.0, group="building"):
    boxes.append(dict(cx=cx, cy=cy, cz=cz, sx=sx, sy=sy, sz=sz,
                      color=color, rz=rz, ry=ry, rx=rx, group=group))

def wall_x(x0, x1, z, h, color="wall", group="upper", t=0.225, y0=0.0):
    """Wall running along x at fixed z, split lower/upper for cutaway."""
    if y0 < CUT_H:
        box((x0+x1)/2, (y0+min(h, CUT_H))/2, z, x1-x0, min(h, CUT_H)-y0, t, color, group="lower")
    if h > CUT_H:
        box((x0+x1)/2, (max(y0, CUT_H)+h)/2, z, x1-x0, h-max(y0, CUT_H), t, color, group=group)

def wall_z(z0, z1, x, h, color="wall", group="upper", t=0.225, y0=0.0):
    if y0 < CUT_H:
        box(x, (y0+min(h, CUT_H))/2, (z0+z1)/2, t, min(h, CUT_H)-y0, z1-z0, color, group="lower")
    if h > CUT_H:
        box(x, (max(y0, CUT_H)+h)/2, (z0+z1)/2, t, h-max(y0, CUT_H), z1-z0, color, group=group)

# ---------- ground + floors ----------
box(9.5, -0.16, HALL_W/2, 46, 0.1, 36, "ground", group="ground")
box(HALL_L/2, -0.05, HALL_W/2, HALL_L+0.45, 0.1, HALL_W+0.45, "floor")
box((ANC_X0+ANC_X1)/2, -0.05, HALL_W/2, ANC_X1-ANC_X0+0.45, 0.1, HALL_W+0.45, "floor_anc")
box(-0.86, -0.05, HALL_W/2, 1.725, 0.1, HALL_W+0.45, "aisle")  # corridor

# walkways from Stephano's sketch: two 1m longitudinal walkways + 2.5m cross walkway
for z0, z1 in [(5.015, 6.015), (15.535, 16.535)]:
    box((STAGE_D+HALL_L)/2, 0.012, (z0+z1)/2, HALL_L-STAGE_D, 0.024, z1-z0, "aisle")
box((14.17+16.67)/2, 0.014, HALL_W/2, 2.5, 0.028, HALL_W, "carpet")  # cross walkway at entrances

# ---------- stage ----------
box(STAGE_D/2, 0.3, HALL_W/2, STAGE_D, 0.6, HALL_W, "stage")
box(STAGE_D+0.03, 0.3, HALL_W/2, 0.06, 0.6, HALL_W, "stage_front")
for i in range(3):  # centre steps
    box(STAGE_D+0.15+i*0.3, 0.45-i*0.15, HALL_W/2, 0.3, 0.9-i*0.3, 1.66, "stage_front")
for zc in (2.0, HALL_W-2.0):  # side steps
    for i in range(3):
        box(STAGE_D+0.15+i*0.3, 0.45-i*0.15, zc, 0.3, 0.9-i*0.3, 1.2, "stage_front")

# backdrop wall + wood slats + cross (assumed finish, no elevations sent)
wall_z(0, HALL_W, -0.11, WALL_H, group="backdrop")
for i in range(25):
    z = HALL_W/2 - 3.0 + i*0.25
    box(0.06, 5.7, z, 0.08, 10.2, 0.12, "slat", group="backdrop")
box(0.22, 8.55, HALL_W/2, 0.08, 1.9, 0.16, "gold", group="backdrop")
box(0.22, 8.88, HALL_W/2, 0.08, 0.16, 1.05, "gold", group="backdrop")

# pulpit + altar table
box(3.4, 1.25, HALL_W/2, 0.55, 1.3, 0.75, "wood", group="furniture")
box(3.32, 1.95, HALL_W/2, 0.7, 0.08, 0.9, "stage_front", rz=0.18, group="furniture")
box(1.7, 1.02, HALL_W/2, 0.8, 0.85, 2.4, "white", group="furniture")

# ---------- hall walls ----------
# side walls with entrance gaps x 15.0..16.8 (lower part), glass doors
for z in (0.0, HALL_W):
    wall_x(0, 15.0, z, WALL_H)
    wall_x(16.8, HALL_L, z, WALL_H)
    wall_x(15.0, 16.8, z, WALL_H, y0=2.4)          # lintel above door
    box(15.45, 1.2, z, 0.85, 2.4, 0.06, "glass", group="lower")
    box(16.35, 1.2, z, 0.85, 2.4, 0.06, "glass", group="lower")
    # high louvre/window strips between bays (assumed)
    for bx in (2.5, 7.6, 12.7, 20.3, 23.0):
        for wy in (2.0, 5.7, 9.3):
            zo = z + (-0.14 if z == 0 else 0.14)
            box(bx, wy, zo, 3.7, 2.0, 0.05, "white", group="upper")       # frame
            box(bx, wy, zo + (-0.02 if z == 0 else 0.02), 3.5, 1.85, 0.05, "glass", group="upper")
            for mx in (-1.17, 0.0, 1.17):                                  # mullions
                box(bx+mx, wy, zo + (-0.05 if z == 0 else 0.05), 0.07, 1.85, 0.05, "white", group="upper")
            box(bx, wy, zo + (-0.05 if z == 0 else 0.05), 3.5, 0.07, 0.05, "white", group="upper")
    # pilasters at bay lines
    for bx in (5.075, 10.15, 15.225, 20.3):
        box(bx, WALL_H/2, z + (0.16 if z == 0 else -0.16), 0.45, WALL_H, 0.32, "wall_ext", group="upper")
wall_z(0, HALL_W, HALL_L+0.11, WALL_H)             # rear wall
for bz in (4.0, 8.0, 13.55, 17.55):               # rear windows (assumed)
    for wy in (2.0, 5.7, 9.3):
        box(HALL_L+0.0, wy, bz, 0.05, 2.0, 2.9, "white", group="upper")
        box(HALL_L+0.03, wy, bz, 0.05, 1.85, 2.7, "glass", group="upper")
        for mz in (-0.9, 0.0, 0.9):
            box(HALL_L+0.06, wy, bz+mz, 0.05, 1.85, 0.07, "white", group="upper")

for bz in (4.0, 8.0, 13.55, 17.55):               # ancillary back windows
    for wy in (2.0, 5.7, 9.3):
        box(ANC_X0-0.02, wy, bz, 0.05, 2.0, 2.9, "white", group="upper")
        box(ANC_X0-0.05, wy, bz, 0.05, 1.85, 2.7, "glass", group="upper")
        for mz in (-0.9, 0.0, 0.9):
            box(ANC_X0-0.08, wy, bz+mz, 0.05, 1.85, 0.07, "white", group="upper")

# blockwork courses: mortar lines up the blue exterior walls
for i in range(1, 24):
    y = i * 0.45
    for z in (-0.13, HALL_W+0.13):
        box(HALL_L/2, y, z, HALL_L, 0.035, 0.04, "block", group="upper")
    box(HALL_L+0.24, y, HALL_W/2, 0.04, 0.035, HALL_W, "block", group="upper")
    box(ANC_X0-0.13, min(y, 10.0), HALL_W/2, 0.04, 0.035, HALL_W, "block", group="upper")

# columns (plan circles): rows inset 5.325, bays 5.075
for cx in (10.15, 15.225, 20.3):
    for cz in (5.325, 16.225):
        cyls.append(dict(cx=cx, cz=cz, r=0.24, y0=0, y1=WALL_H, color="column", group="columns"))
cyls.append(dict(cx=20.3, cz=HALL_W/2, r=0.24, y0=0, y1=WALL_H, color="column", group="columns"))

# ---------- ancillary block ----------
AH = 10.2
wall_z(0, HALL_W, ANC_X0, AH)                      # back wall
wall_x(ANC_X0, ANC_X1, 0, AH)
wall_x(ANC_X0, ANC_X1, HALL_W, AH)
wall_z(0, HALL_W, ANC_X1, AH)                      # corridor-side wall
for z in (2.075, 3.2, 9.425, 12.175, 16.6, 18.325):   # room partitions (low, cutaway)
    box((ANC_X0+ANC_X1)/2, 0.55, z, ANC_X1-ANC_X0, 1.1, 0.15, "wall", group="lower")
# ancillary upper floors: slab + meeting room / WC partitions, both levels
for gy in (GAL_Y, GAL2_Y):
    box((ANC_X0+ANC_X1)/2, gy-0.15, HALL_W/2, ANC_X1-ANC_X0, 0.3, HALL_W, "floor_anc", group="gallery")
    for z in (3.2, 9.425, 12.175, 18.325):
        box((ANC_X0+ANC_X1)/2, gy+0.55, z, ANC_X1-ANC_X0, 1.1, 0.15, "wall", group="lower")
# stair hints: stepped blocks in both stair rooms
for z0 in (0.15, HALL_W-1.95):
    for i in range(9):
        box(ANC_X0+0.45+i*0.48, 0.09+i*0.09, z0+0.9, 0.48, 0.18+i*0.18, 1.8, "aisle", group="lower")


# ---------- first floor gallery (temp02.pdf) ----------
# U-shaped gallery: rear gallery x20.3..25.375 full width, side galleries
# 5.325m wide from x10.15, and 1.5m side strips from the stage end to x10.15.
def slab(x0, x1, z0, z1, gy):
    box((x0+x1)/2, gy-0.15, (z0+z1)/2, x1-x0, 0.3, z1-z0, "floor", group="gallery")
def rail_x(x0, x1, z, gy):   # balustrade along x at fixed z
    box((x0+x1)/2, gy+0.55, z, x1-x0, 1.0, 0.05, "glass", group="gallery")
    box((x0+x1)/2, gy+1.09, z, x1-x0, 0.07, 0.14, "wood", group="gallery")
def rail_z(z0, z1, x, gy):   # balustrade along z at fixed x
    box(x, gy+0.55, (z0+z1)/2, 0.05, 1.0, z1-z0, "glass", group="gallery")
    box(x, gy+1.09, (z0+z1)/2, 0.14, 0.07, z1-z0, "wood", group="gallery")
for gy in (GAL_Y, GAL2_Y):   # first floor + replicated second floor
    slab(20.3, HALL_L, 0, HALL_W, gy)                       # rear gallery
    slab(10.15, 20.3, 0, 5.325, gy); slab(10.15, 20.3, 16.225, HALL_W, gy)   # side galleries
    slab(0, 10.15, 0, 1.5, gy); slab(0, 10.15, HALL_W-1.5, HALL_W, gy)       # side strips
    rail_z(5.325, 16.225, 20.3, gy)                          # rear gallery front edge
    rail_x(10.15, 20.3, 5.325, gy); rail_x(10.15, 20.3, 16.225, gy)   # side gallery edges
    rail_z(1.5, 5.325, 10.15, gy); rail_z(16.225, HALL_W-1.5, 10.15, gy)  # step edges
    rail_x(0, 10.15, 1.5, gy); rail_x(0, 10.15, HALL_W-1.5, gy)  # side strip edges

# external stair lobbies at the rear corners (5125 x 3000 on plan)
for side in (-1, 1):
    z_wall = 0.0 if side < 0 else HALL_W
    z_out = z_wall + side * 3.0
    zc = (z_wall + z_out) / 2
    wall_x(20.25, 25.55, z_out, 10.2)
    wall_z(min(z_wall, z_out), max(z_wall, z_out), 25.55, 10.2)
    box(22.9, -0.05, zc, 5.5, 0.1, 3.2, "floor_anc")
    for base_y in (0.0, GAL_Y):   # stair flights to first and second floors
        for i in range(18):
            box(25.15 - i*0.26, base_y + 0.1 + i*0.1, zc + side*0.65, 0.28, 0.2 + i*0.2, 1.5, "aisle", group="lower")
    for gy in (GAL_Y, GAL2_Y):
        box(20.55, gy+1.1, z_wall, 0.95, 2.2, 0.07, "glass", group="upper")  # gallery entrance door

# media box at the FRONT of the rear gallery (Stephano: media in front of
# the first-floor congregation, congregation behind it), centre, flanked by
# chair blocks, overlooking the void and stage.
box(20.98, GAL_Y+0.45, HALL_W/2, 0.85, 0.9, 3.9, "black", group="furniture")       # media desk
box(20.98, GAL_Y+0.93, HALL_W/2, 0.95, 0.06, 4.0, "shell", group="furniture")
for dz in (-1.25, 0.0, 1.25):                                                      # monitors facing operators
    box(20.74, GAL_Y+1.25, HALL_W/2+dz, 0.06, 0.55, 0.95, "black", group="furniture")
    box(20.78, GAL_Y+1.25, HALL_W/2+dz, 0.03, 0.46, 0.86, "glass", group="furniture")
box(20.62, GAL_Y+1.45, HALL_W/2, 0.55, 0.28, 0.30, "black", group="furniture")    # camera at gallery edge
for ry in (0.0, 2.1, 4.2):
    box(20.62, GAL_Y+0.65, HALL_W/2, 0.05, 1.35, 0.05, "chrome", rz=0.32, ry=ry, group="furniture")
for dz in (-1.0, 1.0):                                                             # operator chairs behind desk
    box(21.62, GAL_Y+0.28, HALL_W/2+dz, 0.45, 0.08, 0.45, "shell", group="furniture")
    box(21.62, GAL_Y+0.14, HALL_W/2+dz, 0.08, 0.28, 0.08, "chrome", group="furniture")
# glass booth enclosure: sides + back, open toward the stage
for z in (HALL_W/2-2.05, HALL_W/2+2.05):
    box(21.20, GAL_Y+0.55, z, 1.5, 1.1, 0.05, "glass", group="gallery")
    box(21.20, GAL_Y+1.13, z, 1.5, 0.06, 0.12, "wood", group="gallery")
box(21.95, GAL_Y+0.55, HALL_W/2, 0.05, 1.1, 4.1, "glass", group="gallery")
box(21.95, GAL_Y+1.13, HALL_W/2, 0.12, 0.06, 4.1, "wood", group="gallery")


# ---------- blue pitched roof over hall + ancillary block ----------
# ridge along the length at y13.3, eaves y10.7 with overhangs, blue sheets
# with ribs, gable ends, ridge cap and a gold cross on the front gable.
import math as _m
_slope = _m.atan2(2.6, 11.475)
for sgn, zc in ((-1, HALL_W/4 - 0.35), (1, 3*HALL_W/4 + 0.35)):
    box(9.55, 12.0, zc, 33.1, 0.18, 11.95, "roof", rx=sgn*_slope, group="upper")
    for i in range(27):   # roof sheet ribs
        box(-6.6 + i*1.27, 12.06, zc, 0.09, 0.10, 11.95, "roof_rib", rx=sgn*_slope, group="upper")
box(9.55, 13.36, HALL_W/2, 33.2, 0.22, 0.55, "roof_rib", group="upper")   # ridge cap
for z in (-0.72, HALL_W+0.72):                                            # eaves fascia
    box(9.55, 10.62, z, 33.1, 0.34, 0.12, "white", group="upper")
for gx in (-6.56, HALL_L+0.11):                                           # gable ends (stepped)
    for i in range(7):
        y = 11.0 + i*0.38
        w = HALL_W * max(0.05, 1 - (y-10.8)/2.75)
        box(gx, y, HALL_W/2, 0.225, 0.40, w, "wall", group="upper")
box(-6.85, 12.55, HALL_W/2, 0.10, 1.15, 0.14, "gold", group="upper")     # front gable cross
box(-6.85, 12.72, HALL_W/2, 0.10, 0.14, 0.70, "gold", group="upper")
for side in (-1, 1):   # blue shed roofs over the stair lobbies
    zc = -1.5 if side < 0 else HALL_W+1.5
    box(22.9, 10.42, zc, 5.9, 0.16, 3.6, "roof", rx=side*0.10, group="upper")

# ---------- chairs ----------
# chair template: (dx, dy, dz, sx, sy, sz, color, rz) facing -x, origin at chair centre, floor y=0
CHAIR = [
    (0.10, 0.025, 0, 0.44, 0.05, 0.36, "shell", 0),          # pedestal base
    (0.12, 0.22, 0, 0.14, 0.36, 0.18, "shell", 0),           # pedestal
    (-0.06, 0.415, 0, 0.52, 0.07, 0.52, "shell", 0),         # seat shell
    (-0.08, 0.48, 0, 0.48, 0.09, 0.47, "teal", 0),           # seat cushion
    (0.27, 0.72, 0, 0.07, 0.60, 0.54, "shell", -0.14),       # back shell
    (0.205, 0.73, 0, 0.09, 0.56, 0.47, "teal", -0.14),       # back cushion
    (-0.02, 0.65, -0.265, 0.48, 0.04, 0.07, "wood", 0),      # arm L
    (-0.02, 0.65, 0.265, 0.48, 0.04, 0.07, "wood", 0),       # arm R
    (0.14, 0.54, -0.265, 0.07, 0.20, 0.05, "shell", 0),
    (0.14, 0.54, 0.265, 0.07, 0.20, 0.05, "shell", 0),
]
chair_positions = []  # (cx, floor_y, cz, yaw) yaw 0 = facing altar (-x), pi = facing congregation

# Stephano's sketch layout: 3 chair blocks (8/17/8) split by 1m walkways,
# 2.5m clear in front of the altar, 2.5m cross walkway at the side entrances,
# rear walkway behind the last row. Rows at 1.20m pitch for easy passing (480mm clear).
BLOCKS = [(0.535, 8), (6.015, 17), (16.535, 8)]  # (z_start, n); walkways 5.015-6.015, 15.535-16.535
FRONT_ROWS, REAR_ROWS = 5, 6
first_front = STAGE_D + 2.50                       # 2.5m from stage front
rear_first = first_front + 4*1.20 + 0.72 + 2.50    # front block + 2.5m cross walkway
for section_start, n_rows in [(first_front, FRONT_ROWS), (rear_first, REAR_ROWS)]:
    for r in range(n_rows):
        cx = section_start + 0.36 + r * 1.20
        for z0, n in BLOCKS:
            for c in range(n):
                cz = z0 + 0.28 + c * 0.56
                if abs(cx - 20.3) < 0.45 and abs(cz - HALL_W/2) < 0.45:
                    continue  # centre column stands here
                chair_positions.append((cx, 0.0, cz, 0.0))
assert len(chair_positions) == 362, len(chair_positions)

# choir chairs on stage facing the pulpit (sideways toward altar centre),
# 4 columns x 6 rows, respaced so chair depth runs toward the pulpit
for c in range(4):
    for r in range(6):
        chair_positions.append((1.45 + c * 0.95, 0.6, 1.35 + r * 1.05, math.pi / 2, "red"))  # red choir seats

# gallery chairs, moderate layout for movement (Stephano's choice):
# rear gallery 7/15/7 blocks, 1.65m walkways, media box in front of
# the centre block with congregation behind it; side galleries 7 rows x 6 facing
# the stage, 1.6m wall walkway, 1.35m row pitch, replicated on the
# second floor without the media box. 156 + 171 gallery seats.
GAL_BLOCKS = [(1.0, 7), (6.575, 15), (16.63, 7)]
for gy, has_media in ((GAL_Y, True), (GAL2_Y, False)):
    for bi, (z0, n) in enumerate(GAL_BLOCKS):
        # seats either side of the media box in front (chairs across the
        # front on the second floor, where there is no media box), a cross
        # walkway behind, then chairs behind the walkway
        rows = [22.90 + 0.36, 22.90 + 0.36 + 1.25]
        if bi != 1 or not has_media:
            rows = [21.00] + rows
        for cx in rows:
            for c in range(n):
                cz = z0 + 0.28 + c * 0.56
                chair_positions.append((cx, gy, cz, 0.0))
    for side in (-1, 1):   # side galleries, both levels
        for r in range(7):
            cx = 11.0 + r * 1.35
            for c in range(6):
                cz = 1.90 + c * 0.56 if side < 0 else HALL_W - 1.90 - c * 0.56
                chair_positions.append((cx, gy, cz, 0.0))

# ---- church band instruments where the 6 stage seats were (z 15..21 side) ----
SY = 0.6  # stage top
def B(cx, cy, cz, sx, sy, sz, col, rz=0.0, ry=0.0):
    box(cx, cy, cz, sx, sy, sz, col, rz=rz, ry=ry, group="furniture")
def CY(cx, cz, r, y0, y1, col):
    cyls.append(dict(cx=cx, cz=cz, r=r, y0=y0, y1=y1, color=col, group="furniture"))

# drum kit (back corner)
B(1.70, SY+0.34, 19.60, 0.46, 0.68, 0.68, "red")                    # bass drum
B(1.95, SY+0.34, 19.60, 0.05, 0.56, 0.56, "white")                  # bass drum head
CY(1.78, 19.38, 0.17, SY+0.72, SY+0.95, "red")                      # rack tom 1
CY(1.78, 19.82, 0.19, SY+0.72, SY+0.95, "red")                      # rack tom 2
CY(1.78, 19.38, 0.17, SY+0.95, SY+0.98, "white")
CY(1.78, 19.82, 0.19, SY+0.95, SY+0.98, "white")
CY(2.38, 18.85, 0.20, SY+0.55, SY+0.72, "chrome")                   # snare
B(2.38, SY+0.27, 18.85, 0.05, 0.55, 0.05, "chrome")                 # snare stand
CY(2.35, 20.42, 0.22, SY+0.18, SY+0.62, "red")                      # floor tom
CY(2.35, 20.42, 0.22, SY+0.62, SY+0.65, "white")
for cx, cz, r, h in [(1.15, 18.72, 0.20, 1.02), (1.18, 20.52, 0.25, 1.42), (2.52, 19.95, 0.27, 1.22)]:
    B(cx, SY+h/2, cz, 0.04, h, 0.04, "chrome")                       # cymbal stands
    CY(cx, cz, r, SY+h, SY+h+0.025, "brass")                         # hi-hat / crash / ride
CY(1.05, 19.60, 0.19, SY+0.52, SY+0.60, "black")                    # drum throne
B(1.05, SY+0.26, 19.60, 0.05, 0.52, 0.05, "chrome")

# keyboard on X-stand (centre of band area)
B(3.70, SY+0.84, 17.45, 0.40, 0.13, 1.38, "black")
B(3.76, SY+0.92, 17.45, 0.24, 0.03, 1.22, "white")                  # keys
B(3.52, SY+0.92, 17.45, 0.10, 0.035, 1.22, "shell")                 # black keys strip
for cz in (16.95, 17.95):
    B(3.70, SY+0.40, cz, 0.05, 0.95, 0.05, "chrome", rz=0.55)
    B(3.70, SY+0.40, cz, 0.05, 0.95, 0.05, "chrome", rz=-0.55)
B(3.05, SY+0.30, 17.45, 0.42, 0.09, 0.85, "black")                  # keyboard bench
for dz in (-0.32, 0.32):
    B(3.05, SY+0.14, 17.45+dz, 0.36, 0.28, 0.05, "chrome")

# lead + bass guitars on stands
for cz, col, neck in [(16.35, "orange", 0.72), (15.55, "purple", 0.88)]:
    B(4.72, SY+0.42, cz, 0.09, 0.52, 0.40, col, rz=0.16)            # body
    B(4.66, SY+0.72, cz, 0.09, 0.34, 0.30, col, rz=0.16)            # upper bout
    B(4.56, SY+0.95+neck/2-0.30, cz, 0.05, neck, 0.075, "wood", rz=0.16)  # neck
    B(4.47, SY+0.72+neck, cz, 0.05, 0.20, 0.09, "black", rz=0.16)   # headstock
    B(4.78, SY+0.10, cz-0.16, 0.30, 0.04, 0.04, "black", ry=0.5)    # stand feet
    B(4.78, SY+0.10, cz+0.16, 0.30, 0.04, 0.04, "black", ry=-0.5)

# conga drums (front corner)
for cz, r in [(19.95, 0.20), (20.48, 0.18)]:
    CY(4.95, cz, r, SY+0.06, SY+0.78, "wood")
    CY(4.95, cz, r, SY+0.78, SY+0.82, "white")
    CY(4.95, cz, r+0.02, SY+0.02, SY+0.08, "chrome")

# amplifier + monitor wedges
B(2.05, SY+0.34, 15.55, 0.46, 0.68, 0.72, "black")
B(2.30, SY+0.32, 15.55, 0.04, 0.52, 0.58, "shell")
for cz in (16.45, 19.85):
    B(5.68, SY+0.20, cz, 0.42, 0.40, 0.58, "black", rz=0.45)

# microphone stands at the front of the band area
for cz in (17.65, 19.25):
    CY(5.35, cz, 0.17, SY+0.01, SY+0.05, "black")
    B(5.35, SY+0.78, cz, 0.035, 1.52, 0.035, "chrome")
    B(5.42, SY+1.58, cz, 0.22, 0.07, 0.07, "black", rz=-0.5)

def add_chair(cx, fy, cz, yaw, variant=None):
    cs, sn = math.cos(yaw), math.sin(yaw)
    for dx, dy, dz, sx, sy, sz, col, rz in CHAIR:
        # yaw about y: x' = dx*cos + dz*sin ; z' = -dx*sin + dz*cos (yaw=pi flips both)
        wx = cx + dx * cs + dz * sn
        wz = cz - dx * sn + dz * cs
        if variant == "red" and col == "teal":
            col = "red"
        box(wx, fy + dy, wz, sx, sy, sz, col, rz=rz * cs, ry=yaw, group="chairs")

for p in chair_positions:
    add_chair(*p)


# ---------- people in the church (removed at Stephano's request) ----------
SHOW_PEOPLE = False
# Seated congregation/choir (about two-thirds of seats filled, varied
# clothing), pastor at the pulpit, band members, media operators, ushers.
import random as _rnd
_rng = _rnd.Random(20261228)
_SKINS = ["skin1", "skin2", "skin3"]
_CLOTH = [f"cloth{i}" for i in range(1, 9)]
def _person(cx, fy, cz, yaw, seated=True):
    if not SHOW_PEOPLE:
        return
    skin, cloth = _rng.choice(_SKINS), _rng.choice(_CLOTH)
    cs, sn = math.cos(yaw), math.sin(yaw)
    def part(dx, dy, dz, sx, sy, sz, col):
        box(cx + dx*cs + dz*sn, fy + dy, cz - dx*sn + dz*cs, sx, sy, sz, col,
            ry=yaw, group="people")
    if seated:
        part(0.08, 0.82, 0, 0.30, 0.62, 0.44, cloth)          # torso
        part(0.02, 1.30, 0, 0.23, 0.27, 0.23, skin)           # head
        part(0.04, 1.45, 0, 0.25, 0.08, 0.25, "hair")         # hair
        for dz in (-0.12, 0.12):
            part(-0.22, 0.50, dz, 0.46, 0.15, 0.17, "shell")  # thighs
            part(-0.43, 0.24, dz, 0.14, 0.46, 0.15, "shell")  # shins
        for dz in (-0.29, 0.29):
            part(-0.04, 0.78, dz, 0.13, 0.52, 0.12, cloth)    # arms
    else:
        part(0, 1.05, 0, 0.30, 0.72, 0.44, cloth)             # torso
        part(0, 1.62, 0, 0.23, 0.27, 0.23, skin)              # head
        part(0.02, 1.77, 0, 0.25, 0.08, 0.25, "hair")
        for dz in (-0.12, 0.12):
            part(0, 0.38, dz, 0.17, 0.76, 0.17, "shell")      # legs
        for dz in (-0.29, 0.29):
            part(0, 1.02, dz, 0.13, 0.62, 0.12, cloth)        # arms
people_count = 0
for pos in chair_positions:
    cx, fy, cz, yaw = pos[:4]
    if _rng.random() < 0.68:
        _person(cx, fy, cz, yaw, seated=True)
_person(3.85, 0.6, HALL_W/2, math.pi, seated=False)   # pastor at pulpit
for (px, pz) in [(1.05, 19.60), (3.05, 17.45)]:                          # drummer, keyboardist
    _person(px, 0.6, pz, math.pi, seated=True)
for (px, pz) in [(4.95, 16.35), (4.95, 15.55), (5.35, 17.65), (5.35, 19.25)]:  # guitarists, singers
    _person(px, 0.6, pz, math.pi, seated=False)
for dz in (-1.0, 1.0):                                                   # media operators
    _person(21.62, GAL_Y, HALL_W/2+dz, 0.0, seated=True)
for (px, pz) in [(15.6, 5.5), (15.6, 16.0), (23.8, 5.5), (23.8, 16.0)]:  # ushers in walkways
    _person(px, 0.0, pz, 0.0, seated=False)
print(f"people={people_count}")

print(f"boxes={len(boxes)} cyls={len(cyls)} chairs={len(chair_positions)} (362 ground + 156 first floor + 171 second floor + 24 choir)")

# ---------- geometry expansion ----------
CENTER = np.array([9.46, 0.0, HALL_W / 2])
FACES = [(0, 1, 2, 3), (5, 4, 7, 6), (4, 0, 3, 7), (1, 5, 6, 2), (3, 2, 6, 7), (4, 5, 1, 0)]

def box_tris(b):
    hx, hy, hz = b["sx"]/2, b["sy"]/2, b["sz"]/2
    corners = np.array([[x, y, z] for x in (-hx, hx) for y in (-hy, hy) for z in (-hz, hz)], float)
    # index: x*4 + y*2 + z  -> remap to face table order below
    idx = {(x, y, z): i for i, (x, y, z) in enumerate(
        [(x, y, z) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)])}
    quads = [((-1,-1,-1),(-1,1,-1),(-1,1,1),(-1,-1,1)),   # -x
             ((1,-1,1),(1,1,1),(1,1,-1),(1,-1,-1)),       # +x
             ((-1,-1,1),(1,-1,1),(1,-1,-1),(-1,-1,-1)),   # -y
             ((-1,1,-1),(1,1,-1),(1,1,1),(-1,1,1)),       # +y
             ((-1,-1,1),(-1,1,1),(1,1,1),(1,-1,1)),       # +z
             ((1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,-1))]   # -z
    cz_, sz_ = math.cos(b["rz"]), math.sin(b["rz"])
    cy_, sy_ = math.cos(b["ry"]), math.sin(b["ry"])
    cx_, sx_ = math.cos(b.get("rx", 0.0)), math.sin(b.get("rx", 0.0))
    Rz = np.array([[cz_, -sz_, 0], [sz_, cz_, 0], [0, 0, 1]])
    Ry = np.array([[cy_, 0, sy_], [0, 1, 0], [-sy_, 0, cy_]])
    Rx = np.array([[1, 0, 0], [0, cx_, -sx_], [0, sx_, cx_]])
    R = Ry @ Rz @ Rx
    pts = corners @ R.T + np.array([b["cx"], b["cy"], b["cz"]])
    tris = []
    for q in quads:
        p = [pts[idx[c]] for c in q]
        n = np.cross(p[1]-p[0], p[2]-p[1]); n = n / (np.linalg.norm(n) + 1e-12)
        tris.append((p[0], p[1], p[2], n)); tris.append((p[0], p[2], p[3], n))
    return tris

def cyl_tris(c, seg=16):
    tris = []
    for i in range(seg):
        a0, a1 = 2*math.pi*i/seg, 2*math.pi*(i+1)/seg
        p = lambda a, y: np.array([c["cx"]+c["r"]*math.cos(a), y, c["cz"]+c["r"]*math.sin(a)])
        q = [p(a0, c["y0"]), p(a0, c["y1"]), p(a1, c["y1"]), p(a1, c["y0"])]
        n = np.cross(q[1]-q[0], q[2]-q[1]); n = n / (np.linalg.norm(n) + 1e-12)
        tris.append((q[0], q[1], q[2], n)); tris.append((q[0], q[2], q[3], n))
        top = np.array([c["cx"], c["y1"], c["cz"]])
        tris.append((top, p(a1, c["y1"]), p(a0, c["y1"]), np.array([0, 1, 0.0])))
    return tris

def _split_box(b, max_len=1.2):
    """Split long axis-aligned boxes so the painter renderer sorts correctly."""
    if b["rz"] or b["ry"] or b.get("rx") or b["group"] == "ground":
        return [b]
    dims = [b["sx"], b["sy"], b["sz"]]
    axis = int(np.argmax(dims))
    if dims[axis] <= max_len:
        return [b]
    n = int(math.ceil(dims[axis] / max_len))
    out = []
    for i in range(n):
        nb = dict(b)
        step = dims[axis] / n
        off = -dims[axis]/2 + step * (i + 0.5)
        if axis == 0:
            nb["cx"] += off; nb["sx"] = step
        elif axis == 1:
            nb["cy"] += off; nb["sy"] = step
        else:
            nb["cz"] += off; nb["sz"] = step
        out.extend(_split_box(nb, max_len))
    return out

def collect(hide_groups=(), split=False):
    """-> list of (tri_pts(3,3), normal, color_name)"""
    out = []
    for b in boxes:
        if b["group"] in hide_groups:
            continue
        for sb in (_split_box(b) if split else [b]):
            for a, bb, cc, n in box_tris(sb):
                out.append((np.array([a, bb, cc]), n, sb["color"]))
    for c in cyls:
        if c["group"] in hide_groups:
            continue
        for a, bb, cc, n in cyl_tris(c):
            out.append((np.array([a, bb, cc]), n, c["color"]))
    return out

# ---------- GLB export ----------
def write_glb(path):
    by_color = {}
    for pts, n, col in collect(("ground",)):
        by_color.setdefault(col, []).append((pts - CENTER, n))
    bin_parts, accessors, buffer_views, meshes, materials = [], [], [], [], []
    offset = 0
    def add_view(data, target):
        nonlocal offset
        pad = (-len(data)) % 4
        bin_parts.append(data + b"\x00" * pad)
        buffer_views.append({"buffer": 0, "byteOffset": offset, "byteLength": len(data), "target": target})
        offset += len(data) + pad
        return len(buffer_views) - 1
    for col, tris in sorted(by_color.items()):
        pos = np.array([p for pts, n in tris for p in pts], dtype=np.float32)
        nor = np.array([n for pts, n in tris for _ in range(3)], dtype=np.float32)
        idx = np.arange(len(pos), dtype=np.uint32)
        pv = add_view(pos.tobytes(), 34962); nv = add_view(nor.tobytes(), 34962)
        iv = add_view(idx.tobytes(), 34963)
        accessors += [
            {"bufferView": pv, "componentType": 5126, "count": len(pos), "type": "VEC3",
             "min": pos.min(0).tolist(), "max": pos.max(0).tolist()},
            {"bufferView": nv, "componentType": 5126, "count": len(nor), "type": "VEC3"},
            {"bufferView": iv, "componentType": 5125, "count": len(idx), "type": "SCALAR"}]
        base = len(accessors) - 3
        materials.append({"name": col, "pbrMetallicRoughness": {
            "baseColorFactor": [*C[col], 1.0], "metallicFactor": 0.0, "roughnessFactor": 0.85}})
        meshes.append({"name": col, "primitives": [{
            "attributes": {"POSITION": base, "NORMAL": base+1}, "indices": base+2,
            "material": len(materials)-1}]})
    gltf = {"asset": {"version": "2.0", "generator": "Muse church 3D builder"},
            "scene": 0, "scenes": [{"nodes": list(range(len(meshes)))}],
            "nodes": [{"mesh": i, "name": m["name"]} for i, m in enumerate(meshes)],
            "meshes": meshes, "materials": materials, "accessors": accessors,
            "bufferViews": buffer_views,
            "buffers": [{"byteLength": offset}]}
    js = json.dumps(gltf).encode(); js += b" " * ((-len(js)) % 4)
    blob = b"".join(bin_parts)
    with open(path, "wb") as f:
        f.write(struct.pack("<III", 0x46546C67, 2, 12 + 8 + len(js) + 8 + len(blob)))
        f.write(struct.pack("<II", len(js), 0x4E4F534A)); f.write(js)
        f.write(struct.pack("<II", len(blob), 0x004E4942)); f.write(blob)
    total_tris = sum(len(v) for v in by_color.values())
    print(f"GLB {path}: {os.path.getsize(path)/1e6:.2f} MB, {total_tris} triangles, {len(meshes)} materials")

# ---------- still renders (software painter) ----------
def render(path, eye, target, fov_deg=42, hide=(), size=(1800, 1200), bg=(214, 226, 232)):
    """Z-buffer software render (clean stills, no painter artifacts)."""
    eye, target = np.array(eye, float), np.array(target, float)
    fwd = target - eye; fwd /= np.linalg.norm(fwd)
    right = np.cross(fwd, [0, 1, 0]); right /= np.linalg.norm(right)
    up = np.cross(right, fwd)
    W, H = size; fl = (H/2) / math.tan(math.radians(fov_deg/2))
    light = np.array([-0.45, 0.85, 0.35]); light /= np.linalg.norm(light)
    img = np.zeros((H, W, 3), np.uint8); img[:] = bg
    zbuf = np.full((H, W), np.inf, np.float32)
    drawn = 0
    for pts, n, col in collect(hide, split=True):
        if float(n @ (eye - pts.mean(0))) <= 0:
            continue
        rel = pts - eye
        depth = rel @ fwd
        if (depth < 0.3).any():
            continue
        sx = W/2 + (rel @ right) / depth * fl
        sy = H/2 - (rel @ up) / depth * fl
        x0, x1 = max(0, int(sx.min())), min(W-1, int(sx.max())+1)
        y0, y1 = max(0, int(sy.min())), min(H-1, int(sy.max())+1)
        if x1 < x0 or y1 < y0:
            continue
        xs, ys = np.meshgrid(np.arange(x0, x1+1, dtype=np.float32),
                             np.arange(y0, y1+1, dtype=np.float32))
        (ax, ay), (bx, by), (cx, cy) = zip(sx, sy)
        den = (by-cy)*(ax-cx) + (cx-bx)*(ay-cy)
        if abs(den) < 1e-9:
            continue
        w0 = ((by-cy)*(xs-cx) + (cx-bx)*(ys-cy)) / den
        w1 = ((cy-ay)*(xs-cx) + (ax-cx)*(ys-cy)) / den
        w2 = 1 - w0 - w1
        inside = (w0 >= 0) & (w1 >= 0) & (w2 >= 0)
        if not inside.any():
            continue
        dep = (1.0 / (w0/depth[0] + w1/depth[1] + w2/depth[2])).astype(np.float32)  # perspective-correct
        sub = zbuf[y0:y1+1, x0:x1+1]
        mask = inside & (dep < sub)
        if not mask.any():
            continue
        shade = 0.55 + 0.45 * max(0.0, float(n @ light))
        rgb = np.array([min(255, int(255*v*shade)) for v in C[col]], np.uint8)
        sub[mask] = dep[mask]
        img[y0:y1+1, x0:x1+1][mask] = rgb
        drawn += 1
    Image.fromarray(img).save(path)
    print(f"render {path}: {drawn} tris drawn")

if __name__ == "__main__":
    write_glb(os.path.join(OUT, "church-3d-second-floor.glb"))
    render(os.path.join(OUT, "view-gallery-aerial.png"), eye=(44, 34, 47), target=(8.0, 1.5, 10.8),
           hide=("upper",))
    render(os.path.join(OUT, "view-gallery-interior.png"), eye=(18.5, 2.4, 6.8), target=(-2, 2.4, 11.8),
           fov_deg=58, hide=("ground",))
    render(os.path.join(OUT, "view-gallery-stage.png"), eye=(14.5, 2.7, 18.8), target=(1.0, 1.7, 10.0),
           fov_deg=50, hide=("ground",))
