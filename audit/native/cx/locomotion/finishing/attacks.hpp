#pragma once
#include "actors.hpp"
#include "coverage.hpp"
#include "cx/air.hpp"
using namespace cx::air;
using coverage::Cover;
constexpr double rating=.85;
struct Drill {
  string key;
  int pass_ms, flight_ms, jump_ms, hold_ms, shot_ms;
  double target_y, target_z;
};
// Release times on passes. A shot starts its wind-up only after possession.
const Drill drills[]={
  {"wing",450,785,1055,0,240,1.35,1.60},
  {"seam",450,490,950,65,302,-1.80,1.55},
  {"wall",-1,0,160,125,510,-1.85,2.05},
  {"centre",-1,0,160,125,510,0.,1.42}
};
struct Option {
  bool lead=true,jump=true;
  int timing=0,seed=-1;
  double pace=1;
};
struct Data {
  string result="timeout";
  int caught=-1,shot=-1,end=0,points=0;
  double keeper_drift=0,min_error=100,pass_peak=0,grip=0,shot_speed=0,shot_height=0,
    catch_lift=0,shot_lift=0,range=0;
  Vec final{};
};
inline Athlete player(const Actor& a){
  Athlete h{};h.id="attack";h.body=a.b;h.body.pose=Pose::Exposed;h.ratings=card(rating);return h;
}
inline void stride(Actor& a,Aim aim,bool jump){
  auto c=a.feet.command(a.b,a.k,aim);c.jump=jump;cx::move(a.b,a.k,c);
}
inline Vec hand(const Actor& a,bool wing){
  return add(a.b.position,wing?Vec{0.,.33,2.10}:Vec{-.18,.30,1.65});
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
// Contest area is deliberately coarse. Width and height approximate a raised
// block or spread keeper. Gaps are open outside the envelope.
inline bool reaches(Vec point,const Actor& a,bool keeper){
  auto dp=sub(point,a.b.position);
  double w=keeper?1.03:.68, h=a.b.standing_reach+(keeper?-.14:0.);
  double lateral=std::abs(dp[1]);
  return std::abs(dp[0])<.30 && lateral<=w+.1 && dp[2]>=-.10 &&
    dp[2]<=h+.10-.47*std::pow(lateral/w,2);
}
inline Vec world(const Match&m,Vec pos){
  return add(pos,{m.field.length,m.field.width/2,0});
}
inline Data play(const Match&m,Drill d,Option op={},ofstream* log=nullptr){
  auto&p=m.standards;
  bool wing=d.key=="wing",seam=d.key=="seam",feed=d.pass_ms>=0,wall=d.key=="wall" || d.key=="flat";
  Actor passer(p,rating,wing?-3.65:-12.3,wing?6.3:6.1,wing?1.4:0,wing?-90:-52);
  double dir=wing?66:seam?-13:0;
  double pace=(wing?2.3:seam?3.6:2.5)*op.pace;
  Actor r(p,rating,wing?-5.05:seam?-11.85:-13.3,wing?-7.6:seam?1.8:.45,pace,dir);
  Actor k(p,rating,wing?-2.55:-1.35,wing?1.15:0,0,180);
  Actor b(p,rating,wing?-5.55:seam?-10.7:-8.55,wing?-8.9:seam?3.55:wall?-.30:2.5,
          feed?pace*.72:0,feed?dir:180);
  Cover mark(timing(card(rating),p),wing?-1:1,true,run(dir,pace*.72),b.b.position[1]-r.b.position[1]);
  Flight f(m);Throwing motor{p};Handling hands{p};
  int wind=preparation(motor,r);
  if(feed && d.pass_ms<preparation(motor,passer))throw std::logic_error("short pass load");
  Random aim(20000+op.seed),power(30000+op.seed),grip(40000+op.seed);
  bool noisy=op.seed>=0;
  Data z; State ball{};
  enum Stage{Setup,Pass,Held,Shot};Stage stage=feed?Setup:Held;
  int release=feed?-1:wind+d.hold_ms;
  std::deque<std::pair<int,double>> pending;
  double ky=k.b.position[1];Vec origin{};
  Vec from{},to{};
  for(int t=0;t<=3000;++t){
    z.end=t;
    auto throw_at=[&](const Actor&a,Vec aimpoint,int flight){
      auto s=deliver(motor,f,a,aimpoint,flight,noisy?&aim:nullptr,noisy?&power:nullptr);
      if(s)ball=*s;
      else z.result="outside_motor";
      return s.has_value();
    };
    bool done=false;
    if(stage==Setup){
      ball.p=motor.release_arm(passer.b,Style::Over,false).tip;
      if(t==d.pass_ms){
        // Lead only from current ground velocity. Wing height is a called jump
        // window. Actual takeoff error is invisible to the passer.
        Vec target=hand(r,wing);
        if(op.lead)target=add(target,scale(r.b.velocity,d.flight_ms*.001));
        if(wing)target[2]+=.60;
        done=!throw_at(passer,target,d.flight_ms);if(!done)stage=Pass;
      }
    }
    if(stage==Pass){
      z.pass_peak=std::max(z.pass_peak,ball.p[2]);
      auto gap=norm(sub(hand(r,wing),ball.p));
      z.min_error=std::min(z.min_error,gap);
      if(reaches(ball.p,b,false)||reaches(ball.p,k,true)){z.result="pass_cut";done=true;}
      else if(gap<=p["two_window"]){
        bool up=r.b.position[2]>.01;
        double relative=norm(sub(ball.v,r.b.velocity));
        z.grip=hands.probability(relative,hands.capacity(player(r),Hold::Two,true,up));
        if(noisy && grip.random()>z.grip){z.result="drop";done=true;}
        else{
          z.caught=t;z.catch_lift=r.b.position[2];from=ball.p;
          release=t+d.hold_ms+wind;stage=Held;
        }
      }else if(t>d.pass_ms+d.flight_ms+210 || ball.p[2]<.10){z.result="pass_miss";done=true;}
    }
    if(stage==Held){
      auto tip=motor.release_arm(r.b,Style::Over,false).tip;
      auto start=z.caught>=0?z.caught:0;
      if(!feed && t==0)from=add(r.b.position,{.12,.1,1.45});
      double u=std::clamp((t-start)/double(release-start),0.,1.);
      // Visual gathering path in the athlete's frame.
      ball.p=add(scale(add(from,sub(r.b.position,to)),1-u),scale(tip,u));
      if(t==start){to=r.b.position;ball.p=from;}
      if(t==release){
        done=!throw_at(r,{0,d.target_y,d.target_z},d.shot_ms);
        if(!done){
          z.shot=t;stage=Shot;origin=ball.p;z.shot_speed=norm(ball.v);z.shot_height=ball.p[2];
          z.shot_lift=r.b.position[2];z.range=std::hypot(origin[0],origin[1]);
        }
      }
    }
    if(stage==Shot){
      if(reaches(ball.p,b,false)){z.result="blocked";done=true;}
      else if(reaches(ball.p,k,true)){z.result="saved";done=true;}
      else if(ball.p[2]<.10){z.result="floor";done=true;}
      else if(ball.p[0]>=-1.e-10){
        Credit cr{"A","finisher",world(m,origin),z.shot*ms};
        if(cx::goal(m.field,ball.p[1]+m.field.width/2,ball.p[2],m.ball.material.diameter/2)){
          z.points=cr.score(m,t*ms,1,false).state.at("points");z.result="goal";
        }else z.result="wide";
        done=true;
      }
    }
    z.final=ball.p;
    if(log && (t%10==0||done||t==z.shot||t==z.caught||t==d.pass_ms)){
      *log<<d.key<<','<<t<<','<<int(stage);
      for(Vec v:{passer.b.position,r.b.position,b.b.position,k.b.position,ball.p})
        for(double q:v)*log<<','<<q;
      *log<<','<<(done?z.result:"live")<<','<<z.points<<'\n';
    }
    if(done)break;
    if(t%50==0){
      // Keeper sees delayed ball position. Only project a goal-bound shot
      // from observed velocity. Track possession at a smaller lateral scale.
      double y=ball.p[1]*.30;
      if(stage==Shot && ball.v[0]>.01)y=ball.p[1]+ball.v[1]*std::max(0.,(k.b.position[0]-ball.p[0])/ball.v[0]);
      pending.push_back({t+160,std::clamp(y,-2.,2.)});
    }
    while(!pending.empty() && pending.front().first<=t){ky=pending.front().second;pending.pop_front();}
    double err=ky-k.b.position[1];
    double lateral=k.b.velocity[1];
    double want=std::clamp(3.1*(err-.18*lateral),-4.,4.);
    // Brake to rest on the current bearing before changing the sign.
    bool brake=(want*lateral<0 && speed(k.b)>.012) || std::abs(want)<.12;
    k.step({brake?k.b.travel.angle:(want>=0?90*rad:-90*rad),brake?0.:std::abs(want),180*rad,180*rad,Mode::Shuffle});
    z.keeper_drift=std::max(z.keeper_drift,std::abs(k.b.position[0]+(wing?2.55:1.35)));
    if(feed){
      coverage::Sample sample{r.b.position[0],r.b.position[1],r.b.velocity[0],r.b.velocity[1]};
      b.step(mark.step(t,b.b,b.k,&sample).aim);
    }else stride(b,run(180,0),wall && t==525);
    if(feed)stride(passer,run(wing?-90:-52,wing?1.4:0),wing && t==90);
    Aim ar=run(dir,pace);
    if(feed && stage==Held)ar.chest=ar.eyes=std::atan2(d.target_y-r.b.position[1],-r.b.position[0]);
    stride(r,ar,op.jump && t==d.jump_ms+op.timing);
    if(stage==Pass||stage==Shot){
      State next=f.free(ball,.001);
      if(stage==Shot && next.p[0]>=0 && ball.p[0]<0){
        double h=.001*(-ball.p[0])/(next.p[0]-ball.p[0]);
        for(int i=0;i<3;i++){next=f.free(ball,h);h-=next.p[0]/next.v[0];}
      }
      ball=next;
    }
  }
  return z;
}
