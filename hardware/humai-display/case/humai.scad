// Confidential: for internal use only.
// Humai: open-source 10.1" smart display case
// Fabric-wrapped speaker base, walnut end caps, walnut screen frame.
//
// Units: mm. Axes: X = width, Y = depth (front is -Y), Z = up.
// Pick what to render with `part`, then F6 / F7 (export STL) in OpenSCAD.
//
//   assembly    everything in place (preview only)
//   exploded    everything pulled apart (preview only)
//   base        printed speaker shell (PETG), gets wrapped in fabric
//   bottom      printed bottom plate with Pi 5 + amp standoffs
//   cap_left    walnut end cap with USB-C power cut-out
//   cap_right   walnut end cap with mic-mute switch slot
//   frame       walnut screen frame (CNC from 25 mm board)
//   frame_back  printed back cover for the frame
//
// MEASURE YOUR DISPLAY FIRST. Defaults fit a common 10.1" 1280x800
// DSI/HDMI IPS module (235 x 143 x 6 mm glass, ~217 x 136 mm active).

part = "assembly"; // [assembly, exploded, base, bottom, cap_left, cap_right, frame, frame_back]

/* [Display module] */
lcd_w = 235.0; // glass width
lcd_h = 143.0; // glass height
lcd_t = 6.0; // glass + panel thickness
view_w = 220.0; // visible window in the frame (a bit larger than active area)
view_h = 138.0;
lcd_clear = 0.4; // fit clearance around the glass

/* [Screen frame] */
frame_w = 262.0;
frame_h = 172.0;
frame_t = 22.0; // finished walnut thickness
frame_r = 10.0; // corner radius
frame_lip = 3.0; // wood in front of the glass
back_t = 3.0; // back cover thickness
tilt = 18; // lean-back angle in degrees
float_gap = 2.0; // air gap between frame and base top
tenon_w = 160.0;
tenon_t = 10.0;
tenon_l = 30.0; // depth of the stem inside the base
cable_w = 26.0; // DSI ribbon / HDMI flat cable channel
cable_t = 3.5;

/* [Speaker base] */
base_l = 280.0; // overall width including caps
base_d = 120.0; // depth
base_h = 84.0; // height
base_r = 30.0; // profile corner radius
wall = 3.0;
cap_t = 10.0; // walnut cap thickness
cap_lip = 6.0; // tongue that plugs into the shell
fit = 0.3;
slot_y = 5.0; // where the frame stem enters the base top

/* [Acoustics] */
spk_d = 52.0; // driver cut-out (e.g. 2" full-range drivers)
spk_x = 78.0; // driver centre offset from middle
spk_z = 44.0;
spk_up = 15; // drivers aim slightly upward
grille_hole = 4.0;
grille_pitch = 6.0;
mic_spacing = 32.0; // match your mic array (XVF3800 etc.)
mic_hole = 3.0;
mic_y = -32.0;

/* [Bottom plate] */
bot_open_w = 226.0;
bot_open_d = 58.0; // must stay inside the flat bottom (base_d - 2 * base_r)
bot_t = 3.0;

$fn = 64;
shell_l = base_l - 2 * cap_t;
eps = 0.01;

// ---------- helpers ----------

module rrect(w, h, r) {
  offset(r = r) offset(delta = -r) square([w, h], center = true);
}

// Side profile of the base in the YZ plane (2D x = Y, 2D y = Z).
module base_profile(inset = 0) {
  translate([0, base_h / 2]) rrect(base_d - 2 * inset, base_h - 2 * inset, max(base_r - inset, 1));
}

// Extrude a YZ profile along X, centred.
module along_x(len) {
  rotate([90, 0, 90]) linear_extrude(height = len, center = true) children();
}

// Transform from frame-local space to world space.
// Frame local: X across, Y = thickness (0 front face .. frame_t back), Z up from bottom edge.
// Lifted so the lowest (rear) bottom edge clears the base top by float_gap.
module frame_place() {
  translate([0, slot_y - frame_t / 2, base_h + float_gap + frame_t * sin(tilt)]) rotate([-tilt, 0, 0]) children();
}

module grille(d) {
  n = ceil(d / grille_pitch);
  intersection() {
    circle(d = d);
    for (i = [-n:n], j = [-n:n])
      translate([i * grille_pitch + (j % 2) * grille_pitch / 2, j * grille_pitch * 0.866])
        circle(d = grille_hole, $fn = 16);
  }
}

// ---------- base shell ----------

module tenon_shape(c = 0) {
  // stem below the frame, in frame-local space
  translate([-(tenon_w + c) / 2, (frame_t - tenon_t - c) / 2, -tenon_l - c])
    cube([tenon_w + c, tenon_t + c, tenon_l + c + eps]);
}

module base_shell() {
  difference() {
    union() {
      difference() {
        along_x(shell_l) base_profile();
        along_x(shell_l + 2) base_profile(wall);
      }
      // sleeve around the frame stem, keeps it from wobbling
      intersection() {
        along_x(shell_l) base_profile();
        frame_place() tenon_shape(2 * wall + 0.6);
      }
      // screw bosses for the bottom plate
      for (sx = [-1, 1], sy = [-1, 1])
        translate([sx * (bot_open_w / 2 + 6), sy * (bot_open_d / 2 - 6), 0])
          cylinder(d = 8, h = 10);
    }
    // stem slot + cable pass-through in the sleeve floor
    frame_place() {
      tenon_shape(0.6);
      translate([-cable_w / 2 - 1, (frame_t - cable_t) / 2 - 1, -tenon_l - 20]) cube([cable_w + 2, cable_t + 2, 25]);
    }
    // speaker grilles, drilled at the upward aim angle
    for (sx = [-1, 1])
      translate([sx * spk_x, -base_d / 2, spk_z]) rotate([90 - spk_up, 0, 0])
        translate([0, 0, -20]) linear_extrude(40) grille(spk_d);
    // mic holes on top, in front of the screen
    for (sx = [-1, 1], sy = [-1, 1])
      translate([sx * mic_spacing / 2, mic_y + sy * mic_spacing / 2, base_h - 20])
        cylinder(d = mic_hole, h = 21, $fn = 24);
    // rear vents
    for (i = [-6:6])
      translate([i * 12, base_d / 2, 42]) rotate([90, 0, 0]) hull() {
        translate([0, -5, -wall - 1]) cylinder(d = 4, h = 2 * wall + 2, $fn = 16);
        translate([0, 5, -wall - 1]) cylinder(d = 4, h = 2 * wall + 2, $fn = 16);
      }
    // bottom service opening
    translate([0, 0, -1]) cube([bot_open_w, bot_open_d, 2 * wall + 2], center = true);
    // pilot holes in bosses (M3 heat-set inserts)
    for (sx = [-1, 1], sy = [-1, 1])
      translate([sx * (bot_open_w / 2 + 6), sy * (bot_open_d / 2 - 6), -1])
        cylinder(d = 4.2, h = 9);
  }
}

// ---------- bottom plate ----------

module bottom_plate() {
  pw = bot_open_w + 24;
  pd = bot_open_d;
  difference() {
    union() {
      translate([0, 0, -bot_t / 2]) cube([pw, pd, bot_t], center = true);
      // Raspberry Pi 5 standoffs (58 x 49 hole pattern)
      for (hx = [-29, 29], hy = [-24.5, 24.5])
        translate([-40 + hx, hy, 0]) cylinder(d = 6, h = 6);
      // amplifier board standoffs (adjust to your board)
      for (hx = [-15, 15], hy = [-15, 15])
        translate([55 + hx, hy, 0]) cylinder(d = 6, h = 5);
    }
    for (hx = [-29, 29], hy = [-24.5, 24.5])
      translate([-40 + hx, hy, -bot_t - 1]) cylinder(d = 2.5, h = 10);
    for (hx = [-15, 15], hy = [-15, 15])
      translate([55 + hx, hy, -bot_t - 1]) cylinder(d = 2.5, h = 10);
    // countersunk screws into the shell bosses
    for (sx = [-1, 1], sy = [-1, 1])
      translate([sx * (bot_open_w / 2 + 6), sy * (bot_open_d / 2 - 6), -bot_t - eps]) {
        cylinder(d = 3.4, h = bot_t + 1);
        cylinder(d1 = 6.5, d2 = 3.4, h = 1.8);
      }
    // recesses for rubber feet
    for (sx = [-1, 1], sy = [-1, 1])
      translate([sx * (pw / 2 - 12), sy * (pd / 2 - 9), -bot_t - eps]) cylinder(d = 10.5, h = 1);
  }
}

// ---------- walnut end caps ----------

module end_cap(side = 1) {
  // side = -1 left, 1 right. Built at the origin, outer face at x = 0, lip toward -x.
  difference() {
    union() {
      // main slab with a small chamfered outer edge
      hull() {
        rotate([90, 0, 90]) linear_extrude(cap_t - 1.5) base_profile();
        rotate([90, 0, 90]) linear_extrude(cap_t) base_profile(1.5);
      }
      // tongue into the shell; also clamps the fabric edge
      translate([-cap_lip, 0, 0]) rotate([90, 0, 90]) linear_extrude(cap_lip + eps) difference() {
        base_profile(wall + fit);
        base_profile(wall + fit + 3);
      }
    }
    if (side < 0) {
      // USB-C PD panel-mount socket, rear bottom
      translate([-cap_lip - 1, 32, 20]) rotate([0, 90, 0]) linear_extrude(cap_t + cap_lip + 2)
        offset(r = 1.5) square([4, 10], center = true);
    } else {
      // mic mute slide switch, top rear
      translate([-cap_lip - 1, 22, base_h - 20]) rotate([0, 90, 0]) linear_extrude(cap_t + cap_lip + 2)
        offset(r = 1) square([4, 12], center = true);
    }
  }
}

// ---------- walnut screen frame ----------

module frame_body() {
  // frame-local space: front face at y = 0
  difference() {
    union() {
      // slab with a soft front edge (2 mm roundover approximation)
      hull() {
        translate([0, 2, frame_h / 2]) rotate([-90, 0, 0])
          linear_extrude(frame_t - 2) rrect(frame_w, frame_h, frame_r);
        translate([0, 0, frame_h / 2]) rotate([-90, 0, 0])
          linear_extrude(frame_t) rrect(frame_w - 4, frame_h - 4, frame_r - 2);
      }
      tenon_shape(0);
    }
    // viewing window
    translate([0, -1, frame_h / 2]) rotate([-90, 0, 0])
      linear_extrude(frame_lip + 2) rrect(view_w, view_h, 3);
    // display pocket from the back
    translate([0, frame_lip, frame_h / 2]) rotate([-90, 0, 0])
      linear_extrude(frame_t) rrect(lcd_w + 2 * lcd_clear, lcd_h + 2 * lcd_clear, 1.5);
    // back cover rebate
    translate([0, frame_t - back_t, frame_h / 2]) rotate([-90, 0, 0])
      linear_extrude(back_t + 1) rrect(lcd_w + 10, lcd_h + 10, 4);
    // cable channel down through the stem
    translate([-cable_w / 2, (frame_t - cable_t) / 2, -tenon_l - 1]) cube([cable_w, cable_t, tenon_l + 22]);
  }
}

module frame_back() {
  difference() {
    translate([0, 0, frame_h / 2]) rotate([-90, 0, 0])
      linear_extrude(back_t) rrect(lcd_w + 10 - 0.4, lcd_h + 10 - 0.4, 3.8);
    // vent slots
    for (i = [-8:8])
      translate([i * 12, -1, frame_h / 2]) rotate([-90, 0, 0])
        linear_extrude(back_t + 2) rrect(4, 60, 2);
    // corner screw holes
    for (sx = [-1, 1], sz = [-1, 1])
      translate([sx * (lcd_w / 2 + 1), -1, frame_h / 2 + sz * (lcd_h / 2 + 1)]) rotate([-90, 0, 0])
        cylinder(d = 2.8, h = back_t + 2);
  }
}

// ---------- views ----------

module assembly(ex = 0) {
  color("#3d3b38") base_shell();
  color("#55504a") translate([0, 0, -ex]) bottom_plate();
  color("#6b4428") translate([-base_l / 2 - ex, 0, 0]) mirror([1, 0, 0]) translate([-cap_t, 0, 0]) end_cap(-1);
  color("#6b4428") translate([base_l / 2 - cap_t + ex, 0, 0]) end_cap(1);
  frame_place() translate([0, 0, ex * 1.2]) {
    color("#6b4428") frame_body();
    color("#111") translate([0, frame_lip, frame_h / 2]) rotate([-90, 0, 0])
      linear_extrude(lcd_t) rrect(lcd_w, lcd_h, 1.5);
    color("#888") translate([0, frame_t - back_t + ex * 0.4, 0]) frame_back();
  }
}

if (part == "assembly") assembly(0);
else if (part == "exploded") assembly(45);
else if (part == "base") base_shell();
else if (part == "bottom") rotate([180, 0, 0]) bottom_plate();
else if (part == "cap_left") rotate([0, -90, 0]) end_cap(-1);
else if (part == "cap_right") rotate([0, -90, 0]) end_cap(1);
else if (part == "frame") rotate([90, 0, 0]) frame_body();
else if (part == "frame_back") rotate([90, 0, 0]) frame_back();
