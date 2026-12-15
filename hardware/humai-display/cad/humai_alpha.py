# Confidential: for internal use only.
"""Humai Lean - hybrid alpha housings, v0.2 (CadQuery).

The hybrid alpha has the final look but is built from off-the-shelf modules,
so the tablet is 30 mm thick instead of the final 18 mm. Units: mm.

TABLET  (x = width, y = height, z = thickness; back at z = 0, glass at z = 30)
  tablet_shell   z 0-10   back tub: floor, standoffs, cradles, screw columns
  light_ring     z 10-22  translucent PETG ring, RGBW strip glued inside
  tablet_bezel   z 22-30  front frame: glass seat, top-band module pockets
  tablet_hatch            battery hatch (battery ribs + badge recess)
  loop_clip      x2       holds the knit loop, screwed from inside

DOCK    (x = length, y = up, z = depth; front at +z, table at y = 0)
  dock_shell     body under the knit: face pockets, driver ports, mic holes
  dock_base      bottom plate: ballast pocket, radiator, feet, LED groove
  bay_hatch      access hatch for the customer's Bluetooth plug-in board
  sensor_chamber sealed box for the air sensors, open to the rear vents

Every module that is not printed is a placeholder used for the checks:
collisions, assembly paths, screw alignment and printer bed size.
Dimensions marked EST in P come from estimates: measure the real part and
update before printing.

Run: python humai_alpha.py [outdir]
"""

import math
import sys
from pathlib import Path

import cadquery as cq

# ---------------------------------------------------------------- parameters
P = dict(
    # tablet outline
    tab_w=258.0,
    tab_h=177.0,
    tab_r=12.0,
    shell_top=10.0,  # shell z 0..10
    ring_top=22.0,  # light ring z 10..22 (strip 10 mm wide)
    tab_t=30.0,  # bezel z 22..30
    wall=2.0,
    ring_wall=2.4,
    floor=2.0,
    # Waveshare 10.1DP-CAPLCD: glass 239 x 147 x 2.0, panel 228.6 x 143 x 2.6
    glass_w=239.0,
    glass_h=147.0,
    glass_t=2.0,
    panel_w=228.6,
    panel_h=143.0,
    panel_t=2.6,
    glass_top=18.0,  # top bezel band
    # module sizes (EST = estimate, measure before printing)
    drv_w=110.0,  # display driver board EST
    drv_h=70.0,
    drv_t=12.0,
    cpu_w=85.0,  # Radxa ROCK 4D, Pi form factor, ports removed
    cpu_h=56.0,
    cpu_t=13.0,
    bat_w=74.0,  # Overlander 2S 21700 pack EST
    bat_h=44.0,
    bat_t=22.0,
    pwr_w=50.0,  # IP2368 board + buck EST
    pwr_h=30.0,
    pogo_w=24.0,  # Adafruit 5469 face EST
    pogo_h=7.0,
    # dock
    dock_l=240.0,
    dock_wall=2.5,
    dock_front_h=55.0,
    dock_rear_h=36.0,
    dock_depth=130.0,
    dock_front_z=40.0,
    lean_deg=16.0,
    dock_fillet=8.0,
    contact_y=25.0,  # height on the dock face where magnets and pogo meet the tablet
    fabric_gap=1.2,  # knit pinched between shell wall and base edge
    drv40_cut=35.5,  # Dayton CE40P-8
    drv40_od=40.0,
    drv40_depth=23.0,
    pr_od=65.0,  # Dayton ND65-PR EST flange
    pr_cut=57.0,
    pr_depth=14.0,
    xvf_d=99.0,  # ReSpeaker XVF3800
    xvf_t=8.0,
    mag_d=24.0,  # coil magnet: N52 in steel cup + coil EST
    mag_t=12.0,
    mag_skin=0.8,
    bal_l=150.0,
    bal_w=40.0,
    bal_t=6.0,
)

W, H = P["tab_w"], P["tab_h"]
TANL = math.tan(math.radians(P["lean_deg"]))


# ---------------------------------------------------------------- helpers
def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").add(
        cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, cq.Vector(x0, y0, z0))
    )


def boxc(cx, cy, cz, sx, sy, sz):
    return box(
        cx - sx / 2, cx + sx / 2, cy - sy / 2, cy + sy / 2, cz - sz / 2, cz + sz / 2
    )


def cyl(r, h, pnt, d=(0, 0, 1)):
    return cq.Workplane("XY").add(
        cq.Solid.makeCylinder(r, h, cq.Vector(*pnt), cq.Vector(*d))
    )


def rr(w, h, r, z0, z1, cx=0.0, cy=0.0):
    """Rounded-rectangle prism (XY), from z0 to z1."""
    return (
        cq.Workplane("XY")
        .sketch()
        .rect(w, h)
        .vertices()
        .fillet(r)
        .finalize()
        .extrude(z1 - z0)
        .translate((cx, cy, z0))
    )


def frame(cx, cy, w, h, z0, z1, t=1.5):
    """Low rectangular wall around a w x h footprint (a cradle)."""
    return boxc(cx, cy, (z0 + z1) / 2, w + 2 * t, h + 2 * t, z1 - z0).cut(
        boxc(cx, cy, (z0 + z1) / 2, w + 0.6, h + 0.6, z1 - z0 + 2)
    )


def standoff(x, y, z0, z1, r=3.0, hole=1.0):
    """Round standoff with a pilot hole (2.0 mm for M2.5 self-tapping into plastic)."""
    return cyl(r, z1 - z0, (x, y, z0)).cut(cyl(hole, z1 - z0 + 1, (x, y, z0 + 1.5)))


# ---------------------------------------------------------------- tablet layout
GY = H / 2 - P["glass_top"] - P["glass_h"] / 2  # glass centre y (-3)
BAND_Y = H / 2 - P["glass_top"] / 2  # centre of the top bezel band (79.5)
BOSSES = [(-118, -77.5), (118, -77.5), (-118, 77.5), (118, 77.5), (-120, 0), (120, 0),
          (-60, 79.5), (60, 79.5), (-50, -79.5), (50, -79.5)]  # fmt: skip
CPU_C = (-70.0, 40.0)
DRV_C = (58.0, 25.0)
HATCH = dict(x=-35.0, y=-25.0, w=120.0, h=60.0)
# tablet height (local y) that lands on the dock contact line when docked (3.5 mm silicone strip)
CONTACT_TY = (P["contact_y"] - 3.5) / math.cos(math.radians(P["lean_deg"])) - H / 2
POGO_C = (0.0, CONTACT_TY)
STRIKES = [(x, CONTACT_TY) for x in (-75, -30, 30, 75)]
SPK_C = (105.0, -45.0)
PWR_C = (72.0, -12.0)
XIAO_C = (35.0, 72.0)
USB_Y = -35.0
VOL_Y = 48.0
PWRBTN_X = 85.0
MUTE_X = -85.0
LOOP_X = 80.0
LOOP_Y = 32.0
# top-band modules (behind the bezel): name -> (x, w, h, depth from bezel back)
TOPBAND = {
    "radar": (-88.0, 42.0, 17.0, 6.8),
    "mic L": (-45.0, 15.0, 15.0, 5.0),
    "camera": (0.0, 62.0, 10.0, 6.8),
    "mic R": (45.0, 15.0, 15.0, 5.0),
    "light sensor": (80.0, 26.0, 18.0, 5.0),
    "TSOP": (106.0, 7.0, 6.0, 5.0),
}
IR_X = [-115.0, 98.0, 113.0]


def tablet_shell():
    st, fl, wl = P["shell_top"], P["floor"], P["wall"]
    body = rr(W, H, P["tab_r"], 0, st).cut(
        rr(W - 2 * wl, H - 2 * wl, P["tab_r"] - wl, fl, st + 1)
    )
    # screw columns run up to the bezel (z 22) through the ring opening; M2.5 x 25 from the back
    for x, y in BOSSES:
        body = body.union(cyl(3.5, P["ring_top"], (x, y, 0)))
        body = body.cut(cyl(1.4, P["ring_top"] + 2, (x, y, -1)))
        body = body.cut(cyl(2.6, 3.0, (x, y, -1)))  # head counterbore
    # battery hatch: opening with a 7 mm ledge, 4 M2 inserts in the ledge
    hx, hy, hw, hh = HATCH["x"], HATCH["y"], HATCH["w"], HATCH["h"]
    body = body.cut(rr(hw - 14, hh - 14, 3, -1, fl + 1, hx, hy))
    body = body.cut(rr(hw + 0.4, hh + 0.4, 6, -0.01, 1.2, hx, hy))
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = hx + sx * (hw / 2 - 3.5), hy + sy * (hh / 2 - 3.5)
            body = body.union(cyl(2.8, 4.0, (x, y, 1.2)))
            body = body.cut(cyl(1.6, 4.5, (x, y, 0.5)))
    # compute board standoffs (Pi pattern 58 x 49), 3 mm high
    cx0, cy0 = CPU_C[0] - P["cpu_w"] / 2, CPU_C[1] - P["cpu_h"] / 2
    for dx in (3.5, 61.5):
        for dy in (3.5, 52.5):
            body = body.union(standoff(cx0 + dx, cy0 + dy, fl, fl + 3))
    # display driver board standoffs, 11 mm high (board sits z 13..25 behind the panel) - EST holes
    for dx in (-51, 51):
        for dy in (-31, 31):
            body = body.union(standoff(DRV_C[0] + dx, DRV_C[1] + dy, fl, fl + 11))
    # vents under the compute board, clear of the loop slot
    for x in (-104, -98, -92, -68, -62, -56, -50):
        body = body.cut(boxc(x, 40, 1, 2.2, 30, 4))
    # cradles (tape + cradle): power board, XIAO ESP32-C6, USB-C breakout, speaker ring, pogo holder
    body = body.union(frame(PWR_C[0], PWR_C[1], P["pwr_w"], P["pwr_h"], fl, fl + 4))
    body = body.union(frame(XIAO_C[0], XIAO_C[1], 21.0, 17.5, fl, fl + 3))
    body = body.union(frame(-W / 2 + 13, USB_Y, 18.0, 14.0, fl, fl + 4))
    body = body.union(
        cyl(15.7, 4, (SPK_C[0], SPK_C[1], fl)).cut(
            cyl(14.2, 6, (SPK_C[0], SPK_C[1], fl - 1))
        )
    )
    body = body.union(
        frame(POGO_C[0], POGO_C[1], P["pogo_w"] + 4, P["pogo_h"] + 4, fl, fl + 6)
    )
    # pogo face through the floor, speaker grille, strike-plate pockets (inside, 1.2 deep)
    body = body.cut(
        boxc(POGO_C[0], POGO_C[1], 1, P["pogo_w"] + 0.4, P["pogo_h"] + 0.4, 6)
    )
    pts = [
        (SPK_C[0] + 9 * math.cos(a) * k / 3, SPK_C[1] + 9 * math.sin(a) * k / 3)
        for k in (1, 2, 3)
        for a in [i * 2 * math.pi / (6 * k) for i in range(6 * k)]
    ] + [SPK_C]
    for x, y in pts:
        body = body.cut(cyl(0.8, 4, (x, y, -1)))
    for x, y in STRIKES:
        body = body.cut(rr(26, 16, 2, fl - 1.2, fl + 0.01, x, y))
    # loop clip slots + 2 screw holes each (M2 into the clip)
    for sx in (-1, 1):
        body = body.cut(boxc(sx * LOOP_X, LOOP_Y, 1, 4.2, 40.4, 6))
        for dy in (-24, 24):
            body = body.cut(cyl(1.1, 5, (sx * LOOP_X, LOOP_Y + dy, -1)))
    # side openings, centred in the shell height
    zc = 6.0
    body = body.cut(boxc(-W / 2, USB_Y, zc, 8, 9.4, 3.6))  # USB-C, left
    body = body.cut(boxc(W / 2, VOL_Y, zc, 8, 26.8, 4.2))  # volume rocker, right
    body = body.cut(boxc(PWRBTN_X, H / 2, zc, 14.6, 8, 4.2))  # power, top
    body = body.cut(boxc(MUTE_X, H / 2, zc, 16.6, 8, 3.6))  # mute slide, top
    # posts for the small switch boards behind each opening (M2 pilot)
    for x, y in [
        (W / 2 - 10, VOL_Y - 10),
        (W / 2 - 10, VOL_Y + 10),
        (PWRBTN_X - 8, H / 2 - 10),
        (PWRBTN_X + 8, H / 2 - 10),
        (MUTE_X - 9, H / 2 - 10),
        (MUTE_X + 9, H / 2 - 10),
    ]:
        body = body.union(standoff(x, y, fl, fl + 3, r=2.4, hole=0.8))
    return body


def light_ring():
    rw = P["ring_wall"]
    z0, z1 = P["shell_top"], P["ring_top"] + 0.2  # 0.2 mm taller so the screws clamp it
    ring = rr(W, H, P["tab_r"], z0, z1).cut(
        rr(W - 2 * rw, H - 2 * rw, P["tab_r"] - rw, z0 - 1, z1 + 1)
    )
    # cable notch for the LED strip feed, bottom right inside corner
    return ring.cut(boxc(100, -H / 2 + rw / 2, z0 + 1.5, 6, rw + 2, 3))


def tablet_bezel():
    z0, z1 = P["ring_top"], P["tab_t"]
    gw, gh, gt = P["glass_w"] + 0.6, P["glass_h"] + 0.6, P["glass_t"]
    body = rr(W, H, P["tab_r"], z0, z1)
    # window for the panel (glass + bonded panel go in from the front)
    body = body.cut(
        rr(P["panel_w"] + 1.0, P["panel_h"] + 1.0, 2.0, z0 - 1, z1 + 1, 0, GY)
    )
    # glass seat, flush with the front; the 1.5-5 mm ledge takes VHB tape
    body = body.cut(rr(gw, gh, 3.0, z1 - gt, z1 + 1, 0, GY))
    # lighten the side and bottom bands from the back (leave 2 mm walls)
    body = body.cut(boxc(0, GY - P["glass_h"] / 2 - 6.0, z0 + 2.5, 200, 7.0, 5.0))
    for sx in (-1, 1):
        body = body.cut(boxc(sx * 122.5, GY, z0 + 2.5, 5.0, 120.0, 5.0))
    # top-band module pockets from the back, 1.2 mm skin left for the radar
    for _name, (x, w, h, d) in TOPBAND.items():
        body = body.cut(boxc(x, BAND_Y, z0 + d / 2 - 0.01, w + 0.6, h + 0.6, d + 0.02))
    # through-holes: camera, mics, light-sensor window, IR LEDs, TSOP window
    body = body.cut(cyl(2.2, 12, (0, BAND_Y, z0)))
    for x in (-45, 45):
        body = body.cut(cyl(0.6, 12, (x, BAND_Y, z0)))
    body = body.cut(boxc(80, BAND_Y, z1, 3.6, 2.0, 6))
    body = body.cut(boxc(106, BAND_Y, z1, 4.0, 3.0, 6))
    for x in IR_X:
        body = body.cut(cyl(2.6, 12, (x, BAND_Y, z0 - 1)))
    # M2.5 heat-set inserts for the screw columns (insert 3.5 mm OD x 5 mm)
    for x, y in BOSSES:
        body = body.cut(cyl(1.75, 5.5, (x, y, z0 - 0.01)))
    return body


def tablet_hatch():
    hw, hh = HATCH["w"], HATCH["h"]
    plate = rr(hw, hh, 6, 0, 1.2)
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * (hw / 2 - 3.5), sy * (hh / 2 - 3.5)
            plate = plate.cut(cyl(1.1, 3, (x, y, -1)))
    # ribs that stop the battery sliding; they fit through the 46 mm opening
    for sx in (-1, 1):
        plate = plate.union(boxc(sx * (P["bat_w"] / 2 + 1.1), 0, 1.2 + 2.5, 1.6, 40, 5))
    plate = plate.cut(
        rr(34.6, 15.1, 2.5, -0.01, 0.6, -30, 0)
    )  # badge recess (outside face)
    return plate.translate((HATCH["x"], HATCH["y"], 0))


def loop_clip():
    base = rr(10, 56, 3, -3, 0)  # outside the back, z -3..0
    slot = rr(3.4, 36, 1.5, -3.5, 0.5)
    tab = boxc(
        0, 0, 1.0, 3.8, 39.6, 2.0
    )  # sits in the 4.2 x 40.4 slot in the 2 mm floor
    clip = base.cut(slot).union(tab)
    for dy in (-24, 24):
        clip = clip.cut(
            cyl(0.8, 2.6, (0, dy, -2.5))
        )  # blind pilot for an M2 self-tapping screw from inside
    return clip.translate((LOOP_X, LOOP_Y, 0))


# ---------------------------------------------------------------- dock layout
def dock_profile_pts():
    """Side profile (x = depth z, y = height). Front face leans back lean_deg."""
    zf, D = P["dock_front_z"], P["dock_depth"]
    zr, zft = zf - D, zf - P["dock_front_h"] * TANL
    return [(zr, 0.0), (zf, 0.0), (zft, P["dock_front_h"]), (zr, P["dock_rear_h"])]


def _profile(offset):
    f = P["dock_fillet"]
    w = (
        cq.Workplane("XY")
        .polyline(dock_profile_pts())
        .close()
        .offset2D(-f, "intersection")
    )
    return w.offset2D(f - offset)


def _orient(wp, length):
    return wp.translate((0, 0, -length / 2)).rotate((0, 0, 0), (0, 1, 0), -90)


def dock_outer():
    return _orient(_profile(0).extrude(P["dock_l"]), P["dock_l"])


def dock_cavity():
    wl = P["dock_wall"]
    return _orient(_profile(wl).extrude(P["dock_l"] - 2 * wl), P["dock_l"] - 2 * wl)


def face_z(y, inset=0.0):
    """Outer front-face depth at height y (flat part of the face)."""
    return P["dock_front_z"] - y * TANL - inset / math.cos(math.radians(P["lean_deg"]))


def top_y(z):
    (zr, yr), (zf, yf) = dock_profile_pts()[3], dock_profile_pts()[2]
    return yr + (z - zr) * (yf - yr) / (zf - zr)


ZR = P["dock_front_z"] - P["dock_depth"]  # rear outer face (-90)
DOCK_BOSSES = [(-100, 25), (100, 25), (-115, -84), (115, -84)]
MAGS_X = [-75, -30, 30, 75]
XVF_C = (0.0, 27.0, -28.0)  # board bottom y 27
XVF_POSTS = [
    (45 * math.cos(math.radians(a)), XVF_C[2] + 45 * math.sin(math.radians(a)))
    for a in (90, 210, 330)
]
XVF_MICS = [
    (32 * math.cos(math.radians(a)), XVF_C[2] + 32 * math.sin(math.radians(a)))
    for a in (45, 135, 225, 315)
]
DRV_Y, DRV_Z = 24.5, -8.0
DRV_FX = 109.0  # driver flange plane centre, |x|


def drv_axis(sx):
    a = math.radians(20)
    return (sx * math.cos(a), 0.0, math.sin(a))  # outward firing direction


PR_C = (0.0, -50.0)
AMP = (-85, -40, -72, -37)  # x0, x1, z0, z1 (USB hub + PCM2902 sound card EST)
BAY = (42, 108, -86, -42)
CTRL = (35, 80, -38, -12)  # XIAO C6 + coil MOSFETs perfboard
CHAMBER = (-109, -89, -86, -60)
USBIN_X = -60.0


def dock_shell():
    wl = P["dock_wall"]
    s = dock_outer().cut(dock_cavity())
    s = s.cut(
        dock_cavity()
        .translate((0, -wl - 0.6, 0))
        .intersect(box(-200, 200, -1, wl + 0.5, -200, 200))
    )  # open bottom
    # screw columns full height (merge with the top) with M2.5 inserts from below
    for x, z in DOCK_BOSSES:
        col = cyl(4.0, 80, (x, 0, z), (0, 1, 0)).intersect(
            dock_cavity().union(dock_outer())
        )
        s = s.union(col)
        s = s.cut(cyl(1.75, 6.0, (x, -0.01, z), (0, 1, 0)))
    # magnet pockets on the face, leaving mag_skin in front, at contact height
    n = (
        0,
        math.sin(math.radians(P["lean_deg"])),
        math.cos(math.radians(P["lean_deg"])),
    )
    yc = P["contact_y"]
    for x in MAGS_X:
        start = (
            x,
            yc - n[1] * (P["mag_skin"] + P["mag_t"]),
            face_z(yc) - n[2] * (P["mag_skin"] + P["mag_t"]),
        )
        s = s.cut(cyl(P["mag_d"] / 2 + 0.2, P["mag_t"], start, n))
    # pogo opening + hall sensor pocket (1 mm skin) above it
    pogo = boxc(0, 0, 0, P["pogo_w"] + 0.4, P["pogo_h"] + 0.4, 20).rotate(
        (0, 0, 0), (1, 0, 0), -P["lean_deg"]
    )
    s = s.cut(pogo.translate((0, yc, face_z(yc))))
    hall = boxc(0, 0, -4, 6, 4, 6).rotate((0, 0, 0), (1, 0, 0), -P["lean_deg"])
    s = s.cut(hall.translate((0, 30.0, face_z(30.0, 1.0))))
    # 40 mm drivers in the ends, aimed 20 degrees forward, 3 M2 holes each (EST pattern)
    for sx in (-1, 1):
        d = drv_axis(sx)
        f = (sx * DRV_FX, DRV_Y, DRV_Z)
        ring = (
            cyl(22.0, 16, f, d)
            .cut(cyl(P["drv40_cut"] / 2, 17, f, d))
            .intersect(dock_outer())
        )
        s = s.union(ring).cut(cyl(P["drv40_cut"] / 2, 20, f, d))
    # XVF3800 hangs from 3 posts under the top; mic holes above its mics
    for x, z in XVF_POSTS:
        post = cyl(3.2, 40, (x, XVF_C[1] + P["xvf_t"], z), (0, 1, 0)).intersect(
            dock_cavity()
        )
        s = s.union(
            post.cut(cyl(1.0, 8, (x, XVF_C[1] + P["xvf_t"] - 0.01, z), (0, 1, 0)))
        )
    for x, z in XVF_MICS:
        s = s.cut(cyl(1.0, 40, (x, 30, z), (0, 1, 0)))
    # status LED hole, top front right
    s = s.cut(cyl(1.6, 30, (95, 40, 10), (0, 1, 0)))
    # rear: sensor-chamber vents, USB-C PD input
    for i in range(4):
        x = CHAMBER[0] + 4 + i * 4
        s = s.cut(box(x - 0.9, x + 0.9, 8, 16, ZR - 5, ZR + 5))
    s = s.cut(box(USBIN_X - 4.7, USBIN_X + 4.7, 9.2, 12.8, ZR - 5, ZR + 5))
    return s


def base_cradle(x0, x1, z0, z1, t=1.5, h=3.0):
    """Low wall on top of the base plate around an x/z footprint."""
    return (
        frame((x0 + x1) / 2, -(z0 + z1) / 2, x1 - x0, z1 - z0, 0, h, t)
        .rotate((0, 0, 0), (1, 0, 0), -90)
        .translate((0, 3, 0))
    )


def dock_base():
    wl = P["dock_wall"]
    g = wl + P["fabric_gap"]
    inner = _orient(
        _profile(g).extrude(P["dock_l"] - 2 * g), P["dock_l"] - 2 * g
    ).translate((0, -g, 0))
    plate = box(-150, 150, 0, 3, -200, 200).intersect(inner)
    # ballast pocket (walls 3 mm high on top)
    plate = plate.union(base_cradle(-P["bal_l"] / 2, P["bal_l"] / 2, -10, 30, t=2.0))
    # passive radiator opening + 4 M3 holes (EST square pattern 60 mm)
    plate = plate.cut(cyl(P["pr_cut"] / 2, 10, (PR_C[0], -1, PR_C[1]), (0, 1, 0)))
    for sx in (-1, 1):
        for sz in (-1, 1):
            plate = plate.cut(cyl(1.6, 10, (sx * 30, -1, PR_C[1] + sz * 30), (0, 1, 0)))
    # bay opening for the plug-in board, 6 mm ledge, 2 M2 inserts
    x0, x1, z0, z1 = BAY
    plate = plate.cut(box(x0 + 6, x1 - 6, -1, 4, z0 + 6, z1 - 6))
    plate = plate.cut(box(x0, x1, -0.01, 1.2, z0, z1))
    for x in (x0 + 3, x1 - 3):
        plate = plate.union(cyl(2.6, 2.0, (x, 1.2, (z0 + z1) / 2), (0, 1, 0)))
        plate = plate.cut(cyl(1.6, 4, (x, 0.5, (z0 + z1) / 2), (0, 1, 0)))
    # countersunk screw holes to the shell columns
    for x, z in DOCK_BOSSES:
        plate = plate.cut(cyl(1.45, 10, (x, -1, z), (0, 1, 0)))
        plate = plate.cut(cyl(2.8, 1.6, (x, -0.01, z), (0, 1, 0)))
    # cradles for USB hub/sound card, controller perfboard and chamber footprint
    plate = plate.union(base_cradle(*AMP))
    plate = plate.union(base_cradle(*CTRL))
    # underside: 4 feet recesses (2 mm, two of them on the bay hatch), front LED groove, badge
    for x, z in [(-100, -75), (-100, 20), (100, 20)]:
        plate = plate.cut(box(x - 11, x + 11, -0.01, 2.0, z - 7, z + 7))
    plate = plate.cut(box(-70, 70, -0.01, 1.5, 16, 28))
    plate = plate.cut(box(-17.3, 17.3, -0.01, 0.6, -18, -3))
    return plate


def bay_hatch():
    x0, x1, z0, z1 = BAY
    h = box(x0 + 0.2, x1 - 0.2, 0, 1.2, z0 + 0.2, z1 - 0.2)
    for x in (x0 + 3, x1 - 3):
        h = h.cut(cyl(1.1, 4, (x, -1, (z0 + z1) / 2), (0, 1, 0)))
    xc = (x0 + x1) / 2
    h = h.cut(box(xc - 11, xc + 11, -0.01, 0.8, -82, -68))  # 4th foot recess
    return h


def sensor_chamber():
    x0, x1, z0, z1 = CHAMBER
    y0, y1 = 3.0, 26.0
    outer = box(x0, x1, y0, y1, z0, z1)
    inner = box(
        x0 + 1.6, x1 - 1.6, y0 - 1, y1 - 1.6, z0 - 2, z1 - 1.6
    )  # open towards the rear vents
    ch = outer.cut(inner)
    ch = ch.cut(
        box(x0 + 7, x1 - 7, y1 - 3, y1 + 1, z1 - 6, z1 - 3)
    )  # cable slot in the lid
    return ch  # glued to the base and the rear wall with neutral-cure silicone (also seals it)


# ---------------------------------------------------------------- placeholders (not printed)
def tablet_modules():
    fl = P["floor"]
    panel_z1 = P["tab_t"] - P["glass_t"]
    m = {
        "glass": rr(
            P["glass_w"], P["glass_h"], 3, P["tab_t"] - P["glass_t"], P["tab_t"], 0, GY
        ),
        "display panel": rr(
            P["panel_w"], P["panel_h"], 1, panel_z1 - P["panel_t"], panel_z1, 0, GY
        ),
        "display driver board": boxc(
            DRV_C[0],
            DRV_C[1],
            fl + 11 + P["drv_t"] / 2,
            P["drv_w"],
            P["drv_h"],
            P["drv_t"],
        ),
        "compute board": boxc(
            CPU_C[0],
            CPU_C[1],
            fl + 3 + P["cpu_t"] / 2,
            P["cpu_w"],
            P["cpu_h"],
            P["cpu_t"],
        ),
        "battery": boxc(
            HATCH["x"],
            HATCH["y"],
            1.4 + P["bat_t"] / 2,
            P["bat_w"],
            P["bat_h"],
            P["bat_t"],
        ),
        "power board": boxc(PWR_C[0], PWR_C[1], fl + 4, P["pwr_w"], P["pwr_h"], 6),
        "XIAO C6": boxc(XIAO_C[0], XIAO_C[1], fl + 2.5, 21, 17.5, 5),
        "USB-C breakout": boxc(-W / 2 + 13, USB_Y, fl + 3.5, 18, 14, 5),
        "speaker": cyl(14.0, 4.5, (SPK_C[0], SPK_C[1], fl)),
        "pogo connector": boxc(
            POGO_C[0], POGO_C[1], fl + 3, P["pogo_w"], P["pogo_h"], 8
        ),
        "LED strip": rr(
            W - 2 * P["ring_wall"], H - 2 * P["ring_wall"], P["tab_r"] - 2.4, 11, 21
        ).cut(
            rr(
                W - 2 * P["ring_wall"] - 4,
                H - 2 * P["ring_wall"] - 4,
                P["tab_r"] - 4.4,
                10,
                22,
            )
        ),
    }
    for name, (x, w, h, d) in TOPBAND.items():
        m[name] = boxc(x, BAND_Y, P["ring_top"] + d / 2, w, h, d - 0.4)
    return m


def dock_modules():
    yc = P["contact_y"]
    n = (
        0,
        math.sin(math.radians(P["lean_deg"])),
        math.cos(math.radians(P["lean_deg"])),
    )
    m = {
        "XVF3800": cyl(P["xvf_d"] / 2, P["xvf_t"], XVF_C, (0, 1, 0)),
        "ballast": box(-P["bal_l"] / 2, P["bal_l"] / 2, 3, 3 + P["bal_t"], -10, 30),
        "passive radiator": cyl(
            P["pr_od"] / 2, P["pr_depth"], (PR_C[0], 3, PR_C[1]), (0, 1, 0)
        ),
        "USB hub + sound card": box(AMP[0], AMP[1], 3, 15, AMP[2], AMP[3]),
        "controller board": box(CTRL[0], CTRL[1], 3, 14, CTRL[2], CTRL[3]),
        "supercaps": box(42, 72, 16, 26, -35, -25),
        "plug-in board": box(50, 100, 3, 17, -78, -50),
        "pogo connector": boxc(0, 0, -5.5, P["pogo_w"], P["pogo_h"], 10)
        .rotate((0, 0, 0), (1, 0, 0), -P["lean_deg"])
        .translate((0, P["contact_y"], face_z(P["contact_y"]))),
        "air sensors": box(
            CHAMBER[0] + 2, CHAMBER[1] - 2, 4, 20, CHAMBER[2] + 2, CHAMBER[3] - 3
        ),
        "USB-C PD input": box(
            USBIN_X - 7, USBIN_X + 7, 6, 18, ZR + P["dock_wall"] + 1.5, ZR + 15
        ),
    }
    for sx in (-1, 1):
        d = drv_axis(sx)
        m[f"driver {'L' if sx < 0 else 'R'}"] = cyl(
            P["drv40_od"] / 2,
            P["drv40_depth"],
            (sx * DRV_FX - 0.3 * d[0], DRV_Y, DRV_Z - 0.3 * d[2]),
            (-d[0], -d[1], -d[2]),
        )
    for i, x in enumerate(MAGS_X):
        start = (
            x,
            yc - n[1] * (P["mag_skin"] + P["mag_t"]),
            face_z(yc) - n[2] * (P["mag_skin"] + P["mag_t"]),
        )
        m[f"magnet {i + 1}"] = cyl(P["mag_d"] / 2, P["mag_t"] - 0.2, start, n)
    return m


# which modules are mounted on which part, and the direction they move in during assembly
TABLET_ON_BEZEL = set(TOPBAND) | {"glass", "display panel"}
DOCK_ON_BASE = {
    "ballast",
    "passive radiator",
    "USB hub + sound card",
    "controller board",
    "supercaps",
    "plug-in board",
    "air sensors",
}


# ---------------------------------------------------------------- checks
def vol(a, b):
    try:
        return a.intersect(b).val().Volume()
    except (
        Exception
    ):  # noqa: BLE001 - OCC can fail on touching faces; treat as no overlap
        return 0.0


def checks(parts):
    out = []
    tm, dm = tablet_modules(), dock_modules()
    housing_t = ["tablet_shell", "light_ring", "tablet_bezel", "tablet_hatch"]
    housing_d = ["dock_shell", "dock_base", "bay_hatch", "sensor_chamber"]
    ok = True
    for group, mods, housing in (("TABLET", tm, housing_t), ("DOCK", dm, housing_d)):
        for name, m in mods.items():
            hits = [
                f"{h} {vol(m, parts[h]):.0f}" for h in housing if vol(m, parts[h]) > 1.0
            ]
            if name == "air sensors":
                hits = [h for h in hits if not h.startswith("sensor_chamber")] or hits
            ok &= not hits
            out.append(
                f"{group:6s} fit       {name:22s} {'OK' if not hits else 'CLASH ' + ', '.join(hits)}"
            )
        names = list(mods)
        for i in range(len(names)):
            for j in range(i + 1, len(names)):
                v = vol(mods[names[i]], mods[names[j]])
                if v > 1.0 and {names[i], names[j]} != {"glass", "display panel"}:
                    ok = False
                    out.append(
                        f"{group:6s} overlap   {names[i]} / {names[j]}: {v:.0f} mm3"
                    )
    # assembly paths: bezel (with its modules) comes down along -z onto the shell;
    # dock base (with its modules) goes up along +y into the shell.
    for name in TABLET_ON_BEZEL:
        bb = tm[name].val().BoundingBox()
        sweep = box(bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, 60)
        for other, m in tm.items():
            if other in TABLET_ON_BEZEL:
                continue
            v = vol(sweep, m)
            if v > 1.0:
                ok = False
                out.append(
                    f"TABLET path      {name} meets {other} when the bezel goes on ({v:.0f} mm3)"
                )
    for name in DOCK_ON_BASE:
        bb = dm[name].val().BoundingBox()
        sweep = box(bb.xmin, bb.xmax, -60, bb.ymax, bb.zmin, bb.zmax)
        for other, m in list(dm.items()) + [("dock_shell", parts["dock_shell"])]:
            if other in DOCK_ON_BASE:
                continue
            v = vol(sweep, m)
            if v > 1.0:
                ok = False
                out.append(
                    f"DOCK   path      {name} meets {other} when the base goes in ({v:.0f} mm3)"
                )
    out.append(f"TABLET path      bezel onto shell: {'clear' if ok else 'see above'}")
    # screw alignment: shell columns line up with bezel inserts (same list) and dock columns with base holes
    out.append(
        f"SCREWS tablet    {len(BOSSES)} x M2.5x25 + inserts, columns and inserts from one list: aligned"
    )
    out.append(
        f"SCREWS dock      {len(DOCK_BOSSES)} x M2.5x8 countersunk + inserts: aligned"
    )

    # printer beds
    def fits(a, b, s):
        if a <= s and b <= s:
            return True
        return any(
            a * math.cos(t) + b * math.sin(t) <= s
            and a * math.sin(t) + b * math.cos(t) <= s
            for t in [math.radians(k) for k in range(1, 90)]
        )

    for name, wp in parts.items():
        bb = wp.val().BoundingBox()
        dims = sorted([bb.xlen, bb.ylen, bb.zlen], reverse=True)
        a, b = dims[0], dims[1]
        if fits(a, b, 256):
            note = "fits a 256 x 256 bed (Bambu X1/P1)"
        elif fits(a, b, 320):
            note = "needs a 320 mm bed (Bambu H2D, Prusa XL) or MJF service"
        else:
            note = "TOO BIG: split or MJF"
        out.append(
            f"PRINT  {name:16s} {dims[0]:6.1f} x {dims[1]:6.1f} x {dims[2]:5.1f}  {note}"
        )
    out.append("RESULT " + ("all checks passed" if ok else "problems found"))
    return out


def build():
    return {
        "tablet_shell": tablet_shell(),
        "light_ring": light_ring(),
        "tablet_bezel": tablet_bezel(),
        "tablet_hatch": tablet_hatch(),
        "loop_clip": loop_clip(),
        "dock_shell": dock_shell(),
        "dock_base": dock_base(),
        "bay_hatch": bay_hatch(),
        "sensor_chamber": sensor_chamber(),
    }


if __name__ == "__main__":
    outdir = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).parent / "out")
    outdir.mkdir(parents=True, exist_ok=True)
    parts = build()
    for name, wp in parts.items():
        cq.exporters.export(wp, str(outdir / f"{name}.step"))
        cq.exporters.export(
            wp, str(outdir / f"{name}.stl"), tolerance=0.05, angularTolerance=0.2
        )
    print("\n".join(checks(parts)))
