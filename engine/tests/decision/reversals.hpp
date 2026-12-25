#pragma once
// Scripted offence from defense/drills.hpp. All defender inputs come through Core.
namespace labs6 {
inline void reversals(const Match &source,const League &l,const Path &out) {
  CSV rows(out/"reversals.csv","seed,drill,mirror,rating,peak_overrun_m,break_ms,matched_ms,lag_ms,end_gap_m");
  for(bool curl:{true,false}) for(int sign:{-1,1}) for(int level:{5,7,9})
    for(int rep=0;rep<24;++rep){
      int seed=119000000+10000*curl+1000*(sign>0)+100*level+rep;
      auto m=source;
      m.roster={athlete(m,"A",0,.85),athlete(m,"B",0,level/10.)};
      auto &a=m.roster[0], &d=m.roster[1];
      a.id="A:00"; d.id="B:00";
      m.situation.personnel.clear();
      for(auto &p:m.roster){
        p.body.pose=Pose::Empty;
        m.situation.personnel.push_back({{},p.id,p.team,"field",true,false});
      }
      auto &b=a.body, &z=d.body;
      b.position={20,l.pitch.width/2,0};
      b.velocity={curl?7.6:7.8,0,0};
      z.position=add(b.position,{curl?-.55:3.7,sign*(curl?1.25:-.9),0});
      z.velocity={curl?7.5:0.,0,0};
      z.travel.angle=z.torso.angle=z.gaze.angle=curl?0:sign*std::numbers::pi;
      m.ball.position={l.pitch.length,l.pitch.width,l.flight.material.diameter/2};
      m.ball.holder.clear();
      prism::Core core(m,seed);
      core.ref.state.offence="A";
      core.ref.state.phase=prism::Phase::Live;
      core.ref.state.drive=30*second;
      contact::Player player{d};
      contact::replan(player);
      Motor mark;
      mark.attack=-1;
      mark.action.family=Family::Mark;
      mark.action.partner=mark.attention=a.id;
      mark.command={z.travel.angle,z.travel.angle,z.gaze.angle,Mode::Forward,0};
      Limits kr(a.ratings,l.p), kd(d.ratings,l.p);
      mark.feet.support=sign;
      footwork::Steps steps;
      steps.support=-sign;
      int change=-1,answer=-1;
      double receiver_peak=-1e6,defender_peak=-1e6;
      for(int t=0;t<(curl?2440:2630);++t){
        core.step(m);
        for(auto &[id,mind]:core.minds)
          for(auto &frame:mind.frames)frame.ball.reset();
        if(t*ms>=l.c.clocks(d.ratings).reaction)
          mark.track(core.view(m,d),l,t*ms);
        footwork::Aim aim{};
        if(curl){
          double x=b.position[0]-20;
          if(x<4.85 && std::abs(b.travel.angle)<1e-9){
            auto dt=steps.style.quick+(steps.style.long_step-steps.style.quick)*norm(b.velocity)/kr.top;
            aim=footwork::run(0,footwork::approach(7.6,1.55,5-x,norm(b.velocity),kr.brake,dt));
          } else {
            aim=footwork::run(-sign*158,std::abs(b.travel.angle)<125*footwork::rad?1.65:9.7);
            aim.eyes=-sign*176*footwork::rad;
          }
        } else aim=t<310?footwork::run(0,7.8):t<1250?footwork::run(sign*42,8.7):footwork::run(-sign*22,9.6);
        cx::move(b,kr,steps.command(b,kr,aim));
        player.d.spent=0;
        mark.stride(player,t*ms,l,kd,mark.command);
        z=player.a.body;
        int axis=curl?0:1;
        int dir=curl?1:sign;
        receiver_peak=std::max(receiver_peak,b.position[axis]*dir);
        defender_peak=std::max(defender_peak,z.position[axis]*dir);
        if((curl||t>=1250)&&change<0 && b.velocity[axis]*dir<0) change=t+1;
        if(change>=0 && answer<0 && z.velocity[axis]*dir<0) answer=t+1;
      }
      rows.row(seed,curl?"comeback":"two-bend",sign,level/10.,
               std::max(0.,defender_peak-receiver_peak),change,answer,
               answer<0?-1:answer-change,distance(b.position,z.position));
    }
}
}
