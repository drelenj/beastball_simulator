// Observer only. Include at the trap log site just before s.traps.row.
// Report clearance to the nearest physical surface over the next tick,
// using the same relative translations as the reviewed contact law.
const auto &b = a.body;
const auto &chest = b.parts[size_t(Part::Torso)];
auto face = b.diving || b.prone ? b.dive_axis : direction(b.torso.angle,0);
Vec right{-face[1],face[0],0};
double c=1-b.dive_tilt;
auto up=scale(face,std::sqrt(1-c*c));
up[2]=c;
Vec forward{face[0]*c,face[1]*c,-std::sqrt(1-c*c)};
auto world=[&](Vec p) {
  auto centre=b.position;
  centre[2]+=c*b.com_height+b.dive_tilt*chest.radius;
  return add(centre,add(scale(up,p[2]-b.com_height),
               add(scale(right,p[1]),scale(forward,p[0]))));
};
double clearance=1.;
std::string part;
auto measure=[&](Vec from, Vec to, double radius, Vec velocity, std::string name){
  auto next=add(ball.position,scale(sub(ball.velocity,velocity),l.p["tick_us"]/second));
  auto q=contact::closest({from,to},{ball.position,next});
  double gap=std::sqrt(q.squared)-radius-ball.material.diameter/2;
  if(gap<clearance) { clearance=gap;part=name; }
};
measure(world(chest.from),world(chest.to),chest.radius,b.velocity,"chest");
for(int i=0;i<2;++i){
  auto &arm=b.parts[size_t(i?Part::RArm:Part::LArm)];
  auto &hand=b.parts[size_t(i?Part::RHand:Part::LHand)];
  auto elbow=world(add(scale(add(arm.from,arm.to),.5),arm.elbow));
  measure(elbow,reach[i].wrist,arm.radius,reach[i].velocity,i?"R_forearm":"L_forearm");
  measure(reach[i].wrist,reach[i].tip,hand.radius,reach[i].velocity,i?"R_hand":"L_hand");
}
std::cerr<<seed<<','<<time/ms<<','<<part<<','<<clearance<<','<<b.dive_tilt<<'\n';
