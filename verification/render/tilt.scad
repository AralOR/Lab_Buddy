include <common.scad>
// left: flat (legs closed), middle: 6 degrees (short leg), right: 12 degrees (long leg) - from the side
translate([0,-330,0]) { case_halves(); display(); feet("closed"); }
tilted(6.0) { case_halves(); display(); feet("6"); }
translate([0,330,0]) tilted(12.0) { case_halves(); display(); feet("12"); }
color([0.7,0.7,0.7]) translate([-150,-520,-17]) cube([300,1100,1]);
