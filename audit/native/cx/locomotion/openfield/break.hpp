#pragma once
#include "pass.hpp"
#include <deque>
#include <algorithm>

enum BreakCall { Keep, Cut, Lead, Trail, ReadBreak, ReadPressure };
const string names[]={"keep","cut","lead","trail","read","pressure"};
struct Setup {
  string name;
  double stop_y, cover_y, chase_y;
  bool mark;
};
const Setup sets[]={
  {"draw",-.30,-4.3,4.4,false},
  {"wide",-.30,-7.35,2,true},
  {"split",-3.4,-7.35,2,true}
};
struct Stats {
  string result="live";
  BreakCall selected=Keep;
  int release=-1,catch_ms=-1,end=-1,change=-1;
  double reach=0,depth=0,rel=0,vx=0,flight=0,gain=0,gap=0,catch_gap=-1,lead=0;
  bool operator==(const Stats&)const=default;
};
inline Vec hand(const Actor& a,int runner){
  return add(a.b.position,runner==1?Vec{-.25,.36,1.68}:Vec{.18,-.35,1.68});
}
// Sample bodies and infer the threatened lane from the ball's lateral motion.
// No defensive access to the call, intended target, or future path.
struct Pursuit {
  Timing clock;
  int assigned,seen=-1,track=-1,changed=-1;
  Vec pos{},vel{};
  Aim active;
  struct Pending {int due,id; Aim order;};
  std::deque<Pending> q;
  Pursuit(Timing t,int id,Aim initial):clock(t),assigned(id),active(initial){}
  Aim step(int t,const Actor& self,const Actor* a,int owner,const State& ball){
    if(t%(clock.sense/ms)==0){
      track=owner==0?assigned:owner>0?owner:ball.v[1]<0?1:2;
      seen=t;pos=a[track].b.position;vel=a[track].b.velocity;
    }
    if(t%(clock.cadence/ms)==0){
      auto& b=self.b;
      double delay=.001*(t-seen+clock.reaction/ms)+.09;
      auto offset=sub(add(pos,scale(vel,delay)),add(b.position,scale(b.velocity,delay)));
      // Earliest reachable point under a straight-line sprint estimate.
      double dt=.04;
      for(;dt<1.3;dt+=.02)if(norm(add(offset,scale(vel,dt)))<=self.k.top*dt+.65)break;
      Vec aim=add(offset,scale(vel,dt));
      double dir=std::atan2(aim[1],aim[0]);
      double v=self.k.top;
      if(std::abs(yaw(dir-b.travel.angle))>65*rad)v=1.7;
      q.push_back({t+int(clock.reaction/ms),track,{dir,v,dir,std::atan2(offset[1],offset[0])}});
    }
    while(!q.empty() && t>=q.front().due){
      if(q.front().id!=assigned && changed<0)changed=t;
      active=q.front().order;q.pop_front();
    }
    return active;
  }
};
inline Stats simulate(const Match& m,Setup s,BreakCall call,int seed=-1,ofstream* log=nullptr,
                      int start=400,double offset=0,double wing_depth=3.5,bool adjust=true){
  auto&p=m.standards;
  Throwing motor{p}; Flight f(m); Handling hands{p};
  Random aim(20000+seed),power(30000+seed),grip(40000+seed);
  Actor a[]={{p,rating,0,0,7.7,-8},{p,rating,wing_depth,-8,8.6,0},{p,rating,-3.7,6.5,8.6,0},
             {p,rating,13.8+offset,s.stop_y,3,180},{p,rating,(s.mark?21.8:14.4)+offset,s.cover_y,3, s.mark?180.:130.},
             {p,rating,-2.5,s.chase_y,9,0}};
  auto clock=timing(card(rating),p);
  Pursuit def[]={{clock,0,run(180,3)},{clock,s.mark?1:0,run(s.mark?180:130,3)},{clock,0,run(0,9)}};
  int dest=0;
  BreakCall plan=call;
  int wind=preparation(motor,a[0]),release=start+wind,air=0;
  Stats z; State ball{}; int owner=0;
  Vec extension{},goal{};
  std::deque<std::pair<int,Vec>> cues;
  auto gap=[&](int i){
    double g=100;
    for(int j=3;j<6;j++)g=std::min(g,norm(sub(a[i].b.position,a[j].b.position)));
    return g;
  };
  for(int t=0;t<=4500;t++){
    // Both decision rules take a single sample 200 ms after the break.
    if(t==200 && (call==ReadBreak || call==ReadPressure)){
      double inside=a[0].b.position[1]-a[3].b.position[1];
      double width=std::abs(a[1].b.position[1]-a[4].b.position[1]);
      plan=inside>2.35?Cut:width>2.25?Lead:Trail;
      if(call==ReadPressure){
        // Solve gap = closing speed * time + 0.5 * acceleration * time^2.
        double gap_x=std::max(0.,a[3].b.position[0]-a[0].b.position[0]-.95);
        double closing=a[0].b.velocity[0]-a[3].b.velocity[0];
        double contact=(std::sqrt(closing*closing+8*gap_x)-closing)/4;
        double pursuit=a[5].b.position[1]-a[0].b.position[1];
        double cover_x=a[4].b.position[0]-a[0].b.position[0];
        bool wing_open=cover_x<15 && a[4].b.velocity[1]>1;
        bool trail_open=pursuit<3.4;
        if(inside>1.8 || contact>.89 || (!wing_open && !trail_open))plan=Cut;
        else if(trail_open && (!wing_open || contact<.76))plan=Trail;
        else plan=Lead;
      }
    }
    if(t==start){
      z.selected=plan;
      dest=plan==Lead?1:plan==Trail?2:0;
      air=dest==1?460:425;
    }
    if(owner<0){
      ball=f.free(ball,.001);
      if(adjust){
        // A ready receiver predicts the closest approach over the next 0.55 s
        // from a sampled ball state, own velocity and the known drag model.
        // Filter the command by sensor lag, arm speed and an extension budget.
        if(t%(clock.sense/ms)==0){
          State future=ball;
          auto base=hand(a[dest],dest);
          Vec best{};double distance=1e5;
          for(int i=0;i<=110;++i){
            Vec off=sub(future.p,add(base,scale(a[dest].b.velocity,i*.005)));
            if(norm(off)<distance){best=off;distance=norm(off);}
            future=f.free(future,.005);
          }
          if(distance>.25)best=scale(best,.25/distance);
          cues.emplace_back(t+int(clock.reaction/ms),best);
        }
        if(!cues.empty() && cues.front().first<=t){
          goal=cues.front().second;cues.pop_front();
        }
        Vec delta=sub(goal,extension);
        extension=add(extension,norm(delta)>.0018?scale(delta,.0018/norm(delta)):delta);
        z.reach=norm(extension);
      }
      for(int j=3;j<6;j++){
        Vec delta=sub(ball.p,a[j].b.position);
        if(std::hypot(delta[0],delta[1])<=.68+f.material.diameter/2 &&
           delta[2]<=a[j].b.standing_reach+f.material.diameter/2)z.result="cut_pass";
      }
      if(z.result=="live" && norm(sub(ball.p,add(hand(a[dest],dest),extension)))<=p["two_window"]){
        double v=norm(sub(ball.v,a[dest].b.velocity));
        double prob=hands.probability(v,hands.capacity(player(a[dest]),Hold::Two,true,false));
        if(seed>=0 && grip.random()>prob)z.result="drop";
        else {owner=dest;z.catch_ms=t;z.catch_gap=gap(dest);}
      }
      if(owner<0 && z.result=="live" && (t>release+air+210 || ball.p[2]<f.material.diameter/2))
        z.result="miss";
    }
    if(owner>=0){
      z.gain=a[owner].b.position[0];z.gap=gap(owner);
      if(z.gap<=.95)z.result="reach";
      else if(std::hypot(42-z.gain,a[owner].b.position[1])<=m.rules["zone_radius"])z.result="entry";
      if(owner==0 && dest && t==release && z.result=="live"){
        Vec advance=scale(a[dest].b.velocity,air*.001);
        Vec target=add(hand(a[dest],dest),advance);
        auto launch=deliver(motor,f,a[0],target,air,seed<0?nullptr:&aim,seed<0?nullptr:&power);
        if(!launch)z.result="motor";
        else{
          ball=*launch;owner=-1;z.release=t;z.lead=advance[0];
          z.depth=a[dest].b.position[0]-a[0].b.position[0];
          z.vx=ball.v[0];z.rel=z.vx-a[0].b.velocity[0];z.flight=norm(ball.v);
        }
      }
    }
    if(t==4500 && z.result=="live")z.result="timeout";
    if(log && (t%10==0 || t==z.release || t==z.catch_ms || z.result!="live")){
      *log<<s.name<<','<<names[call]<<','<<t<<','<<owner;
      for(auto& h:a)*log<<','<<h.b.position[0]<<','<<h.b.position[1]<<','<<h.b.travel.angle;
      Vec bp=owner<0?ball.p:owner?add(hand(a[owner],owner),extension):add(a[0].b.position,{.18,-.29,1.32});
      *log<<','<<bp[0]<<','<<bp[1]<<','<<bp[2]<<','<<z.gain<<','<<z.gap<<','<<z.result<<'\n';
    }
    if(z.result!="live"){z.end=t;z.change=def[0].changed;break;}
    Aim orders[3];
    for(int j=0;j<3;j++)orders[j]=def[j].step(t,a[3+j],a,owner,ball);
    Aim path=run(-8,8.6);
    if(plan==Cut && t>=start)path=t<start+650?run(35,7.1):run(0,9.4);
    else if(t>=850)path=run(0,9.4);
    if(dest && t>=start && owner==0)path.chest=path.eyes=(dest==1?-65:106)*rad;
    a[0].step(path);
    for(int j=1;j<3;j++){
      Aim route=run(0,8.6);
      if(owner==j)route=run(j==1?13:-11,9.4);
      else if(owner<=0 && t>=start){
        route.chest=(j==1?52:-50)*rad;
        route.eyes=(j==1?111:-70)*rad;
      }
      a[j].step(route);
    }
    for(int j=0;j<3;j++)a[j+3].step(orders[j]);
  }
  return z;
}
