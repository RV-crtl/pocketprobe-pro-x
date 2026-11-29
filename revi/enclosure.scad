// Rounded case concept, not mechanically qualified.
$fn=72;
module rounded(w,d,h,r){linear_extrude(height=h)hull(){for(x=[r,w-r],y=[r,d-r])translate([x,y])circle(r=r);}}
module lid(){difference(){rounded(104,92,3,9);translate([33.5,27.5,-1])cube([29,29,5]);for(p=[[29,73],[42,73],[64,73],[53,79],[53,67]])translate([p[0],p[1],-1])cylinder(d=7,h=5);for(p=[[7,7],[97,7],[7,85],[97,85]])translate([p[0],p[1],-1])cylinder(d=3,h=5);}}
module base(){difference(){rounded(104,92,26,9);translate([2,2,2])rounded(100,88,25,7);for(y=[35,42,49])translate([-1,y-3,9])cube([5,6,8]);translate([100,13,8])cube([5,10,7]);translate([100,31,7])cube([5,24,10]);for(x=[17,34,52,70,81])translate([x-6,88,8])cube([12,5,10]);translate([35,-1,8])cube([45,5,13]);}for(p=[[7,7],[97,7],[7,85],[97,85]])translate([p[0],p[1],2])difference(){cylinder(d=6,h=5);cylinder(d=2.5,h=6);}}
base();translate([113,0,0])lid();
