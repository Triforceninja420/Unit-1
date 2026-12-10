// Unit-1: AK45-10 V3.0 knee block parts, all six sizes (geometry and sources: cad/ak45_knee_lib.scad; numbers:
// sim/ak45_knee.py, docs/AK45_KNEE_BLOCK.md). Units: mm. Knee frame: x = knee axis (+ lateral), y distal, z front.
//
// openscad --hardwarnings -D 'variant="HD-M"' -D 'part="femur"' -o femur_HD-M.stl cad/ak45_knee.scad
// part: "femur" (printed femur: bar, neck, motor cup, extension stop lug), "plate" (6061 floor plate with the drum-2 hub),
//       "yoke" (printed shank yoke: cheek A on the rotor, cheek B on the tube, bridge = stop face), "tube" (304 knee tube),
//       "motor" (AK45-10 envelope from the drawing), "assembly" (all, at knee angle `knee`), "section" (assembly cut at z = 0)
// variant: "S", "HD-S", "M", "HD-M", "L", "HD".
variant = "S";
part    = "assembly";
knee    = 0;        // knee flexion for the assembly render, deg (hard stops at -5 and 140)
$fn = 72;
include <ak45_knee_lib.scad>

module ak_assembly() {
    color("lightgray") ak_femur();
    color("silver") ak_plate();
    color("gold") ak_tube();
    color("dimgray") ak_motor();
    rotate([-knee, 0, 0]) {
        color("steelblue") ak_yoke();
        // stage-1 drum (screwed to cheek B) and stage-2 drum (free on the hub): envelopes of cad/knee_assist.scad drums
        color("orange") translate([ak_xd1, 0, 0]) rotate([0, 90, 0]) difference() { cylinder(r = ak_drum_r, h = 6); translate([0, 0, -1]) cylinder(d = ak_pin + 0.15, h = 8); }
    }
    if (variant != "S") color("tan") translate([ak_xd2, 0, 0]) rotate([0, 90, 0]) difference() { cylinder(r = ak_drum_r, h = 6); translate([0, 0, -1]) cylinder(d = ak_hub_od + 0.15, h = 8); }
}

if (part == "femur") ak_femur();
else if (part == "plate") ak_plate();
else if (part == "yoke") ak_yoke();
else if (part == "tube") ak_tube();
else if (part == "motor") ak_motor();
else if (part == "assembly") ak_assembly();
else if (part == "section") difference() { ak_assembly(); translate([-50, -300, 0]) cube([200, 600, 100]); }
