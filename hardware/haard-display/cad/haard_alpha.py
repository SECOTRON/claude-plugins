"""Haard Lean - hybrid alpha housings (CadQuery).

Hybrid alpha = final look, built from off-the-shelf modules, so the tablet is
thicker (30 mm) than the final 18 mm design. Dimensions in mm.

Parts:
  tablet_bezel     printed front frame that holds the 10.1" touch glass
  tablet_shell     printed back tub (buttons, USB-C, pogo, loop clips, hatch)
  tablet_hatch     battery / M.2 hatch, 4 screws
  loop_clip        clip that holds the knit loop (print 2)
  midframe         1.5 mm aluminium heat spreader (laser cut, DXF)
  dock_shell       printed dock body, gets the knit cover
  dock_base        printed bottom plate (passive radiator, feet, ballast)

Module placeholders (from the alpha parts list) are used only to check fits.
Run:  python haard_alpha.py [outdir]   -> STEP + STL per part, DXF for the midframe,
and a fit report on stdout.
"""

import math
import sys
from pathlib import Path

import cadquery as cq

# ---------------------------------------------------------------- parameters
P = dict(
    # tablet
    tab_w=258.0,
    tab_h=177.0,
    tab_t=30.0,  # alpha thickness (final 18)
    tab_r=12.0,  # corner radius
    wall=2.0,
    bezel_depth=8.0,  # front frame depth
    # Waveshare 10.1DP-CAPLCD: touch glass 239 x 147 x 2.0, panel 228.6 x 143 x 2.6
    glass_w=239.0,
    glass_h=147.0,
    glass_t=2.0,
    panel_w=228.6,
    panel_h=143.0,
    panel_t=2.6,
    glass_top=18.0,  # top bezel (radar, camera, IR, light sensor)
    view_w=223.0,  # active area window in the glass ink (visual only)
    # display driver board behind the panel (HDMI version), estimate
    drv_w=110.0,
    drv_h=70.0,
    drv_t=12.0,
    # compute bay: Waveshare CM4-IO-BASE-B or Radxa ROCK 4D, 85 x 56, ports removed
    cpu_w=87.0,
    cpu_h=58.0,
    cpu_t=13.0,
    # battery: Overlander 2S 21700 pack, 2 cells side by side
    bat_w=74.0,
    bat_h=44.0,
    bat_t=22.0,
    # pogo: Adafruit 5469 8-pin magnetic, estimate of the face outline
    pogo_w=24.0,
    pogo_h=7.0,
    # dock
    dock_l=240.0,
    dock_wall=2.5,
    dock_front_h=55.0,
    dock_rear_h=36.0,
    dock_depth=130.0,
    lean_deg=16.0,
    dock_fillet=8.0,
    # drivers: Dayton CE40P-8, 40 mm OD, 35.5 mm cutout, 23 mm deep
    drv40_cut=35.5,
    drv40_od=40.0,
    drv40_depth=23.0,
    # passive radiator: Dayton ND65-PR, estimate 65 mm OD, 57 mm cutout
    pr_od=65.0,
    pr_cut=57.0,
    pr_depth=14.0,
    # ReSpeaker XVF3800 round board
    xvf_d=99.0,
    xvf_t=8.0,
    # coil magnets: N52 20x10x3 in a steel cup with coil, estimate 24 x 14 x 12
    mag_w=24.0,
    mag_h=14.0,
    mag_t=12.0,
    mag_skin=0.8,  # printed skin in front of each magnet (behind the knit)
    # ballast
    bal_l=150.0,
    bal_w=40.0,
    bal_t=6.0,
)


def rrect(w, h, r, t, plane="XY"):
    """Rounded-rectangle slab centred on the origin, extruded +t."""
    return (
        cq.Workplane(plane)
        .sketch()
        .rect(w, h)
        .vertices()
        .fillet(r)
        .finalize()
        .extrude(t)
    )


# ---------------------------------------------------------------- tablet
def glass_center_y():
    """Glass is pushed down so the top bezel is glass_top deep."""
    return P["tab_h"] / 2 - P["glass_top"] - P["glass_h"] / 2


def tablet_bezel():
    w, h, r, d = P["tab_w"], P["tab_h"], P["tab_r"], P["bezel_depth"]
    t = P["tab_t"]
    gy = glass_center_y()
    # ring: outer slab minus inner opening, front face at z = t
    body = rrect(w, h, r, d).translate((0, 0, t - d))
    inner = rrect(
        w - 2 * P["wall"], h - 2 * P["wall"], r - P["wall"], d - 1.2
    ).translate((0, 0, t - d))
    body = body.cut(inner)
    # glass pocket from the front, glass sits flush
    pocket = rrect(
        P["glass_w"] + 0.6, P["glass_h"] + 0.6, 3.0, P["glass_t"] + 0.2
    ).translate((0, gy, t - P["glass_t"] - 0.2))
    body = body.cut(pocket)
    # window through the remaining 1.2 mm floor so the panel shows
    window = rrect(P["panel_w"] - 4, P["panel_h"] - 4, 2.0, 5).translate(
        (0, gy, t - d - 1)
    )
    body = body.cut(window)
    # top-bezel features (centre of bezel band)
    by = P["tab_h"] / 2 - P["glass_top"] / 2
    feats = (
        cq.Workplane("XY")
        .pushPoints([(0, by)])
        .circle(2.2)  # camera
        .pushPoints([(-50, by), (50, by)])
        .circle(0.6)  # mic holes
        .pushPoints([(22, by)])
        .rect(3.6, 2.0)  # light sensor window
        .pushPoints([(-65, by), (65, by), (-12, by)])
        .circle(2.6)  # IR LEDs
        .extrude(20)
        .translate((0, 0, t - 15))
    )
    body = body.cut(feats)
    # screw bosses (M2.5 heat-set) every ~80 mm around the inside
    bosses = boss_points()
    for x, y in bosses:
        b = cq.Workplane("XY").circle(3.2).extrude(d - 1.2).translate((x, y, t - d))
        hole = cq.Workplane("XY").circle(1.8).extrude(d).translate((x, y, t - d - 0.1))
        body = body.union(b).cut(hole)
    return body


def boss_points():
    w, h = P["tab_w"], P["tab_h"]
    ix, iy = w / 2 - 7.0, h / 2 - 7.0
    return [
        (-ix, -iy),
        (ix, -iy),
        (-ix, iy),
        (ix, iy),
        (0, -iy),
        (0, iy),
        (-ix, 0),
        (ix, 0),
    ]


def tablet_shell():
    w, h, r = P["tab_w"], P["tab_h"], P["tab_r"]
    t, d, wl = P["tab_t"], P["bezel_depth"], P["wall"]
    depth = t - d  # shell runs from z=0 (back) to z=depth
    body = rrect(w, h, r, depth)
    body = body.faces(">Z").shell(-wl)  # open towards the bezel
    # edge-light channel: 3 mm wide, 1.2 mm deep groove round the outside, 4 mm below the seam
    groove_z = depth - 4.0
    outer = rrect(w + 2, h + 2, r + 1, 3.0).translate((0, 0, groove_z - 1.5))
    inner = rrect(w - 2.4, h - 2.4, r - 1.2, 3.0).translate((0, 0, groove_z - 1.5))
    body = body.cut(outer.cut(inner))
    # screw holes through the back into the bezel bosses
    for x, y in boss_points():
        body = body.cut(
            cq.Workplane("XY").circle(1.4).extrude(depth + 1).translate((x, y, -0.5))
        )
        body = body.union(
            cq.Workplane("XY")
            .circle(3.2)
            .circle(1.4)
            .extrude(depth - 0.5)
            .translate((x, y, 0))
        )
    # side cut-outs
    zc = depth / 2 + 2
    cuts = [
        # USB-C, left side, lower half
        cq.Workplane("YZ")
        .center(-35, zc)
        .rect(9.4, 3.6)
        .extrude(10)
        .translate((-w / 2 - 5, 0, 0)),
        # volume rocker, right side, upper half
        cq.Workplane("YZ")
        .center(48, zc)
        .rect(28.5, 4.0)
        .extrude(10)
        .translate((w / 2 - 5, 0, 0)),
        # power button, top right
        cq.Workplane("XZ")
        .center(85, zc)
        .rect(16.5, 4.0)
        .extrude(-10)
        .translate((0, h / 2 - 5, 0)),
        # mute slide switch, top left
        cq.Workplane("XZ")
        .center(-85, zc)
        .rect(18.5, 3.5)
        .extrude(-10)
        .translate((0, h / 2 - 5, 0)),
    ]
    for c in cuts:
        body = body.cut(c)
    # back face: pogo connector, speaker grille, loop clip slots, hatch, strike plates
    pogo_y = -h / 2 + 55.0
    body = body.cut(rrect(P["pogo_w"], P["pogo_h"], 1.5, 5).translate((0, pogo_y, -1)))
    grille = cq.Workplane("XY")
    pts = [
        (80 + i * 4 + (j % 2) * 2, -h / 2 + 18 + j * 3.5)
        for i in range(7)
        for j in range(3)
    ]
    body = body.cut(grille.pushPoints(pts).circle(0.8).extrude(5).translate((0, 0, -1)))
    loop_y = 20.0
    for sx in (-1, 1):
        body = body.cut(
            cq.Workplane("XY")
            .center(sx * 80, loop_y)
            .rect(4.0, 40.0)
            .extrude(5)
            .translate((0, 0, -1))
        )
    # hatch opening with a 3 mm ledge, lower half (battery + M.2 access)
    hx, hy, hw, hh = -10.0, -h / 2 + 50.0, 130.0, 70.0
    body = body.cut(rrect(hw - 6, hh - 6, 4, 5).translate((hx, hy, -1)))
    body = body.cut(rrect(hw + 0.4, hh + 0.4, 6, 1.2).translate((hx, hy, -0.01)))
    # avoid the pogo cut-out sitting in the hatch: pogo sits on the frame between hatch and grille
    # strike-plate pockets (inside, 1.2 mm deep) behind where the dock magnets land
    for x in (-75, -30, 30, 75):
        body = body.cut(rrect(26, 16, 2, 1.2).translate((x, pogo_y, wl - 0.01)))
    return body


def tablet_hatch():
    hw, hh = 130.0, 70.0
    plate = rrect(hw, hh, 6, 1.2)
    for sx in (-1, 1):
        for sy in (-1, 1):
            plate = plate.cut(
                cq.Workplane("XY")
                .circle(1.4)
                .extrude(3)
                .translate((sx * (hw / 2 - 6), sy * (hh / 2 - 6), -1))
            )
    # recess for the engraved badge (34 x 14.5 x 0.6)
    plate = plate.cut(rrect(34.6, 15.1, 2.5, 0.6).translate((-30, -10, -0.01)))
    return plate


def loop_clip():
    base = rrect(10, 42, 3, 3)
    slot = rrect(3.4, 36, 1.5, 4).translate((0, 0, -0.5))
    tab = cq.Workplane("XY").rect(3.8, 39.6).extrude(5).translate((0, 0, -5))
    return base.cut(slot).union(tab)


def midframe():
    w, h = P["tab_w"] - 2 * P["wall"] - 3, P["tab_h"] - 2 * P["wall"] - 3
    plate = rrect(w, h, P["tab_r"] - 3, 1.5)
    # openings for the display flex, driver board and boss clearances
    plate = plate.cut(
        rrect(60, 12, 2, 3).translate((0, glass_center_y() - P["panel_h"] / 2 + 10, -1))
    )
    for x, y in boss_points():
        plate = plate.cut(
            cq.Workplane("XY").circle(4.0).extrude(3).translate((x, y, -1))
        )
    return plate


# ---------------------------------------------------------------- dock
def dock_profile_pts():
    """Side profile (z = depth, y = height); front face leans back lean_deg."""
    D, Hf, Hr = P["dock_depth"], P["dock_front_h"], P["dock_rear_h"]
    zf = 40.0
    zr = zf - D
    zft = zf - Hf * math.tan(math.radians(P["lean_deg"]))
    return [(zr, 0.0), (zf, 0.0), (zft, Hf), (zr, Hr)]


def _dock_profile(offset):
    """Rounded side profile, offset inwards by `offset` (0 = outside skin)."""
    f = P["dock_fillet"]
    w = (
        cq.Workplane("XY")
        .polyline(dock_profile_pts())
        .close()
        .offset2D(-f, "intersection")
    )
    return w.offset2D(f - offset)


def _orient(solid_wp, length):
    """Profile drawn as (x=depth, y=height), extruded along z; map to x=length, z=depth."""
    return solid_wp.translate((0, 0, -length / 2)).rotate((0, 0, 0), (0, 1, 0), -90)


def dock_solid():
    return _orient(_dock_profile(0).extrude(P["dock_l"]), P["dock_l"])


def cyl(r, h, pnt, d):
    return cq.Workplane("XY").add(
        cq.Solid.makeCylinder(r, h, cq.Vector(*pnt), cq.Vector(*d))
    )


def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").add(
        cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, cq.Vector(x0, y0, z0))
    )


def dock_top_y(z):
    """Outer top height at depth z (front top edge to rear top edge)."""
    pts = dock_profile_pts()
    (zr, yr), (zf, yf) = pts[3], pts[2]
    return yr + (z - zr) * (yf - yr) / (zf - zr)


def dock_shell():
    wl = P["dock_wall"]
    s = dock_solid()
    inner = _orient(
        _dock_profile(wl).extrude(P["dock_l"] - 2 * wl), P["dock_l"] - 2 * wl
    )
    s = s.cut(inner)
    # open the bottom inside the walls; dock_base closes it
    s = s.cut(
        box(
            -P["dock_l"] / 2 + wl, P["dock_l"] / 2 - wl, -1, wl + 0.5, -200, 200
        ).intersect(inner.translate((0, -wl - 0.6, 0)))
    )
    zf = 40.0
    lean = math.radians(P["lean_deg"])
    # magnet pockets: leave mag_skin of plastic in front of each coil magnet
    face_y = 22.0
    face_z = zf - face_y * math.tan(lean)
    for x in (-75, -30, 30, 75):
        pocket = (
            cq.Workplane("XY")
            .rect(P["mag_w"], P["mag_h"])
            .extrude(P["mag_t"])
            .translate((0, 0, -P["mag_t"]))
            .rotate((0, 0, 0), (1, 0, 0), -P["lean_deg"])
            .translate((x, face_y, face_z - P["mag_skin"]))
        )
        s = s.cut(pocket)
    # pogo opening in the face, centred
    pogo = (
        cq.Workplane("XY")
        .rect(P["pogo_w"], P["pogo_h"])
        .extrude(8)
        .translate((0, 0, -4))
        .rotate((0, 0, 0), (1, 0, 0), -P["lean_deg"])
        .translate((0, face_y, face_z))
    )
    s = s.cut(pogo)
    # 40 mm drivers in the ends, aimed 20 degrees forward
    for sx in (-1, 1):
        a = math.radians(20)
        dvec = (sx * math.cos(a), 0, math.sin(a))
        c = (sx * (P["dock_l"] / 2 - 2), 26.0, -8.0)
        hole = cyl(
            P["drv40_cut"] / 2, 14, (c[0] - 7 * dvec[0], c[1], c[2] - 7 * dvec[2]), dvec
        )
        s = s.cut(hole)
    # mic holes on top for the XVF3800 (4 mics, 32 mm radius, estimate)
    for a in (45, 135, 225, 315):
        x = 32 * math.cos(math.radians(a))
        z = -18 + 32 * math.sin(math.radians(a))
        s = s.cut(cyl(1.0, 30, (x, 30, z), (0, 1, 0)))
    # rear: vent slots + USB-C PD input
    zr = 40.0 - P["dock_depth"]
    for i in range(5):
        x = -74 + i * 4.5
        s = s.cut(box(x - 0.9, x + 0.9, 11, 18, zr - 5, zr + 5))
    s = s.cut(box(75.3, 84.7, 12.2, 15.8, zr - 5, zr + 5))
    return s


def dock_base():
    wl = P["dock_wall"]
    inner = _orient(
        _dock_profile(wl + 0.3).extrude(P["dock_l"] - 2 * wl - 0.6),
        P["dock_l"] - 2 * wl - 0.6,
    )
    plate = box(-150, 150, 0, 3, -200, 200).intersect(
        inner.translate((0, -wl - 0.3, 0))
    )
    # passive radiator, rear centre, firing down into the gap under the dock
    plate = plate.cut(cyl(P["pr_cut"] / 2, 10, (0, -1, -50), (0, 1, 0)))
    # four corner feet recesses (2 mm) and the engraved badge recess (0.6 mm)
    for sx in (-1, 1):
        for z in (-75, 20):
            plate = plate.cut(box(sx * 95 - 11, sx * 95 + 11, -0.01, 2.0, z - 7, z + 7))
    plate = plate.cut(box(-17.3, 17.3, -0.01, 0.6, 5, 20.1))
    return plate


# ---------------------------------------------------------------- fit check
def placeholders():
    t = P["tab_t"]
    gy = glass_center_y()
    tab = {
        "display panel": cq.Workplane("XY")
        .rect(P["panel_w"], P["panel_h"])
        .extrude(P["panel_t"])
        .translate((0, gy, t - P["glass_t"] - P["panel_t"])),
        "display driver board": cq.Workplane("XY")
        .rect(P["drv_w"], P["drv_h"])
        .extrude(P["drv_t"])
        .translate((58, 25, t - P["glass_t"] - P["panel_t"] - P["drv_t"] - 0.5)),
        "compute bay": cq.Workplane("XY")
        .rect(P["cpu_w"], P["cpu_h"])
        .extrude(P["cpu_t"])
        .translate((-70, 40, P["wall"] + 1)),
        "battery": cq.Workplane("XY")
        .rect(P["bat_w"], P["bat_h"])
        .extrude(P["bat_t"])
        .translate((-25, -P["tab_h"] / 2 + 50, P["wall"] + 0.5)),
    }
    dock = {
        "XVF3800": cyl(P["xvf_d"] / 2, P["xvf_t"], (0, 28, -25), (0, 1, 0)),
        "driver L": cyl(
            P["drv40_od"] / 2,
            P["drv40_depth"],
            (-P["dock_l"] / 2 + P["dock_wall"], 26, -8),
            (1, 0, 0),
        ),
        "driver R": cyl(
            P["drv40_od"] / 2,
            P["drv40_depth"],
            (P["dock_l"] / 2 - P["dock_wall"], 26, -8),
            (-1, 0, 0),
        ),
        "passive radiator": cyl(P["pr_od"] / 2, P["pr_depth"], (0, 3, -50), (0, 1, 0)),
        "ballast": box(
            -P["bal_l"] / 2, P["bal_l"] / 2, 3, 3 + P["bal_t"], -10, -10 + P["bal_w"]
        ),
    }
    return tab, dock


def fit_report(parts):
    tab_ph, dock_ph = placeholders()
    lines = []
    t = P["tab_t"]
    for name, ph in tab_ph.items():
        bb = ph.val().BoundingBox()
        inside = (
            bb.zmin >= P["wall"] - 0.01
            and bb.zmax <= t
            and abs(bb.xmin) < P["tab_w"] / 2
            and abs(bb.ymin) < P["tab_h"] / 2
        )
        hits = []
        for pn in ("tablet_shell", "tablet_bezel"):
            try:
                v = ph.intersect(parts[pn]).val().Volume()
            except Exception:
                v = 0.0
            if v > 1.0:
                hits.append(f"{pn} {v:.0f} mm3")
        lines.append(
            f"TABLET  {name:22s} {'OK ' if inside and not hits else 'CHECK'}  {'; '.join(hits)}"
        )
    for name, ph in dock_ph.items():
        hits = []
        for pn in ("dock_shell",):
            try:
                v = ph.intersect(parts[pn]).val().Volume()
            except Exception:
                v = 0.0
            if v > 1.0:
                hits.append(f"{pn} {v:.0f} mm3")
        lines.append(
            f"DOCK    {name:22s} {'OK ' if not hits else 'CHECK'}  {'; '.join(hits)}"
        )
    # placeholder vs placeholder
    names = list(dock_ph.items())
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            try:
                v = names[i][1].intersect(names[j][1]).val().Volume()
            except Exception:
                v = 0.0
            if v > 1.0:
                lines.append(
                    f"DOCK    {names[i][0]} overlaps {names[j][0]}: {v:.0f} mm3"
                )
    names = list(tab_ph.items())
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            try:
                v = names[i][1].intersect(names[j][1]).val().Volume()
            except Exception:
                v = 0.0
            if v > 1.0:
                lines.append(
                    f"TABLET  {names[i][0]} overlaps {names[j][0]}: {v:.0f} mm3"
                )
    return lines


def build():
    return {
        "tablet_bezel": tablet_bezel(),
        "tablet_shell": tablet_shell(),
        "tablet_hatch": tablet_hatch(),
        "loop_clip": loop_clip(),
        "midframe": midframe(),
        "dock_shell": dock_shell(),
        "dock_base": dock_base(),
    }


if __name__ == "__main__":
    out = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).parent / "out")
    out.mkdir(parents=True, exist_ok=True)
    parts = build()
    for name, wp in parts.items():
        cq.exporters.export(wp, str(out / f"{name}.step"))
        cq.exporters.export(
            wp, str(out / f"{name}.stl"), tolerance=0.05, angularTolerance=0.2
        )
        bb = wp.val().BoundingBox()
        print(
            f"{name:14s} {bb.xlen:7.1f} x {bb.ylen:7.1f} x {bb.zlen:6.1f} mm  vol {wp.val().Volume()/1000:7.1f} cm3"
        )
    cq.exporters.export(parts["midframe"].faces("<Z"), str(out / "midframe.dxf"))
    print()
    print("\n".join(fit_report(parts)))
