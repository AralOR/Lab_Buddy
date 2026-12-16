include <common.scad>
// 12 degrees: long legs open, view from the front and below
tilted(12.0) { case_halves(); panel_io(); display(); hub(); pi(); sw(); feet("12"); }
color([0.93,0.93,0.92]) translate([-1500,-1500,-17]) cube([3000,3000,1]);
