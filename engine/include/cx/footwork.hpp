#pragma once
#include <algorithm>
#include <cmath>
#include "cx/motion.hpp"
#include <numbers>

// SI units, radians, +x downfield and +y to the athlete's left at heading 0.
namespace footwork {
using namespace cx;
constexpr double rad = std::numbers::pi / 180.;
inline double yaw(double a) { return std::remainder(a,360*rad); }
inline double speed(const Body& b) {return std::hypot(b.velocity[0],b.velocity[1]);}

struct Aim {
  double heading, pace, chest, eyes;
  Mode mode = Mode::Forward;
};
inline Aim run(double degrees, double pace) {
  double a = rad*degrees;
  return {a,pace,a,a};
}
// Along-stem distance to the planned entry, with room for a pending step.
// Accounts for uninterrupted longitudinal braking only.
inline double approach(double cruise, double entry, double distance,
                       double v, double brake, double delay) {
  return std::min(cruise,std::sqrt(entry*entry+2*brake*std::max(0.,distance-v*delay)));
}
struct Technique {
  double quick=.155, long_step=.230; // seconds between steering decisions
  double inside=.58;                // fraction of turn authority on inside support
  double straight_tolerance=8*rad;  // small corrections usable with either foot
};
struct Steps {
  static constexpr double epsilon=1.e-9;
  static constexpr int cost_slices=8;
  Technique style{};
  int support=-1; // +1 left, -1 right. This is a support proxy, not foot IK.
  double remaining=0, authority=1;
  unsigned count=0;
  Aim held{};
  Command command(const Body& b,const Limits& k,Aim request) {
    double v=speed(b);
    if(remaining<=epsilon) {
      if(count++) support=-support;
      held=request;
      double error=yaw(held.heading-b.travel.angle);
      // Break exact 180-degree ties towards the outside of the support foot.
      if(std::abs(std::abs(error)-180*rad)<1e-10){
        error=-support*180*rad;
        held.heading=b.travel.angle+error;
      }
      authority=error*support>style.straight_tolerance ? style.inside : 1.;
      double stride=style.quick+(style.long_step-style.quick)*std::clamp(v/k.top,0.,1.);
      remaining+=stride;
    }
    remaining-=k.dt;
    double delta=yaw(held.heading-b.travel.angle);
    // Constrain requested steering, leave the combined force allocation to cx.
    double budget=authority*k.dt*(v>0?k.side/v:k.torso);
    double direction=b.travel.angle+std::clamp(delta,-budget,budget);
    double dv=held.pace-v;
    double drive=std::clamp(dv/(k.dt*(dv<0?k.brake:k.drive)),-1.,1.);
    // Cue changes are independent of the latched leg plan. CX limits both rates.
    return {direction,request.chest,request.eyes,held.mode,drive};
  }
};
}

namespace footwork {
// Preserve the intended speed through the support interval, not the
// acceleration sample at its first millisecond.
inline Command steer(Steps &s,const Body &b,const Limits &k,Command c) {
  auto v=speed(b);
  // A servo saturates drive on an error of a centimetre a second. Held for a
  // step that is a sprint or a dead stop, so hold the speed it asked for.
  double pace=c.pace>=0 ? std::min(c.pace,k.top) : c.drive>0 ? v+c.drive*(k.top-v) : v*(1+c.drive);
  // Below the walk-to-run speed both feet share the ground and he shifts his
  // weight freely. Only a running man is committed to the foot he is on.
  if (v<k.walk) {
    s.remaining=0;
    return c;
  }
  // He can always stop pushing. Only a new direction or more pace needs a foot.
  if (c.pace<0 && c.drive==0 && s.remaining>Steps::epsilon) {
    s.held.pace=v;
    if (c.direction==b.travel.angle) s.held.heading=b.travel.angle;
  }
  auto out=s.command(b,k,{c.direction,pace,c.torso,c.gaze,c.mode});
  out.holding_set=c.holding_set;
  return out;
}
// H14 training heading mean-square errors at 200 ms, radians squared.
constexpr double velocity_error=.01934596059808708;
constexpr double chest_error=.20733346914555797;
inline double weight(double judgement,double excess,double variance) {
  return judgement*velocity_error/(velocity_error+chest_error+excess+variance);
}
}
