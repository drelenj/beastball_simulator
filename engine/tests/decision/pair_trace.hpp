// Observer only. Nothing here is fed to an athlete or a motor.
namespace labs6 {
struct PairTrace {
  static constexpr auto columns =
      "seed,rung,n,w,dx,dy,y2,end,ms,gain_m,forward_mps,back,out,"
      "contact_ms,first0_ms,first1_ms,commit0_ms,commit1_ms,leader,together,"
      "credit0,credit1,passed0_ms,second_after_miss,shared_hold,"
      "collision,collision_episodes,blocking,near_ms,separation_m,angle_deg,"
      "offset0_m,offset1_m,escape,first_gap,second_gap,min_separation_m,"
      "first_hold_ms,both_hands,spare_arm,reach_gap_m,hand_gap_m,front_m";
  Tick commit[2]{-1,-1}, touch[2]{-1,-1}, passed{-1}, near_at{}, held{-1};
  bool shared{}, back{}, bump{}, block{}, two{};
  int bumps{};
  double nearest[2]{1e6,1e6}, separation{}, angle{}, offset[2]{}, min_sep{1e6};
  double extension{1e6}, hand_gap{1e6}, front{-1e6};
  bool opposite{};
  static double stamp(Tick t) { return t<0 ? -1. : double(t)/ms; }

  void inspect_arm(const contact::Player &a,const contact::Player &b,
                   const contact::Hold &h) {
    // Best observed clearance over the entire one-arm interval, including
    // the reach envelope from the unused shoulder to a legal body capsule.
    auto &parts=a.a.body.parts;
    auto &arm=parts[size_t(h.first_left?Part::RArm:Part::LArm)];
    auto &palm=parts[size_t(h.first_left?Part::RHand:Part::LHand)];
    double span=norm(sub(arm.from,arm.to))+norm(sub(palm.from,palm.to));
    auto toward=horizontal(sub(b.a.body.position,a.a.body.position));
    front=std::max(front,dot(toward,direction(a.a.body.torso.angle,0)));
    for(auto &c:a.rig) if(c.left()!=h.first_left && (c.hand() || c.site==contact::Site::Arm)){
      auto root=c;
      if(!c.hand()) root.b=root.a;
      for(auto &d:b.rig) if(!d.high() && d.site!=contact::Site::Ball) {
        double gap=std::sqrt(contact::closest(root,d).squared)-d.radius-palm.radius;
        if(c.hand()){
          hand_gap=std::min(hand_gap,gap);
          // Remove the lateral offset in the tackler's torso frame.
          auto face=direction(a.a.body.torso.angle,0);
          auto flat=[&](contact::Capsule q){
            for(Vec *x:{&q.a,&q.b}) *x={dot(*x,face),0,(*x)[2]};
            return q;
          };
          opposite|=std::sqrt(contact::closest(flat(root),flat(d)).squared)
                 <=d.radius+palm.radius;
        }else extension=std::min(extension,gap-span);
      }
    }
  }
  const char *constraint() const {
    if (held<0) return "none";
    if (two) return "both";
    if (front<0) return "turned";
    if (extension>0) return "reach";
    return opposite ? "side" : "late";
  }
  void end_grip(CSV &log,int seed,Tick until) {
    if (held<0) return;
    log.row(seed,held/ms,(until-held)/ms,constraint(),
            extension<1e6?extension:0,hand_gap<1e6?hand_gap:0,
            front>-1e6?front:0);
    *this={};
  }
  void observe(contact::Arena &a, const std::vector<contact::PairImpulse> &hits, Tick t) {
    const bool pair=a.players.size()==3;
    auto &c=a.players[0].a.body;
    auto &d=a.players[1].a.body;
    auto r=horizontal(sub(d.position,c.position));
    auto gap=norm(r);
    back|=c.velocity[0]<0;
    bool impact=false;
    for(auto &q:hits) if(q.i && q.j && q.impact.impulse>0) impact=true;
    bumps+=impact && !bump;
    bump=impact;
    for(auto &p:a.contacts) if(p.first==0 || p.second==0) {
      auto i=p.first+p.second-1;
      if(touch[i]<0) touch[i]=t;
    }
    auto &h=a.pair(1,0).hold;
    if(h.active) {
      if(held<0) held=t;
      two|=h.two;
      if(!h.two && !pair) inspect_arm(a.players[1],a.players[0],h);
    }
    if(r[0]<0 && passed<0 && !h.active) passed=t;
    if(pair) {
      auto &e=a.players[2].a.body;
      auto s=horizontal(sub(e.position,c.position));
      nearest[1]=std::min(nearest[1],norm(s));
      shared|=h.active && a.pair(2,0).hold.active;
      block|=a.pair(1,2).block.engaged || a.pair(2,1).block.engaged;
      min_sep=std::min(min_sep,norm(sub(r,s)));
      if(gap<nearest[0]) {
        near_at=t;
        offset[0]=r[1];offset[1]=s[1];
        angle=std::acos(std::clamp(dot(axis(r),axis(s)),-1.,1.))*180/std::numbers::pi;
        separation=norm(sub(r,s));
      }
    }
    nearest[0]=std::min(nearest[0],gap);
  }
  void write(CSV &csv,const Drill &q,int seed,const Id &outcome,Tick t,
             const contact::Arena &a, double start) {
    bool credit[2]{};
    for(auto &e:a.events) if(e.name=="tackle" && e.time==t)
      for(auto &id:e.credit) for(size_t j=1;j<a.players.size();++j)
        if(id==a.players[j].a.id) credit[j-1]=true;
    Tick contact=touch[0]<0 ? touch[1] : touch[1]<0 ? touch[0] : std::min(touch[0],touch[1]);
    auto leader=commit[0]==commit[1]?(commit[0]<0?"none":"tie"):
        commit[1]<0 || (commit[0]>=0 && commit[0]<commit[1])?"D1":"D2";
    double gain=a.players[0].a.body.position[0]-start;
    auto arm=constraint();
    csv.row(seed,q.rung,q.defence,q.weight,q.dx,q.dy,q.second_y,outcome,t/ms,
            gain,gain/((t+ms)/double(second)),back,outcome=="boundary",stamp(contact),
            stamp(touch[0]),stamp(touch[1]),stamp(commit[0]),stamp(commit[1]),leader,
            commit[0]>=0 && commit[1]>=0 && std::abs(commit[1]-commit[0])<=500*ms,
            credit[0],credit[1],stamp(passed),credit[1] && !credit[0] && passed>=0 && passed<touch[1],
            shared && outcome=="tackle",bumps>0,bumps,block,stamp(near_at),separation,angle,
            offset[0],offset[1],offset[0]*offset[1]<0?"between":offset[0]>0?"-y":"+y",
            nearest[0],nearest[1],min_sep,stamp(held),two,arm,extension,hand_gap,front);
  }
};
}
