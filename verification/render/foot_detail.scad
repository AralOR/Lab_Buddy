include <common.scad>
// right front foot pod, turned upside down (underside facing up): short leg open (6 degrees), long leg folded.
// pin = M3 x 45 screw (from the outer end); silver: O6 x 2 magnets (folded-position catch: one in the leg tip, one in the pocket ceiling)
rotate([0,180,0]) {
  color([0.33,0.32,0.30]) import(str(P,"foot_pods.stl"));
  color([0.44,0.42,0.39]) import(str(P,"legs_6.stl"));
  color([0.80,0.82,0.86]) import(str(P,"magnets_6.stl"));
}
