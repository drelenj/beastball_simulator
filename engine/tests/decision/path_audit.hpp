#pragma once
// Release-state counterfactuals. Lives in the lab only. Never writes to a view.
namespace labs6 {
struct PathAudit {
  struct Window {
    double spare=-1e6, at{}, speed{};
    Vec point{},floor{};
    int leg{};
  };
  Window actual, clean, alternative;
  Option issued;
  double speed{},trunk{},turn{-1},ground{},release{},slowest{},tx{},ty{};
  Vec nominal{}, initial{}, error{};
  int alt_arc{};
  static Window path(const League &l, const Athlete &a, State launch, bool bounce,
                     bool coarse=false){
    Limits k(a.ratings,l.p);
    auto &b=a.body;
    Racer r{b.position,b.velocity,k.top,k.drive,k.brake,k.side,0};
    Window best;
    auto sample=[&](State q,double t,int leg){
      auto &p=q.p;
      if (p[0]<0 || p[0]>l.pitch.length || p[1]<0 || p[1]>l.pitch.width ||
          p[2]>b.standing_reach+k.leap+l.c.two_window || t<=best.spare) return;
      // Earliest body workspace using the same run/lunge/jump/dive
      // envelope as the receiver. Search to one motor tick.
      double lo=0, hi=t-best.spare;
      hi=std::min(hi,l.c.drive_s);
      auto feasible=[&](double dt){return reach_plan(a,l,k,r,p,dt,false).margin>=0;};
      if(!feasible(hi))return;
      if(feasible(0))hi=0;
      while(hi-lo>l.law.dt){
        auto mid=(lo+hi)/2;
        if(feasible(mid))hi=mid;else lo=mid;
      }
      if(t-hi>best.spare){
        best.spare=t-hi;
        best.at=t; best.point=p; best.leg=leg;
      }
    };
    best.speed=norm(launch.v);
    double elapsed=0;
    for(int leg=0;leg<=int(bounce);++leg){
      auto floor=l.table.ground(launch);
      if(!leg)best.floor=floor.before.p;
      double step=coarse?.05:.005;
      for(double dt=0;dt<floor.time;dt+=step)
        sample(l.table.advance(launch,dt),elapsed+dt,leg);
      if(floor.time>l.law.dt)
        sample(l.table.advance(launch,floor.time-l.law.dt),elapsed+floor.time-l.law.dt,leg);
      launch=floor.after;
      elapsed+=floor.time;
    }
    return best;
  }
  void start(const League &l, Athlete thrower, const Athlete &receiver,
             const Option &o, State ball,Vec predicted,Tick time) {
    issued=o;
    release=double(time)/ms;
    auto &b=receiver.body;
    initial=b.position;
    nominal=predicted;
    speed=slowest=norm(horizontal(b.velocity));
    trunk=b.torso.angle;
    thrower.body.pose=Pose::Loaded;
    // Windup::finish has already delivered this ball. A pin applied after
    // the loaded boundary did not prevent that release. Reconstruct it on
    // this observer copy with the same free arm as the motor.
    (o.request.left ? thrower.body.left_pinned : thrower.body.right_pinned) = false;
    Throwing motor{l.p};
    auto intended=motor.launch(thrower,o.request).ball();
    intended.p=ball.p;
    bool bounce=o.arc==Arc::Bounce;
    actual=path(l,receiver,ball,bounce);
    clean=path(l,receiver,intended,bounce);
    error=sub(l.table.advance(ball,o.flight).p,l.table.advance(intended,o.flight).p);
    alternative=clean; alt_arc=int(o.arc);
    if(!std::getenv("CX_COUNTERFACTUAL")) return;
    // Fixed release instant, same arm, technique and plant. Vary effort,
    // elevation and bearing. A sampled upper performer, not a global optimum.
    Request winner=o.request;
    for(double lead:{0.,o.flight,2*o.flight}){
      auto q=o.request;
      q.azimuth=bearing(sub(add(b.position,scale(b.velocity,lead)),ball.p));
      q.spin_rate=0;
      for(int pitch=-10;pitch<=75;pitch+=5) for(int i=1;i<=10;i++){
        q.speed=motor.cap(thrower,q.style)*i/10;
        q.elevation=pitch*std::numbers::pi/180;
        auto launch=motor.launch(thrower,q).ball();
        launch.p=ball.p;
        auto trial=path(l,receiver,launch,true,true);
        if(trial.spare>alternative.spare){
          alternative=trial;winner=q;
          alt_arc=trial.leg?2:(pitch>45?1:0);
        }
      }
    }
    auto launch=motor.launch(thrower,winner).ball();
    launch.p=ball.p;
    alternative=path(l,receiver,launch,alt_arc==2);
  }
  void observe(const Body &b,Tick now){
    auto delta=horizontal(sub(actual.point,b.position));
    auto u=horizontal(b.velocity);
    slowest=std::min(slowest,norm(u));
    if(turn<0 && dot(delta,u)>0 && norm(u)>0 &&
       (speed==0 || std::abs(b.travel.angle)>0))turn=double(now)/ms-release;
  }
  void write(Path folder,int seed,int gap,int route,const Replay &r,Tick end){
    static CSV file(folder/"path.csv","seed,gap,route,arc,release_ms,launch_mps,flight_ms,rx,ry,speed,trunk_rad,turn_ms,min_speed,fx,fy,aim_x,aim_y,aim_z,aim_ms,ball_x,ball_y,ball_z,man_x,man_y,floor_x,floor_y,first,clean_ms,actual_ms,meet_ms,mx,my,mz,off_aim_m,err_x,err_y,err_z,alt_arc,alt_speed,alt_x,alt_y,alt_z,alt_ms,alt_spare_ms");
    file.row(seed,gap,route,int(issued.arc),release,actual.speed,double(end)/ms-release,
      initial[0],initial[1],speed,trunk,turn,slowest,nominal[0],nominal[1],
      issued.target[0],issued.target[1],issued.target[2],issued.flight*1000,
      r.point[0],r.point[1],r.point[2],r.meet.position[0],r.meet.position[1],
      actual.floor[0],actual.floor[1],r.first,1000*clean.spare,1000*actual.spare,1000*actual.at,
      actual.point[0],actual.point[1],actual.point[2],norm(sub(actual.point,issued.target)),
      error[0],error[1],error[2],alt_arc,alternative.speed,alternative.point[0],
      alternative.point[1],alternative.point[2],1000*alternative.at,1000*alternative.spare);
  }
};
}
