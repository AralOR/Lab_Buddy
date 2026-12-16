include <common.scad>
// cable routes: case cut at Z 72; display and cables shown in full
color(beige) { import("cut_cable_left.stl"); import("cut_cable_right.stl"); }
hub(); pi(); sw();
color([0.07,0.09,0.16,0.85]) import(str(P,"dummy_display.stl"));
color([0.30,0.30,0.30,0.35]) import(str(P,"dummy_display_plugs.stl"));
color([0.30,0.30,0.30]) import(str(P,"dummy_pi_plugs.stl"));
color([0.85,0.15,0.15]) import(str(P,"cable_0.stl"));   // Pi USB-C (angle adapter + straight 5 A extension, facing forward + loop)
color([0.15,0.35,0.95]) import(str(P,"cable_1.stl"));   // HDMI FPC
color([0.95,0.55,0.10]) import(str(P,"cable_2.stl"));   // display micro USB
color([0.10,0.75,0.80]) import(str(P,"cable_3.stl"));   // hub Micro-B
color([0.95,0.85,0.10]) import(str(P,"cable_4.stl"));   // hub 12 V
color([0.60,0.25,0.80]) import(str(P,"cable_6.stl"));   // switch DC (inlet on the right: per the TP-Link manual)
feet();
