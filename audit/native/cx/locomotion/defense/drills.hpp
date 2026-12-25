#pragma once
#include "footwork.hpp"
#include <fstream>
#include <sstream>
#include <iostream>
#include <iomanip>
#include <deque>
using namespace footwork;
using std::string;
using std::ofstream;
Rules read_standards(const string& path) {
  std::ifstream f(path);
  if(!f)throw std::runtime_error("Cannot open "+path);
  Rules p;
  for(string line;std::getline(f,line);) {
    line=line.substr(0,line.find('#'));
    auto eq=line.find('=');
    if(eq==string::npos)continue;
    std::istringstream keys(line.substr(0,eq)),vals(line.substr(eq+1));
    for(string key;keys>>key;){
      double val;
      if(!(vals>>val)) throw std::runtime_error("Bad standard "+key);
      p.values[key]=val;
    }
  }
  return p;
}
Ratings card(double value){
  Ratings r;
  r.value.fill(value);
  return r;
}
struct Actor {
  Body b{};
  Limits k;
  Steps feet{};
  Actor(const Rules&p,double rating,double x,double y,double v,double deg,int foot=-1):
    k(card(rating),p){
    b.height=p["avg_height"]; b.mass=p["avg_mass"]; b.standing_reach=p["avg_reach"];
    b.arm_span=b.height;
    build_body(b,p);
    feet.support=foot;
    b.position={x,y,0};
    b.travel.angle=b.torso.angle=b.gaze.angle=deg*rad;
    b.velocity={v*std::cos(deg*rad),v*std::sin(deg*rad),0};
  }
  void step(Aim a){cx::move(b,k,feet.command(b,k,a));}
};
struct Look {double x,y,vx,vy,chest;};
// Experimental isolated mark. Only uses delayed, sampled runner observations.
// No access to the runner's target, play clock, route, next foot or future state.
struct Reader {
  Timing time;
  int next=0;
  std::deque<std::pair<int,Aim>> pending;
  Look last{};
  Aim active{0,0,180*rad,180*rad,Mode::Back};
  double trust;
  Reader(const Rules&p,double r,double trust):time(timing(card(r),p)),trust(trust){}
  Aim read(int tick,const Body& b,const Body& a) {
    if(tick%(time.sense/ms)==0)
      last={a.position[0],a.position[1],a.velocity[0],a.velocity[1],a.torso.angle};
    if(tick>=next){
      next+=time.cadence/ms;
      double dx=last.x-b.position[0], dy=last.y-b.position[1];
      bool square=dx < -1.1 && speed(b)<5 && last.vx>=0;
      double chest_weight=square?trust:0.;
      double lateral=last.vy*(1-chest_weight)+
        chest_weight*std::sin(last.chest)*std::max(3.,std::hypot(last.vx,last.vy));
      double px=dx+.37*last.vx+(square?2.5:0.);
      double py=dy+.38*lateral;
      // Preserve outside leverage while running shoulder to shoulder.
      if(!square && std::abs(dx)<2 && std::abs(dy)<1.7 && last.vx>3 &&
          b.velocity[0]>4 && std::abs(last.vy)<.8)py+=std::copysign(1.05,-dy);
      double dir=std::atan2(py,px);
      double want=std::min(square?4.6:10.3,std::hypot(px,py)*3.6);
      if(speed(b)>1.4 && std::abs(yaw(dir-b.travel.angle))>65*rad)
        want=std::min(1.35,want);
      double chest=square?std::atan2(dy,dx):dir;
      pending.push_back({tick+int(time.reaction/ms),{dir,want,chest,chest,
          square?Mode::Shuffle:Mode::Forward}});
    }
    while(!pending.empty()&&pending.front().first<=tick){
      active=pending.front().second;pending.pop_front();
    }
    return active;
  }
};
struct Plan {string name; int ms_end; double speed,depth,width,def_speed;};
const Plan plans[]={{"release",2050,0,3.1,0,0},{"return",2440,7.6,-.55,1.25,7.5},
                    {"bend",2630,7.8,3.7,-.9,0},{"glance",2050,3.8,-1.1,-1.05,3.7}};
Aim script(const string& name,int t,const Actor& a,int mirror,bool sell,bool preview) {
  auto steer=[&](double d,double v){return run(mirror*d,v);};
  if(name=="release"){
    if(t<490) {
      Aim j=steer(9,t<300?2.9:1.9);
      if(sell&&t>=80)j.chest=j.eyes=mirror*53*rad;
      return j;
    }
    if(t<1030)return steer(-54,10);
    return steer(0,10);
  }
  if(name=="return"){
    double x=a.b.position[0];
    if(x<4.85 && std::abs(a.b.travel.angle)<1.e-9){
      double pace=preview?approach(7.6,1.55,5.-x,speed(a.b),a.k.brake,
                          a.feet.style.quick+(a.feet.style.long_step-a.feet.style.quick)*speed(a.b)/a.k.top):7.6;
      return steer(0,pace);
    }
    Aim turn=steer(-158, std::abs(a.b.travel.angle)<125*rad?1.65:9.7);
    turn.eyes=-mirror*176*rad;
    return turn;
  }
  if(name=="bend"){
    if(t<310)return steer(0,7.8);
    if(t<1250)return steer(42,8.7);
    return steer(-22,9.6);
  }
  Aim j=steer(0,10);
  if(t>=810 && t<1630)j.eyes=mirror*130*rad;
  return j;
}
double dist(const Actor& a,const Actor& b) {
  return std::hypot(a.b.position[0]-b.b.position[0],a.b.position[1]-b.b.position[1]);
}
struct Result{
  double min_gap=1e9,gap1=0,closest_t=0,peak_x=0,finish=0,min_speed=1e9;
  double dx1=0,dy1=0,reversed=-1;
  Body end{};
};
void trace(ofstream& f,const Actor&a){
  auto& b=a.b;
  f<<','<<b.position[0]<<','<<b.position[1]<<','<<speed(b)<<','<<b.travel.angle/rad
   <<','<<b.torso.angle/rad<<','<<b.gaze.angle/rad<<','<<a.feet.support<<','<<a.feet.count
   <<','<<a.feet.held.pace<<','<<a.feet.authority;
}
Result trial(const Rules&p,Plan plan,ofstream* log=nullptr,int mirror=1,double trust=.8,
             bool sell=true,bool preview=true,int foot=-1,double rate=.85){
  bool chase=plan.def_speed>0;
  Actor a(p,rate,0,0,plan.speed,0,mirror*foot),
        b(p,rate,plan.depth,mirror*plan.width,plan.def_speed,0,mirror);
  if(!chase)b.b.travel.angle=b.b.gaze.angle=b.b.torso.angle=mirror*180*rad;
  Reader player(p,rate,trust);
  player.active=run(chase?0:mirror*180,plan.def_speed);
  Result r;
  for(int i=0;i<=plan.ms_end;i++){
    if(log&&i%10==0){
      *log<<plan.name<<','<<i;
      trace(*log,a);trace(*log,b);
      *log<<','<<dist(a,b)<<'\n';
    }
    if(dist(a,b)<r.min_gap){r.min_gap=dist(a,b);r.closest_t=i*.001;}
    if(i==1000){r.gap1=dist(a,b);r.dx1=b.b.position[0]-a.b.position[0];
      r.dy1=b.b.position[1]-a.b.position[1];}
    r.peak_x=std::max(r.peak_x,a.b.position[0]);
    r.min_speed=std::min(r.min_speed,speed(a.b));
    if(r.reversed<0&&a.b.velocity[0]<0)r.reversed=i*.001;
    if(i==plan.ms_end)break;
    auto decision=player.read(i,b.b,a.b);
    a.step(script(plan.name,i,a,mirror,sell,preview));b.step(decision);
  }
  r.end=a.b;
  r.finish=dist(a,b);
  return r;
}
