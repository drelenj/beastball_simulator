#pragma once
#include "footwork.hpp"
#include <deque>
#include <algorithm>

namespace coverage {
using namespace footwork;
enum class Phase { Square, Shuffle, Pedal, Open, Match, Recover, Brake, Drive };
inline const char* label(Phase p) {
  constexpr const char* names[]={"Square","Shuffle","Pedal","Open","Match","Recover","Brake","Drive"};
  return names[int(p)];
}
struct Sample { double x,y,vx,vy; };
struct Order {
  Phase phase;
  Aim aim;
  int read_ms=-1, seen_ms=-1;
};
struct CoverTuning {
  double cushion=2.35;       // target depth while square, m
  double shoulder=.98;       // preferred lateral spacing on a vertical run, m
  double open_lead=.60;      // extra lookahead for opening, s
  double gain=1.65;          // velocity correction per metre of position error
  double drop=1.3;           // minimum change in approach speed to flag braking, m/s
};
// One marker in local coordinates (+x toward the defended end).
// Supply a sighting only on the requested ticks. No access to receiver commands.
class Cover {
  Timing clock;
  int next=0,seen=-1,previous=-1;
  Sample last{},prior{};
  std::deque<std::pair<int,Order>> queue;
  int side;
  double shade;
  bool running, reversing=false;
  Order active;
  CoverTuning cfg;
  Order decide(int t,const Body& b,const Limits& k) {
    const double delay=(t-seen+clock.reaction/ms)*.001+.095;
    const double dx=last.x+last.vx*delay-b.position[0]-b.velocity[0]*delay;
    const double dy=last.y+last.vy*delay-b.position[1]-b.velocity[1]*delay;
    const double gaze=std::atan2(dy,dx);
    auto order=[&](Phase ph, double x,double y,double chest,Mode mode) {
      double v=std::hypot(x,y);
      double dir=v>.03?std::atan2(y,x):b.travel.angle;
      return Order{ph,{dir,std::min(v,k.top),chest,gaze,mode},t,seen};
    };
    double closing=last.vx-b.velocity[0];
    bool threat=last.vx>2.45 && (-dx < .8+cfg.open_lead*std::max(0.,closing)
                                  || (last.vx>k.top*k.back && -dx<cfg.cushion+1));
    if(!running && (threat || dx>-.35 || last.vx<-.5)){
      running=true;
      if(std::abs(dy)>.42)side=dy>0?-1:1;
    }
    if(!running){
      double x=std::max(0.,last.vx+2.15*(dx+cfg.cushion));
      double y=.90*last.vy+2.2*(dy+shade);
      if(std::hypot(x,y)<.34)return order(Phase::Square,0,0,gaze,Mode::Shuffle);
      if(x>std::abs(y)*1.25)return order(Phase::Pedal,x,y,gaze,Mode::Back);
      return order(Phase::Shuffle,x,y,gaze,Mode::Shuffle);
    }
    const double v=speed(b);
    bool decel=prior.vx>0 && previous>=0 && prior.vx-last.vx>cfg.drop && last.vx<b.velocity[0]-.55;
    if(decel || last.vx<-.5)reversing=true;
    if(last.vx>3.4 && !decel && last.vx>b.velocity[0]+.5)reversing=false;
    if(reversing){
      // Hold the lateral lane through the stop. A reverse command still has
      // to turn the actual velocity under CX's finite lateral acceleration.
      double x=last.vx+cfg.gain*dx;
      double y=last.vy+cfg.gain*(dy+side*cfg.shoulder);
      double heading=std::atan2(y,x);
      if(v>1.4 && (decel || std::abs(yaw(heading-b.travel.angle))>64*rad)){
        double pace=decel?std::max(.8,last.vx-1.7):.9;
        if(decel && last.vx>1.5)heading=b.travel.angle;
        return order(Phase::Brake,pace*std::cos(heading),pace*std::sin(heading),heading,Mode::Forward);
      }
      return order(Phase::Drive,x,y,heading,Mode::Forward);
    }
    double x=last.vx+cfg.gain*(dx-std::clamp(dx,-.18,.62));
    // A defender with a head start can coast. Stay downfield through the open.
    x=std::max(x,.40*last.vx);
    if(dx>.70)x+=1.85*std::clamp(dx-.70,0.,1.6);
    if(previous>=0 && last.vx>prior.vx)
      x+=delay*std::min(k.drive,(last.vx-prior.vx)*1000./(seen-previous));
    double y=last.vy+cfg.gain*(dy+side*cfg.shoulder);
    double dir=std::atan2(y,x);
    bool opening=std::abs(yaw(b.torso.angle-dir))>65*rad && v<5.;
    bool beaten=dx>.7 || std::abs(dy)>1.85;
    Phase ph=opening?Phase::Open:(beaten?Phase::Recover:Phase::Match);
    if(opening && std::abs(yaw(dir-b.torso.angle))>179.99*rad)dir-=side*.01;
    return order(ph,x,y,dir,Mode::Forward);
  }
public:
  Cover(Timing tm,int leverage,bool moving,Aim initial,double initial_width,CoverTuning policy={}):
    clock(tm),side(leverage),shade(std::clamp(initial_width,-policy.shoulder,policy.shoulder)),running(moving),
    active{moving?Phase::Match:Phase::Square,initial},cfg(policy){}
  bool sense(int tick)const{return tick%(clock.sense/ms)==0;}
  Order step(int tick,const Body& self,const Limits& limits,const Sample* sight) {
    if(sight && sense(tick)){last=*sight;seen=tick;}
    if(tick>=next){
      next+=clock.cadence/ms;
      if(seen>=0 && seen>previous) {
        queue.emplace_back(tick+int(clock.reaction/ms),decide(tick,self,limits));
        prior=last; previous=seen;
      }
    }
    while(!queue.empty() && queue.front().first<=tick){
      active=queue.front().second;queue.pop_front();
    }
    return active;
  }
};
}
