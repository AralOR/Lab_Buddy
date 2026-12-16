P = "../../preview/";
beige = [0.88,0.84,0.72];
module case_halves(dx=0) { color(beige) { translate([-dx,0,0]) import(str(P,"case_left.stl")); translate([dx,0,0]) import(str(P,"case_right.stl")); } }
module panel_io(dx=0) { translate([-dx,0,0]) { color([0.86,0.82,0.70]) import(str(P,"io_panel.stl")); color([0.05,0.35,0.15]) import(str(P,"dummy_io_board.stl")); } }
module display() color([0.07,0.09,0.16]) import(str(P,"dummy_display.stl"));
module hub(dx=0) translate([dx,0,0]) color([0.15,0.15,0.17]) import(str(P,"dummy_hub.stl"));
module fan(dx=0) translate([-dx,0,0]) color([0.55,0.38,0.28]) import(str(P,"dummy_fan.stl"));
module pi(dy=0) translate([0,dy,0]) { color([0.2,0.55,0.3]) import(str(P,"sled_pi5.stl")); color([0.1,0.6,0.2]) import(str(P,"dummy_pi.stl")); color([0.15,0.3,0.6]) import(str(P,"dummy_hat.stl")); }
module sw(dy=0) translate([0,dy,0]) { color([0.35,0.35,0.42]) import(str(P,"sled_switch.stl")); color([0.12,0.12,0.14]) import(str(P,"dummy_switch.stl")); }
module feet(mode="closed") { color([0.33,0.32,0.30]) import(str(P,"foot_pods.stl")); color([0.44,0.42,0.39]) import(str(P,str("legs_",mode,".stl"))); color([0.80,0.82,0.86]) import(str(P,str("magnets_",mode,".stl"))); }
// the case rests tilted on the leg tips + the bottom rear edge of the rear foot pod: front raised about the rear contact (Y 192.5, Z -16)
module tilted(a) translate([0,192.5,-16]) rotate([-a,0,0]) translate([0,-192.5,16]) children();
