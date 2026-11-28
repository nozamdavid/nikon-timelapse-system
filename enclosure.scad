// Parametric Raspberry Pi 4 + relay enclosure. Own-source design.
// Units are millimetres. Render with: openscad -o enclosure-arceli.stl -D relay_variant=0 enclosure.scad
// Silent PC817 variant: openscad -o enclosure-pc817.stl -D relay_variant=1 enclosure.scad
$fn = 48;
relay_variant = 0; // 0 ARCELI relay, 1 silent PC817 board

// Conservative envelopes and service clearances
pi_xy = [86, 57]; pi_h = 18; pcb_clear = 3;
relay_xy = relay_variant == 0 ? [70, 40] : [52, 30];
relay_h = relay_variant == 0 ? 24 : 16;
terminal_pitch = relay_variant == 0 ? 5.08 : 3.50;
wall = 3; bottom = 3; lid = 3; corner_r = 5;
inner_x = pi_xy[0] + pcb_clear + relay_xy[0] + 12;
inner_y = max(pi_xy[1] + 2*pcb_clear, relay_xy[1] + 20);
inner_z = max(pi_h + 8, relay_h + 8);
outer = [inner_x + 2*wall, inner_y + 2*wall, inner_z + bottom + lid];

module rounded_box(size, r) {
  hull() for (x=[r,size[0]-r]) for (y=[r,size[1]-r])
    translate([x,y,0]) cylinder(r=r,h=size[2]);
}
module shell() {
  difference() {
    rounded_box(outer, corner_r);
    translate([wall,wall,bottom]) rounded_box([inner_x,inner_y,inner_z+1], max(1,corner_r-wall));
  }
}
module pi_standoffs() {
  // Pi 4 mounting pattern, measured centre coordinates from board origin.
  for (p=[[3.5,3.5],[82.5,3.5],[3.5,53.5],[82.5,53.5]])
    translate([wall+pcb_clear+p[0], wall+pcb_clear+p[1], bottom]) cylinder(d=7,h=5);
}
module relay_standoffs() {
  x0 = wall+pi_xy[0]+pcb_clear+12;
  for (p=[[3,3],[relay_xy[0]-3,3],[3,relay_xy[1]-3],[relay_xy[0]-3,relay_xy[1]-3]])
    translate([x0+p[0], wall+10+p[1], bottom]) cylinder(d=6,h=5);
}
module openings() {
  // USB camera cable, Ethernet, USB and power access on front/side walls.
  translate([-1,wall+8,bottom+6]) cube([wall+2,16,10]);
  translate([outer[0]-wall-1,wall+2,bottom+5]) cube([wall+2,18,12]);
  translate([wall+18,-1,bottom+6]) cube([18,wall+2,10]);
  // GPIO cable exit, high enough to avoid fouling the board.
  translate([wall+pi_xy[0]-2,outer[1]-wall-1,bottom+8]) cube([24,wall+2,8]);
  // Relay terminal access, sized for screwdriver and wires.
  translate([wall+pi_xy[0]+pcb_clear+8,outer[1]-wall-1,bottom+5]) cube([relay_xy[0]-8,wall+2,relay_h+5]);
  // Ventilation slots in lid area.
  for (x=[wall+10:10:outer[0]-wall-10]) translate([x,outer[1]/2-12,outer[2]-lid-1]) cube([4,24,lid+2]);
}
module lid() {
  difference() {
    rounded_box([outer[0],outer[1],lid], corner_r);
    // Four M3 clearance holes, printable without supports.
    for (p=[[8,8],[outer[0]-8,8],[8,outer[1]-8],[outer[0]-8,outer[1]-8]])
      translate([p[0],p[1],-1]) cylinder(d=3.4,h=lid+2);
    for (x=[wall+10:10:outer[0]-wall-10]) translate([x,outer[1]/2-12,-1]) cube([4,24,lid+2]);
  }
}

// Print enclosure upright and lid flat. No supports required.
part = "base";
if (part == "lid") {
  lid();
} else if ($preview) {
  color("lightgray") difference(){ union(){shell(); pi_standoffs(); relay_standoffs();} openings(); }
} else {
  difference(){ union(){shell(); pi_standoffs(); relay_standoffs();} openings(); }
}
