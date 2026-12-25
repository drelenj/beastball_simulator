#pragma once
#include "actors.hpp"
#include "cx/air.hpp"
using namespace cx::air;
constexpr double rating=.85;
inline Athlete player(const Actor& a){
  Athlete h{};h.id="attack";h.body=a.b;h.body.pose=Pose::Exposed;h.ratings=card(rating);return h;
}
inline int preparation(const Throwing& motor,const Actor& a){
  auto d=motor.launch(player(a),{Style::Over,1,0,0});
  return (d.load+d.action+ms-1)/ms;
}
// Inverse pass/shot planning. Solve for the initial world velocity by correcting
// the measured miss of each free-flight trial. No adjustments once in flight.
inline std::optional<State> deliver(const Throwing& motor,const Flight& f,const Actor& a,
                                     Vec goalpoint,int time,Random* aim,Random* pace){
  auto h=player(a);
  Vec start=motor.release_arm(h.body,Style::Over,false).tip;
  double t=time*.001;
  Vec v=scale(sub(goalpoint,start),1/t);v[2]+=f.gravity*t*.5;
  for(int i=0;i<12;++i){
    State s{start,v};
    for(int j=0;j<time;j++)s=f.free(s,.001);
    Vec error=sub(goalpoint,s.p);
    if(norm(error)<1.e-6)break;
    if(i==11)return {};
    v=add(v,scale(error,1/t));
  }
  auto rel=sub(v,a.b.velocity);
  Request q{Style::Over,1,std::atan2(rel[1],rel[0]),std::atan2(rel[2],std::hypot(rel[0],rel[1]))};
  if(q.elevation < -motor.p["down_deg"]*deg || q.elevation>motor.p["up_deg"]*deg)return {};
  auto unit=motor.launch(h,q);q.speed=norm(rel)/norm(unit.relative);
  if(q.speed>unit.cap || q.speed<=0)return {};
  return motor.launch(h,q,aim,pace).ball();
}
