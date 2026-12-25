#include "../../src/menu.hpp"
#include "fixture.hpp"
#include <set>
namespace labs6 {
using contact::Move;
struct Scene {
  const League &l;
  const Match &base;
  Athlete a;
  Facts f;
  prism::Tracks mem;
  prism::Profiles profile;
  prism::Playbook book;
  prism::MessageBoard board;
  PublicState pub;
  prism::Officials ref;
  Random r{621};
  explicit Scene(Match &m, const League &l)
      : l(l), base(m), a(athlete(m, "A", m.standards["mass50"], 1)), f{a.id, "field", 1, true} {
    a.body.position = {40, m.field.width/2, 0};
    a.body.pose = Pose::Loaded;
    ref.offence = pub.possession = "A";
    ref.drive = 30 * second;
    ref.now = second;
    ref.phase = prism::Phase::Live;
    mem.ball = prism::Motion{{40,m.field.width/2,a.body.com_height}};
  }
  void track(Id id, Vec pos, Vec velocity = {}, double sd = .1) {
    auto team = id.substr(0, 1);
    auto b = a;
    b.team = team;
    b.id = id;
    profile.start(a, b, l.p, r);
    auto &t = mem.tracks[id];
    t.team = team;
    t.position = pos;
    t.velocity = velocity;
    t.variance = {sd * sd, sd * sd, sd * sd};
    t.captured = t.updated = ref.now;
    pub.personnel.push_back({{}, id, team, "field", true, false});
  }
  prism::AthleteView read() const {
    return {a.team, {a.body, a.ratings}, mem, profile.known, book, board, pub,
            ref};
  }
  Menu pick(int seed = 42) {
    Agent brain(l, f, seed, a.ratings), twin(l, f, seed, a.ratings);
    auto result = brain.decide(read(), f);
    // Rebuild the view from the delivered evidence in a world with
    // different hidden skills, positions and routes. Do not sense again.
    Match world = base;
    world.roster = {a};
    world.ball.position = {2, 2, 2};
    for (auto &[id, k] : profile.known) {
      auto unseen = a;
      unseen.id = id;
      unseen.team = k.team;
      unseen.body.position = {90, world.field.width-5, 0};
      unseen.body.velocity = {-9, 1, 0};
      for (auto &r : unseen.ratings.value)
        r = .01;
      world.roster.push_back(unseen);
    }
    world.situation = pub;
    prism::Core shadow(world, seed);
    auto &mind = shadow.minds.at(f.id);
    static_cast<prism::Tracks &>(mind.memory) = mem;
    mind.profiles = profile;
    mind.board = board;
    mind.own = book;
    shadow.ref.state = ref;
    auto other = shadow.view(world, a);
    check(other.memory == mem && other.others == profile.known &&
              other.own == book,
          "D2 evidence");
    boundary(result, twin.decide(other, f));
    if (oracle) {
      Agent reference(*oracle, f, seed, a.ratings);
      paired(result, reference.decide(read(), f), seed, ref.now, f.id);
    }
    return result;
  }
};
void human_menus(Match &m,const League &l){
  // A private job changes the choice, not the other team's evidence.
  for (int sign : {-1, 1}) {
    Scene s(m, l);
    s.ref.snapped = 0;
    s.ref.offence = s.pub.possession = "B";
    s.ref.receiver = "B:q";
    s.a.body.pose = Pose::Empty;
    s.f.control = false;
    s.f.attack = sign;
    s.a.body.torso.angle = sign > 0 ? 0 : std::numbers::pi;
    s.track("B:q", {40 + 18. * sign, 35, 0});
    s.mem.ball->position = {40 + 18. * sign, 35, 1};
    s.track("B:x", {40 + 6. * sign, 32, 0}, {-6. * sign, 0, 0});
    s.track("A:other", {40 + 4. * sign, 36, 0});
    auto &job = s.book.play.jobs[s.f.id].responsibility;
    job = "B:x";
    auto mark = s.pick().choice;
    check(mark.family == Family::Mark && mark.partner == "B:x" &&
              (mark.target[0] - (40 + 6. * sign)) * sign < 0,
          "mark protects depth");
    job = "rush";
    auto rush = s.pick().choice;
    check((rush.family == Family::Chase || rush.family == Family::Commit ||
           rush.family == Family::Finish) &&
              rush.partner == "B:q",
          "rush the believed carrier");
    job = "deep";
    check(s.pick().choice.play == "deep", "stay over the top");
    s.mem.tracks["B:x"].position[0] = 40 + 2. * sign;
    auto help = s.pick().choice;
    check(help.family == Family::Mark && help.partner == "B:x",
          "cover a runner who cleared his man");
    s.mem.tracks["B:x"].position[0] = 40 + 6. * sign;
    s.mem.ball = prism::Motion{{40., 34., 4.}};
    s.mem.ball->velocity = {0, 0, -2};
    s.mem.cues["B:q"] = prism::Cue::ThrowRelease;
    auto air = s.pick().choice;
    check(air.play != "deep", "release for a playable flight");
  }
  // The route is common knowledge. The sensor and learning layers must
  // never receive a synthetic observation, even for an unseen second read.
  for (double mirror : {-1., 1.}) {
    Scene s(m, l);
    s.ref.snapped = 0;
    auto &p = s.book.play;
    p.receiver = s.f.id;
    for (Id name : {"A:p", "A:q", "B:x"}) {
      s.track(name, {51, 35, 0});
      auto &j = p.jobs[name];
      j.route[0] = {40, 35 + 10 * mirror, 0};
      j.route[2 * second] = {48, 35 + 10 * mirror, 0};
      j.route[4 * second] = {48, 35 + 4 * mirror, 0};
      j.windows = {{j.route.rbegin()->second, 4 * second, 5 * second}};
      if (name[0] == 'A')
        p.reads.push_back({name, 0, j.windows.front().place, 2});
    }
    s.mem.tracks.clear();
    prism::Tracks scratch;
    check(expected_people(s.read(), s.f, l, scratch) &&
              !scratch.tracks.contains("B:x") &&
              scratch.tracks.at("A:q").captured < 0,
          "private route without sighting");
    auto first = scratch.tracks.at("A:q").variance[0];
    auto menu = s.pick();
    check(s.mem.tracks.empty() &&
              std::any_of(menu.actions.begin(), menu.actions.end(),
                          [](auto &o) {
                            return o.family == Family::Pass &&
                                   o.partner == "A:q";
                          }),
          "unseen outlet available without sensor write");
    s.ref.now = 2 * second + ms;
    expected_people(s.read(), s.f, l, scratch);
    check(scratch.tracks.at("A:q").variance[0] > first,
          "age and change of direction");
    auto after = scratch.tracks.at("A:q").variance[0];
    p.jobs.at("A:q").route[4 * second] = {56, 35 + 10 * mirror, 0};
    expected_people(s.read(), s.f, l, scratch);
    check(scratch.tracks.at("A:q").variance[0] < after,
          "additional uncertainty at cut");
    auto &seen = s.mem.tracks["A:q"];
    seen.position = {44, 27, 0};
    seen.captured = seen.updated = s.ref.now;
    seen.team = "A";
    expected_people(s.read(), s.f, l, scratch);
    check(scratch.tracks.at("A:q") == seen,
          "fresh evidence overrides timetable");
    s.ref.offence = "B";
    check(!expected_people(s.read(), s.f, l, scratch),
          "defender cannot infer an offensive job");
  }
  for (double sign : {-1., 1.}) {
    Scene s(m, l);
    s.ref.snapped = 0;
    s.a.body.velocity = {sign * 5, 0, 0};
    s.track("B:front", {40 + sign * 5, 35, 0});
    auto &job = s.book.play.jobs[s.f.id];
    job.route[0] = {40 - sign * 5, 35, 0};
    job.route[second + ms] = {40 - sign * .1, 35, 0};
    job.route[3 * second] = {40 + sign * 10, 35, 0};
    job.windows = {{job.route.rbegin()->second, 3 * second, 4 * second}};
    Motor motor;
    Limits k(s.a.ratings, l.p);
    motor.run_route(s.read(), l, k, s.f.id);
    check(!motor.route_gaze, "past a waypoint but still covered");
    s.mem.tracks["B:front"].position = s.a.body.position;
    motor.run_route(s.read(), l, k, s.f.id);
    check(motor.route_gaze, "level with the mark");
  }
  // A long support run and an uncommitted defender dropping away from
  // the ball must be able to open the hips and keep looking back.
  for (auto job : {Family::Run, Family::Mark})
    for (double heading : {0., std::numbers::pi}) {
      Scene s(m,l);
      contact::Player player{s.a};
      auto &body=player.a.body;
      body.pose=Pose::Empty;
      body.torso.angle=body.gaze.angle=heading+std::numbers::pi;
      Motor motor;
      motor.action.family=job;
      motor.action.target=add(body.position,scale(direction(heading,0),20));
      Limits k(player.a.ratings,l.p);
      motor.stride(player,0,l,k,{heading,body.torso.angle,body.gaze.angle});
      check(Id(motor.movement_mode)=="open","long run locked into reverse");
      check(std::abs(std::remainder(body.gaze.angle-body.torso.angle,
                                   2*std::numbers::pi))<=k.gaze_range+1e-10,
            "gaze beyond hips");
    }
  {
    Scene s(m,l);
    contact::Player player{s.a};
    Motor motor;
    motor.action.family=Family::Meet;
    motor.action.contest=Action::Catch;
    motor.sighted=true;
    motor.palm_normal={1,0,0};
    motor.meeting=s.ref.now+Tick(l.p["early_s"]*second);
    Menu revised;
    revised.choice=motor.action;
    revised.choice.target={42,m.field.width/2,1};
    revised.actions={revised.choice};
    Cycle stream(7);
    motor.accept(revised,player,s.ref.now,l,stream);
    check(motor.action.target!=revised.choice.target,"lost in-hand contact");
    motor.palm_normal={};
    motor.accept(revised,player,s.ref.now,l,stream);
    check(motor.action.target==revised.choice.target,"stale in-hand lock");
  }
  for (double side : {1.,-1.}) {
    Scene scene(m,l);
    auto &raw=*scene.mem.ball;
    raw.position={40,35,2};
    raw.velocity={side*10,0,2};
    raw.captured=raw.updated=scene.ref.now;
    raw.variance={.01,.01,.01};
    raw.velocity_variance={1,1,1};
    prism::Word w{};
    w.team="A"; w.subject=scene.f.id; w.sender="A:07";
    w.arrival=scene.ref.now-ms;
    w.meet=scene.ref.now+200*ms;
    w.probability[size_t(prism::Meaning::Pass)]=1;
    w.point=l.table.advance({raw.position,raw.velocity,{}},.2).p;
    w.point[1]+=.1;
    scene.board.heard.push_back(w);
    FlightRead f;
    f.observe(scene.read(),l,scene.f.id);
    check(f.latest->velocity[1]>0,"consistent call unused");
    auto once=*f.latest;
    f.observe(scene.read(),l,scene.f.id);
    check(*f.latest==once,"call duplicated in same frame");
    f.discontinuity=++raw.captured;
    raw.updated=++scene.ref.now;
    f.observe(scene.read(),l,scene.f.id);
    check(*f.latest==raw,"old call reapplied after discontinuity");
    scene.board.heard.back().point[2]+=8;
    FlightRead bad;
    bad.observe(scene.read(),l,scene.f.id);
    check(*bad.latest==raw,"impossible airborne call fused as rebound");
  }
  // Same appointment and same ball, with or without a defender
  // between the passer and the receiver. Test both directions.
  for (double side : {-1.,1.}) for (bool covered : {false,true}) {
    Scene s(m,l);
    s.f.control=false;
    s.a.body.pose=Pose::Empty;
    auto &ball=*s.mem.ball;
    Vec centre=s.a.body.position;
    centre[2]=s.a.body.height*l.c.shoulder;
    ball.position=add(centre,Vec{-4*side,0,0});
    ball.velocity={10*side,0,2};
    ball.captured=ball.updated=s.ref.now;
    if (covered) s.track("B:05",add(s.a.body.position,Vec{-3*side,0,0}));
    Option old{};
    old.family=Family::Meet;
    old.reception=true;
    old.contest=Action::Catch;
    old.rendezvous=s.ref.now+400*ms;
    old.target=l.table.advance({ball.position,ball.velocity,{}},.4).p;
    Agent policy(l,s.f,123,s.a.ratings);
    policy.adopt(old);
    auto menu=policy.decide(s.read(),s.f);
    check(menu.contested_booking==covered,"booking threat");
    check(std::any_of(menu.actions.begin(),menu.actions.end(),
                      [](auto &o){return o.retained;})!=covered,
          "defended meeting overrode the scored contest");
  }
  // Replay the same evidence against an unrelated hidden roster. Only
  // a current word plus a reachable, tracked receiver warrants yielding.
  for (double sign : {-1.,1.}) {
    Scene s(m,l);
    s.f.control=false;
    s.f.attack=int(sign);
    s.a.body.pose=Pose::Empty;
    const auto y=m.field.width/2;
    auto &ball=*s.mem.ball;
    ball.position={40-4*sign,y,1.6};
    ball.velocity={12*sign,0,1};
    ball.updated=ball.captured=s.ref.now;
    prism::Word w{};
    w.team="A"; w.subject="A:04"; w.sender="A:07";
    w.arrival=s.ref.now-ms;
    w.meet=s.ref.now+400*ms;
    w.probability[size_t(prism::Meaning::Pass)]=1;
    w.point=l.table.advance({ball.position,ball.velocity,{}},.4).p;
    auto offers=[](const auto &m) {
      return std::any_of(m.actions.begin(),m.actions.end(),[](const auto &o) {
        return o.family==Family::Meet && o.contest==Action::Catch;
      });
    };
    s.board.heard.push_back(w);
    check(offers(s.pick()),"untracked name suppressed catch");
    s.track(w.subject,{40+sign,y,0});
    auto yield=s.pick();
    check(!offers(yield),"did not leave called catch");
    check(std::any_of(yield.actions.begin(),yield.actions.end(),[](auto &o){
      return o.family==Family::Run && o.effort>0;
    }),"no outlet run after yielding");
    s.mem.tracks[w.subject].position[1]+=m.field.width/4;
    auto rescue=s.pick();
    check(offers(rescue) && rescue.choice.contest==Action::Catch,
          "continued to leave a ball after receiver beaten");
    s.mem.tracks[w.subject].position[1]=y;
    w.subject=s.a.id;
    w.arrival=s.ref.now;
    s.board.heard.push_back(w);
    check(offers(s.pick()),"old addressee retained after new call");
    s.board.heard.clear();
    check(offers(s.pick()),"inferred teammate removed catch");
  }
  // A near miss is not a trap if the ball is already leaving the chest.
  {
    Scene s(m,l);
    auto &b=s.a.body;
    b.position={};
    b.torso.angle=0;
    auto &chest=b.parts[size_t(Part::Torso)];
    double z=(chest.from[2]+chest.to[2])/2;
    double x=chest.radius+l.flight.material.diameter/2+.005;
    std::array<Arm,2> arms{};
    for(int i=0;i<2;++i)
      arms[i].wrist=arms[i].tip={x,i?.25:-.25,z};
    Handling h{l.p};
    auto trap=[&](Vec v){
      return h.cradled(b,arms,State{{x,0,z},v},l.flight.material);
    };
    check(trap({-10,0,0}),"incoming chest trap");
    check(!trap({10,0,0}),"receding ball trapped across air");
    check(!trap({0,10,0}),"tangential ball trapped across air");
  }
  // Losing his footing ends a hurdle that has not left the ground.
  {
    Scene s(m,l);
    contact::Player player{s.a};
    Limits k(s.a.ratings,l.p);
    check(contact::begin_move(l.law,player,contact::Move::Hurdle,1),"hurdle fixture");
    player.d.falling=player.a.body.diving=true;
    for(int i=0;i<1000;++i){
      contact::advance_move(l.law,player,k);
      contact::advance_balance(l.law,player,(i+1)*ms);
    }
    check(player.a.body.jump==Jump::Grounded,"hurdle taken while falling");
    check(player.a.body.dive_tilt==1,"fall never finished");
  }
  // In a horizontal dive the chest faces down, not along the spine.
  {
    Scene s(m,l);
    auto &b=s.a.body;
    auto &chest=b.parts[size_t(Part::Torso)];
    b.position={0,0,1};
    b.diving=true;
    b.dive_axis={1,0,0};
    b.dive_tilt=1;
    double x=(chest.from[2]+chest.to[2])/2-b.com_height;
    auto trap=[&](int side) {
      double z=1+chest.radius+side*(chest.radius+l.flight.material.diameter/2-.001);
      std::array<Arm,2> arms{};
      for(int i=0;i<2;++i)
        arms[i].wrist=arms[i].tip={x,i?.25:-.25,z};
      return Handling{l.p}.cradled(b,arms,State{{x,0,z},{0,0,-1.*side}},
                                   l.flight.material);
    };
    check(trap(-1),"diving chest");
    check(!trap(1),"dorsal trap during dive");
  }
  // A coverage detour breaks the cut history, even on returning to
  // the same opponent. A block's placement error belongs to that block.
  {
    Scene s(m,l);
    s.track("B:01",{41,m.field.width/2,0},{-4,0,0});
    contact::Player player{s.a};
    Cycle rng(2);
    Motor motor;
    Menu plan;
    auto choose=[&](Family family, Id id) {
      plan.choice.family=family;
      plan.choice.partner=id;
      plan.actions={plan.choice};
      motor.accept(plan,player,s.ref.now,l,rng);
      motor.track(s.read(),l,s.ref.now);
    };
    choose(Family::Chase,"B:01");
    auto &track=s.mem.tracks["B:01"];
    s.ref.now+=100*ms;
    track.captured=track.updated=s.ref.now;
    track.velocity[1]=2;
    motor.track(s.read(),l,s.ref.now);
    check(motor.turn[1]>0,"no cut measured");
    choose(Family::Block,"B:02");
    const auto blocking=motor.strike;
    choose(Family::Chase,"B:01");
    check(motor.turn==Vec{},"cut survived coverage detour");
    // Pursuit draws its own Tackling error, never the block's.
    check(motor.strike!=blocking && motor.strike!=Vec{},
          "block placement leaked into pursuit");
  }
  // Rotate the entire encounter. The very same local strike error must
  // rotate with the tackler, including the chest step, on either flank.
  for (int flank : {-1, 1}) {
    auto step=[&](int sign) {
      Scene s(m,l);
      s.a.body.torso.angle = sign>0 ? 0 : std::acos(-1.);
      s.track("B:01",{40+.6*sign,m.field.width/2+.45*flank*sign,0},
              {-5.*sign,0,0});
      Motor motor;
      motor.action.partner="B:01";
      motor.action.family=Family::Finish;
      motor.attack=sign;
      motor.strike={0,.01,0};
      motor.track(s.read(),l,s.ref.now);
      check(motor.tackle_step.has_value(),"step fixture missed");
      return (*motor.tackle_step)[1];
    };
    check(std::abs(step(1)+step(-1))<1e-9,"chest error locked to field axes");
  }
  // No pass call. Scene::pick rebuilds the view with the hidden ball,
  // roster positions and ratings replaced and compares the entire menu.
  for (int sign : {-1,1}) {
    Scene s(m,l);
    s.f.control=false;
    s.f.attack=sign;
    s.a.body.pose=Pose::Empty;
    auto y=m.field.width/2;
    s.track("A:other",{40,y+6,0});
    s.track("B:other",{40,y-6,0});
    auto &ball=*s.mem.ball;
    ball.position={40-4.*sign,y,1.5};
    ball.velocity={12.*sign,0,1};
    ball.captured=ball.updated=s.ref.now;
    auto menu=s.pick();
    check(std::any_of(menu.actions.begin(),menu.actions.end(),[](auto &o){
      return o.family==Family::Meet;
    }),"uncalled pass twin did not exercise Meet");
  }
  // Last defender at the halfway line, last defender near goal, then cover.
  if(auto dest=std::getenv("CX_FINISH_VALUES")) {
    CSV values(dest,"scene,act,variant,delay,EP,break,tackle,strip");
    for(int i=0;i<3;i++){
      Scene s(m,l);
      double x=i?10:50,y=m.field.width/2;
      s.ref.offence=s.pub.possession="B"; s.f.control=false;
      s.a.body.pose=Pose::Empty; s.a.body.position={x,y,0};
      s.track("B:01",{x+1,y,0},{-6,0,0});
      if(i==2)s.track("A:02",{x-2,y+1,0});
      auto &ball=*s.mem.ball;
      ball.position={x+1,y,s.a.body.com_height}; ball.velocity={-6,0,0};
      ball.captured=ball.updated=s.ref.now;
      auto result=s.pick();
      std::map<int,Option> best;
      for(auto &o:result.actions) if(o.family==Family::Finish) {
        int act=int(o.hand);
        if(!best.contains(act)||o.score.value>best[act].score.value)best[act]=o;
      }
      check(best.size()==6,"finish menu incomplete");
      for(auto &[act,o]:best)
        values.row(i,act,o.variant,o.delay,o.score.value,o.score.mass[size_t(Result::Break)],
                   o.score.mass[size_t(Result::Tackle)],o.score.mass[size_t(Result::Strip)]);
    }
  }
  {
    Scene scene(m,l);
    contact::Player player{scene.a};
    Motor motor;
    Cycle rng(1);
    Menu menu;
    auto &o=menu.choice;
    o.family=Family::Finish; o.hand=contact::Act::Wrap;
    o.partner="B:01"; o.delay=.3;
    menu.actions.push_back(o);
    motor.accept(menu,player,0,l,rng);
    motor.accept(menu,player,100*ms,l,rng);
    check(motor.engage==300*ms,"reach postponed");
    o.delay=.05;
    motor.accept(menu,player,150*ms,l,rng);
    check(motor.engage==200*ms,"reach not advanced");
    motor.accept(menu,player,201*ms,l,rng);
    check(player.intent.takedown,"reach cancelled");
    o.partner="B:02";
    motor.accept(menu,player,250*ms,l,rng);
    check(motor.engage==300*ms && !player.intent.takedown,"target change");
  }
  for(bool carrier:{false,true}) {
   Scene s(m,l);
   auto y=m.field.width/2;
   s.f.control=carrier;
   s.track("A:target",{48,y+2,0});
   s.track("B:mark",{50,y-2,0});
   // Scene::pick compares every option to the same delivered observations
   // replayed with hidden opponent position and abilities replaced.
   auto result=s.pick();
   check(!result.actions.empty(),"empty live menu");
  }
}
size_t number(const Menu &m, Family f) {
  return std::count_if(m.actions.begin(), m.actions.end(),
                       [&](auto &o) { return o.family == f; });
}
// D3 supplies the imposed motor conditions. Compute the expectation
// before the trials, integrating catch probability instead of rolling grip.
// No actual ball trajectory or contest output enters this estimator.
using Lane = std::array<double, 9>;
Lane imposed(const Scene &s, const Option &o, const Athlete &receiver,
             const Athlete &defender, int sequence, Lane &prefix) {
  auto &l = s.l;
  Handling hands{l.p};
  struct Target {
    Vec body, left, right;
    double radius, capacity;
  };
  auto prep = [&](const Athlete &a) {
    auto point = o.target;
    point[1] = a.body.position[1];
    auto arms =
        hands.arms(a.body, {Action::Catch, Hold::Two, 0, true, false, point});
    auto centre = [](Arm x) { return scale(add(x.wrist, x.tip), .5); };
    return Target{a.body.position, centre(arms[0]), centre(arms[1]),
                  a.body.arm_span, hands.capacity(a, Hold::Two, true, false)};
  };
  std::array targets{prep(receiver), prep(defender)};
  Lane mean{};
  // Give the forecast one quarter the simulation SE of the 512
  // independent observed trials. Preserve the original prefix in each row.
  constexpr int n = 16 * 512;
  Cycle sample(1000000 + sequence);
  auto &aim = sample.stream("forecast.aim", s.a.id);
  auto &pace = sample.stream("forecast.touch", s.a.id);
  auto &rate = sample.stream("forecast.spin", s.a.id);
  auto &axis = sample.stream("forecast.axis", s.a.id);
  for (int j = 0; j < n; j++) {
    auto launch =
        Throwing{l.p}.launch(s.a, o.request, &aim, &pace, &rate, &axis);
    Tick delay = launch.action + launch.load + launch.plant + launch.brake +
                 std::llround(o.delay * second / ms) * ms;
    auto ball = launch.ball();
    Lane row{};
    int rebounds = 0;
    for (int k = 0; k < 5000; k++) {
      auto at = delay + k * ms;
      for (int id = 0; id < 2; id++) {
        auto &t = targets[id];
        if (distance(t.body, ball.p) > t.radius)
          continue;
        row[5 + id] = 1;
        if (std::max(norm(sub(t.left, ball.p)), norm(sub(t.right, ball.p))) >
            l.c.two_window)
          continue;
        bool ready = at >= std::llround(l.c.set_s * second);
        row[4] = 1;
        row[7] = ready;
        row[8] = id;
        auto speed = norm(ball.v);
        LaneLaw conditional{
            1, hands.probability(speed, t.capacity),
            hands.probability(speed, t.capacity * l.c.unset_share)};
        row[id] = conditional.secure({row[5 + id], double(ready)});
        break;
      }
      if (row[4])
        break;
      auto previous = ball;
      ball = l.flight.advance(ball, l.flight.dt);
      bool floor = previous.v[2] < 0 && ball.v[2] >= 0;
      if (Judge::end(l.pitch, previous.p, ball.p, 1, false, false, false,
                     floor) == Judge::Boundary) {
        row[3] = 1;
        break;
      }
      if (floor && ++rebounds > (o.arc == Arc::Bounce))
        break;
    }
    row[2] = 1 - row[0] - row[1] - row[3];
    for (size_t i = 0; i < row.size(); i++)
      mean[i] += row[i] / n;
    if (j == 511)
      for (size_t i = 0; i < row.size(); ++i)
        prefix[i] = mean[i] * 16;
  }
  return mean;
}
// D3 alternate deliveries. Prescribed hand targets at the lane midpoint
// and at the catch point. No Monte Carlo sampling from a decision score.
void replay(const Scene &s, const Option &o, double range, CSV &table,
            int sequence, CSV &conditional) {
  auto &l = s.l;
  auto receiver = s.a, defender = s.a;
  receiver.id = "A:R";
  receiver.body.position = s.mem.tracks.at(receiver.id).position;
  defender.id = "B:M";
  defender.team = "B";
  defender.body.position = s.mem.tracks.at(defender.id).position;
  receiver.body.pose = defender.body.pose = Pose::Empty;
  receiver.body.torso.angle = defender.body.torso.angle = -std::numbers::pi / 2;
  Lane prefix{};
  auto predicted = imposed(s, o, receiver, defender, sequence, prefix);
  constexpr std::array names{"catch",
                             "intercept",
                             "drop",
                             "boundary",
                             "first_touch",
                             "receiver_arrival",
                             "defender_arrival",
                             "ready_touch",
                             "defender_first"};
  // Independent motor streams across candidate paths as well as within one
  // path.
  Lane totals{};
  for (int i = 1; i <= 512; i++) {
    int seed = i <= 32 ? 32 * sequence + i : 2000000 + 512 * sequence + i;
    Cycle draws(seed);
    auto sample =
        Throwing{l.p}.launch(s.a, o.request, &draws.stream("throw.aim", s.a.id),
                             &draws.stream("throw.touch", s.a.id),
                             &draws.stream("throw.spin.rate", s.a.id),
                             &draws.stream("throw.spin.axis", s.a.id));
    auto ball = sample.ball();
    auto elapsed = sample.action + sample.load + sample.brake + sample.plant +
                   std::llround(o.delay * second / ms) * ms;
    Result result = Result::Drop;
    int impacts = 0;
    Lane observed{};
    Window contest;
    for (int step = 0; step < 5000; step++) {
      Tick at = elapsed + step * ms;
      std::vector<air::Touch> touches;
      for (auto *actor : {&defender, &receiver}) {
        if (distance(actor->body.position, ball.p) > actor->body.arm_span)
          continue;
        if (!observed[4])
          observed[actor == &receiver ? 5 : 6] = 1;
        Vec target = o.target;
        target[1] = actor->body.position[1];
        Attempt request{Action::Catch, Hold::Two, 0, true, false, target};
        if (auto touch = Handling{l.p}.contact(*actor, request, ball, at,
                                               l.flight.material)) {
          touches.push_back(*touch);
          if (!observed[4]) {
            observed[4] = 1;
            observed[7] = at >= std::llround(l.c.set_s * second);
            observed[8] = actor == &defender;
          }
        }
      }
      if (auto actual =
              contest.sample(at, touches, l.flight.material, l.p, draws)) {
        result = actual->holder.empty()          ? Result::Drop
                 : actual->holder == receiver.id ? Result::Catch
                                                 : Result::Intercept;
        break;
      }
      auto start = ball;
      ball = l.flight.advance(ball, l.flight.dt);
      bool floor = start.v[2] < 0 && ball.v[2] >= 0;
      auto end =
          Judge::end(l.pitch, start.p, ball.p, 1, false, false, false, floor);
      if (end == Judge::Boundary) {
        result = Result::Boundary;
        break;
      }
      if (floor && ++impacts > (o.arc == Arc::Bounce))
        break;
    }
    observed[0] = result == Result::Catch;
    observed[1] = result == Result::Intercept;
    observed[2] = result == Result::Drop;
    observed[3] = result == Result::Boundary;
    for (size_t k = 0; k < names.size(); k++) {
      totals[k] += observed[k];
      if (i == 32 || i == 512)
        conditional.row(names[k], sequence, range, int(o.arc), i, predicted[k],
                        totals[k], prefix[k]);
    }
    if (i > 32)
      continue;
    auto &pm = o.score.mass;
    table.row(range, int(o.arc), seed,
              pm[size_t(Result::Catch)] + pm[size_t(Result::Immediate)],
              pm[size_t(Result::Intercept)], pm[size_t(Result::Drop)],
              pm[size_t(Result::Boundary)], result == Result::Catch,
              result == Result::Intercept, result == Result::Drop,
              result == Result::Boundary);
  }
}
void audit(Match &m, const League &l, const Path &out) {
  int sequence = 0;
  CSV conditional(out / "conditional.csv",
                  "type,cell,metres,arc,n,p,actual,p512");
  CSV cases(out / "replay.csv", "metres,arc,seed,p_catch,p_intercept,p_drop,p_"
                                "boundary,catch,intercept,drop,boundary");
  CSV gates(out / "boundary.csv",
            "metres,pass,shot,direct,high,bounce,styles,apertures,spin,delayed,"
            "top_speed_mps,trials,refined,bounded,unsearched");
  for (double d : {2.99, 3., 3.99, 4., 10., 19.99, 20., 22., 22.01, 30., 30.01,
                   32., 32.01, 34., 34.01, 37., 45.}) {
    Scene s(m, l);
    s.a.body.position = {100 - d, 50, 0};
    s.track("A:R", {100 - d, 50 + d, 0});
    s.track("B:M", {100 - d, 50 + d / 2, 0});
    s.track("B:K", {99, 50, 0});
    s.pub.personnel.back().role = "Keeper";
    s.book.play.name = "quick";
    s.book.play.jobs["A:R"].route[s.ref.now + second] = {100 - d, 50 + d, 0};
    auto actions = s.pick();
    std::array<int, 3> arcs{};
    std::set<Style> styles;
    std::set<Vec> aperture;
    int spins = 0, late = 0;
    double fastest = 0;
    for (auto &o : actions.actions) {
      if (o.family == Family::Shot)
        aperture.insert(o.target);
      if (o.family != Family::Pass)
        continue;
      arcs[size_t(o.arc)]++;
      styles.insert(o.request.style);
      spins += o.request.spin_rate > 0;
      late += o.delay > 0;
      fastest = std::max(fastest, o.request.speed);
      auto motor = Throwing{l.p}.launch(s.a, o.request);
      std::vector<Impact> hits;
      auto state = l.flight.advance(motor.ball(), o.flight, &hits);
      check(norm(sub(state.p, o.target)) <= l.p["two_window"] &&
                hits.size() == int(o.arc == Arc::Bounce),
            "D1 flight replay");
    }
    auto pass = number(actions, Family::Pass),
         shot = number(actions, Family::Shot);
    for (auto arc : {Arc::Direct, Arc::High, Arc::Bounce}) {
      const Option *best = nullptr;
      for (auto &o : actions.actions)
        if (o.family == Family::Pass && o.arc == arc &&
            (!best || o.score.value > best->score.value))
          best = &o;
      if (best)
        replay(s, *best, d, cases, sequence++, conditional);
    }
    gates.row(d, pass, shot, arcs[0], arcs[1], arcs[2], styles.size(),
              aperture.size(), spins, late, fastest, actions.trials,
              actions.refined, actions.bounded, actions.unsearched);
    check(pass && shot && late && number(actions, Family::Carry) > 12 &&
              number(actions, Family::Reset),
          "D1 missing reachable action");
  }
  Scene s(m, l);
  s.track("A:near", {39, 50, 0});
  s.track("A:far", {40, 60, 0});
  s.a.body.pose = Pose::Exposed;
  Agent agent(l, s.f, 72, s.a.ratings);
  agent.remember({"A:near", Arc::Direct, "left pinned", s.ref.now});
  lab_id = "D5";
  auto first = agent.decide(s.read(), s.f);
  if (!l.exact) {
    Agent warm(l, s.f, 72, s.a.ratings);
    auto initial = warm.decide(s.read(), s.f);
    auto it = std::find_if(initial.actions.begin(), initial.actions.end(),
                           [](auto &o) { return o.family == Family::Pass; });
    check(it != initial.actions.end(), "warm candidate");
    warm.adopt(*it);
    auto cached = warm.decide(s.read(), s.f);
    check(warm.reuse.plans && warm.reuse.trajectories && warm.reuse.warm,
          "warm reprice");
    check(cached.actions.size() == initial.actions.size(), "cache coverage");
    for (size_t j = 0; j < cached.actions.size(); j++)
      check(cached.actions[j].score.value == initial.actions[j].score.value,
            "warm price");
    auto changed = s;
    changed.mem.tracks["A:far"].position[1] += 2;
    auto refresh = warm.decide(changed.read(), s.f);
    Agent clean(l, s.f, 72, s.a.ratings);
    clean.predictor =
        warm.predictor; // same fitted intentions, cold trajectory cache
    auto cold = clean.decide(changed.read(), s.f);
    check(cold.actions.size() == refresh.actions.size(), "invalidate targets");
    for (size_t j = 0; j < cold.actions.size(); j++)
      check(cold.actions[j].score.value == refresh.actions[j].score.value,
            "stale geometry");
  }
  auto old =
      std::find_if(first.actions.begin(), first.actions.end(), [](auto &o) {
        return o.family == Family::Pass && o.partner == "A:near";
      });
  check(old != first.actions.end(), "D5 specific failure");
  agent.adopt(*old);
  s.pub.personnel[0].excluded = true;
  s.ref.now += 189 * ms;
  auto after = agent.decide(s.read(), s.f);
  if (oracle) {
    Scene cp = s;
    cp.pub.personnel[0].excluded = false;
    cp.ref.now -= 189 * ms;
    Agent exact(*oracle, s.f, 72, s.a.ratings);
    exact.remember({"A:near", Arc::Direct, "left pinned", cp.ref.now});
    auto before = exact.decide(cp.read(), s.f);
    paired(first, before, 72, cp.ref.now, s.f.id);
    exact.adopt(*old);
    paired(after, exact.decide(s.read(), s.f), 72, s.ref.now, s.f.id);
  }
  check(after.choice.partner != "A:near" && number(after, Family::Pass) &&
            !number(after, Family::Exchange),
        "D5 excluded");
  check(!Agent::switches(0, .03, 0, l.p) &&
            Agent::switches(0, .03001, 0, l.p) &&
            !Agent::switches(0, .05, .03, l.p) &&
            !Agent::switches(0, .104, 0, l.p, .7) &&
            Agent::switches(0, .106, 0, l.p, .7),
        "D5 margin");
  auto timer = timing(s.a.ratings, l.p);
  decision::Clock clock;
  clock.next = 2 * second;
  check(!clock.due(s.read(), s.f, timer) &&
            clock.next == s.ref.now + timer.reaction,
        "D5 event wake");
  s.ref.now = clock.next;
  check(clock.due(s.read(), s.f, timer) && clock.trigger &&
            clock.next == s.ref.now + timer.cadence,
        "D5 cadence");
  s.ref.now = clock.next;
  check(clock.due(s.read(), s.f, timer) && !clock.trigger,
        "D5 consume wake only once");
  s.a.body.left_pinned = s.a.body.right_pinned = true;
  auto locked = s.pick();
  check(!number(locked, Family::Pass) && !number(locked, Family::Shot) &&
            number(locked, Family::Carry),
        "D1 arm pin");
}
void quality(Match &m, const League &l, const Path &out) {
  CSV stats(out / "quality.csv",
            "rating,n,mean,sd,target,correlation,agreement");
  Scene s(m, l);
  s.a.body.left_pinned = s.a.body.right_pinned = true;
  auto grid = s.pick();
  double peak = -100, runner = -100;
  for (auto &o : grid.actions)
    if (o.score.value > peak) {
      peak = o.score.value;
    }
  // Replay an unchanged pair of physical options, under common normal
  // innovations.
  for (auto &o : grid.actions)
    if (o.score.value < peak && o.score.value > runner)
      runner = o.score.value;
  double previous = 0;
  for (int j = 4; j <= 10; j++) {
    double rating = j / 10.;
    Noise z;
    Cycle bank(11);
    auto &stream = bank.stream("decision.quality", s.a.id);
    double sum = 0, sq = 0, prod = 0, last = 0;
    int same = 0, n = 40000;
    for (int i = 0; i < n; i++) {
      double e = z.draw(l, "carry", i * 189 * ms, 189 * ms, rating, stream);
      double alt = z.draw(l, "hold", i * 189 * ms, 189 * ms, rating, stream);
      sum += e;
      sq += e * e;
      prod += last * e;
      last = e;
      same += peak + e >= runner + alt;
    }
    double mean = sum / n, sd = std::sqrt(sq / n - mean * mean),
           target = .5 * (1 - rating), rho = sq ? prod / sq : 0;
    stats.row(rating, n, mean, sd, target, rho, same / double(n));
    check(std::abs(mean) < .01 && std::abs(sd - target) < .01 &&
              (!sq || std::abs(rho - std::exp(-.189)) < .025) &&
              same >= previous,
          "D4 sigma/persistence/order");
    previous = same;
  }
}
void perception(Match &m, const League &l, const Path &out) {
  CSV stats(
      out / "forecast.csv",
      "instinct,continue_mass,plan_error,free_error,plan_sd,free_sd,signal_sd");
  double weight = 0;
  for (double instinct : {.4, .7, 1.}) {
    Scene s(m, l);
    s.a.ratings.set(Rating::Instinct, instinct);
    s.track("A:R", {50, 50, 0});
    s.track("B:1", {60, 70, 0}, {0, 10, 0});
    Predictor fit;
    for (int i = 0; i < 6; i++) {
      fit.observe(s.read(), l);
      s.ref.now += 63 * ms;
      auto &t = s.mem.tracks["B:1"];
      t.captured = t.updated = s.ref.now;
      t.position[1] += .63;
    }
    double estimate = fit.beliefs.at("B:1").weights[0];
    check(estimate > weight, "D7 instinct");
    weight = estimate;
    auto free = fit.forecast(s.read(), l, "A:R", .5);
    s.board.heard.push_back({"A", "A:R", "request", s.ref.now, {}});
    s.board.heard.back().probability[size_t(prism::Meaning::Request)] = 1;
    lab_id = "D7";
    s.pick();
    lab_id = "D6";
    auto signal = fit.forecast(s.read(), l, "A:R", .5);
    s.board.heard.clear();
    Vec target{55, 50, 0};
    s.book.play.jobs["A:R"].route[s.ref.now + 500 * ms] = target;
    auto planned = fit.forecast(s.read(), l, "A:R", .5);
    stats.row(instinct, estimate, distance(target, planned.pos),
              distance(target, free.pos), planned.sd, free.sd, signal.sd);
    check(planned.sd < free.sd && signal.sd < free.sd &&
              distance(target, planned.pos) < distance(target, free.pos),
          "D7 prior");
  }
  // Signed error with the same delivered trajectory mirrored across
  // midfield. Exercise both chase and mark hypotheses (distinct bearings).
  CSV bias(out / "direction.csv",
           "mode,sign,continue,pursue,mark,zone,loose,dx,dy");
  for (bool mark : {false, true}) {
    Vec sum{};
    for (int sign : {-1, 1}) {
      Scene s(m, l);
      s.a.body.position = {50., 50., 0};
      s.mem.ball->position = {50., 50. + sign * 15., 2.};
      s.track("B:mark", {50., 50., 0.});
      s.track("A:lead", {50. + sign * 5., 50., 0.});
      // A self on top of the opponent would be the nearest mark.
      s.a.body.position = {50. - sign * 15., 50., 0.};
      Predictor pred;
      auto &t = s.mem.tracks["B:mark"];
      Vec start = t.position;
      auto &k = s.profile.known.at("B:mark");
      double a = k.traits[size_t(prism::Ability::Start)].mean;
      double vmax = k.traits[size_t(prism::Ability::Speed)].mean;
      auto sample = [&](double time) {
        Vec z = start;
        z[mark ? 0 : 1] +=
            sign * (vmax * time -
                    vmax * vmax / a * (1 - exponential(-time * a / vmax)));
        return z;
      };
      for (int i = 0; i < 6; i++) {
        double at = i * .063;
        t.position = sample(at);
        t.velocity[mark ? 0 : 1] =
            sign * vmax * (1 - exponential(-at * a / vmax));
        t.captured = t.updated = s.ref.now;
        pred.observe(s.read(), l);
        if (i < 5)
          s.ref.now += 63 * ms;
      }
      auto y = pred.forecast(s.read(), l, "B:mark", .063);
      auto residual = sub(y.pos, sample(6 * .063));
      sum = add(sum, residual);
      auto w = pred.beliefs.at("B:mark").weights;
      bias.row(mark ? "mark" : "chase", sign, w[0], w[1], w[2], w[3], w[4],
               residual[0], residual[1]);
      check(w[mark ? 2 : 1] > w[3], "D7 action likelihood");
    }
    check(norm(sum) < 1e-9, "D7 signed bias");
  }
  CSV looks(out / "gaze.csv", "attack,side,track,yaw,first_step");
  for (bool attack : {true, false})
    for (int side : {-1, 1}) {
      Scene s(m, l);
      s.f.control = attack;
      s.a.body.left_pinned = s.a.body.right_pinned = true;
      if (!attack) {
        s.ref.offence = "B";
        s.mem.ball->captured = s.ref.now;
        s.mem.ball->position = {55, 50, 2};
      }
      s.track(attack ? "A:1" : "B:1", {attack ? 45. : 32., 50. + side * 10, 0},
              {}, 8);
      s.track(attack ? "A:2" : "B:2", {45., 50. - side * 10, 0}, {}, .01);
      auto result = s.pick();
      auto k = Limits(s.a.ratings, l.p);
      move(s.a.body, k, {0, 0, result.gaze_angle});
      looks.row(attack, side, result.gaze, result.gaze_angle,
                s.a.body.gaze.angle);
      looks.out.flush();
      check(std::abs(s.a.body.gaze.angle) <= k.gaze * k.dt + 1e-12,
            "D6 gaze rate");
      check(result.gaze_angle * side > 0, "D6 refresh direction");
    }
}
void exchanges(Match &m, const League &l, const Path &out) {
  CSV stats(out / "exchanges.csv",
            "kind,scrim,vx,vy,n,give_ep,carry_ep,chosen");
  for (int type = 0; type < 3; type++)
    for (int snap : {0, 1})
      for (Vec velocity : {Vec{}, Vec{-3, 0, 0}, Vec{0, 1, 0}, Vec{4, 0, 0}}) {
        Scene s(m, l);
        s.ref.phase = snap ? prism::Phase::Scrimmage : prism::Phase::Live;
        s.a.ratings.set(Rating::ThrowPower, 0);
        s.track("A:R", {41, 50, 0}, velocity);
        if (type == 2)
          s.book.play.jobs["A:R"].responsibility = s.a.id;
        if (type == 1) {
          s.board.heard.push_back({"A", "A:R", "meet", s.ref.now, {}});
          s.board.heard.back().probability[size_t(prism::Meaning::Handoff)] = 1;
        }
        auto menu = s.pick();
        double keep = -100, give = -100;
        for (auto &o : menu.actions) {
          if (o.family == Family::Carry)
            keep = std::max(keep, o.score.value);
          if (o.family == Family::Exchange) {
            check(int(o.kind) == type, "D8 kind");
            give = o.score.value;
          }
        }
        stats.row(type, snap, velocity[0], velocity[1],
                  number(menu, Family::Exchange), give, keep,
                  menu.choice.family == Family::Exchange);
        check(keep > -100 && give > -100, "D8 give and keep");
      }
  // Isolate the three agreements. The runner is already at the
  // meeting point and the carrier can still choose to decline.
  CSV meet(out / "meet.csv", "kind,snap,x,seed,give,complete,p_failure");
  for (int type = 0; type < 3; type++)
    for (int snap : {0, 1})
      for (double x : {20., 50., 80.}) {
        Scene s(m, l);
        s.a.body.position = {x, 50, 0};
        s.mem.ball->position = {x, 50, 2};
        s.a.ratings.set(Rating::ThrowPower, 0);
        s.a.ratings.set(Rating::Playmaking, .7);
        if (snap)
          s.book.play.formation = "bunch";
        s.track("A:R", {x + .75, 50, 0}, {4, 0, 0});
        if (type == 2)
          s.book.play.jobs["A:R"].responsibility = s.a.id;
        if (type == 1) {
          s.board.heard.push_back({"A", "A:R", "meet", s.ref.now, {}});
          s.board.heard.back().probability[size_t(prism::Meaning::Handoff)] = 1;
        }
        for (int k = 0; k < 20; k++) {
          auto action = s.pick(k).choice;
          bool give = action.family == Family::Exchange;
          auto other = s.a;
          other.id = "A:R";
          other.body.pose = Pose::Empty;
          auto runner = s.mem.tracks.at(other.id);
          Random motor(k);
          double dt =
              double(exchange_time(s.a, action.delay, l.p, motor)) / second;
          other.body.position =
              add(runner.position, scale(runner.velocity, dt));
          Option receive{};
          receive.family = Family::Run;
          receive.meaning = prism::Meaning::Handoff;
          bool ok = give && compatible(s.a, other, receive);
          meet.row(type, snap, x, k, give, ok,
                   action.score.mass[size_t(Result::Failure)]);
        }
      }
  auto game = m;
  game.roster = {athlete(m, "A"), athlete(m, "B")};
  game.roster[1].body.position = {3, 0, 0};
  game.ball.position = {0, 0, 2};
  prism::Core core(game, 19);
  core.ref.whistle("A", "A:lab", "B:lab", true);
  check(core.signal(game, {"A:lab", "mesh", prism::Meaning::Handoff}),
        "D8 signal send");
  for (int i = 0; i < 300; i++)
    core.step(game);
  check(!core.minds.at("B:lab").board.heard.empty(), "D8 opponent heard");
}
void duels(Match &m, const League &l, const Path &out) {
  CSV stats(
      out / "duels.csv",
      "pose,speed,angle,seed,offered,subagent,move,brace,down,chosen_family");
  for (auto pose : {Pose::Braced, Pose::Tucked, Pose::Exposed, Pose::Extended})
    for (int speed : {0, 5, 10, 15})
      for (int angle : {-90, -45, 0, 45, 90})
        for (int seed = 0; seed < 128; seed++) {
          Scene s(m, l);
          s.a.ratings.set(Rating::ThrowPower, 0);
          s.a.ratings.set(Rating::Playmaking, .7);
          s.a.ratings.set(Rating::Evasion, .4 + .2 * (seed % 4));
          s.a.body.pose = pose;
          s.a.body.velocity = {double(speed), 0, 0};
          auto x = direction(angle * deg, 0);
          s.track("B:1", add(s.a.body.position, scale(x, 2)), scale(x, -5));
          s.f.engaged = seed % 2 == 0;
          auto menu = s.pick(seed);
          auto *best = &menu.actions[0];
          double high = -100;
          for (auto &o : menu.actions)
            if (o.family == Family::Duel) {
              check(!((o.move == Move::Juke || o.move == Move::Spin) &&
                      pose != Pose::Extended && pose != Pose::Exposed) &&
                        !(o.move == Move::StiffArm && pose == Pose::Braced),
                    "D9 illegal pose");
              if (o.perceived > high) {
                best = &o;
                high = o.perceived;
              }
            }
          stats.row(int(pose), speed, angle, seed, number(menu, Family::Duel),
                    best->variant, int(best->move), best->pose == Pose::Braced,
                    best->controlled, int(menu.choice.family));
        }
}
// Independent, prescribed postures as in the part 3b high wrap and rip labs.
// These test a carrier's live forecast for the straight-ahead option against
// Arena rather than testing the logistic fit against its training rows.
void collision_replay(const Match &base, const League &l, const Path &out) {
  using namespace contact::tests;
  CSV imposed(out / "imposed.csv", "type,speed,kg,pose,strength,p,actual");
  CSV data(out / "collision.csv", "event,pose,kg,strength,speed,p,actual");
  for (auto pose : {Pose::Exposed, Pose::Tucked, Pose::Braced, Pose::Loaded,
                    Pose::Extended})
    for (double kg : {160., 200., 240.})
      for (double strength : {.4, .7, 1.})
        for (double speed : {0., 5., 10., 15.})
          for (bool rip : {false, true}) {
            auto m = match(base, kg, 180);
            Scene s(m, l);
            auto &d = m.roster.front();
            auto &c = m.roster.back();
            c.body.pose = pose;
            c.body.velocity = d.body.velocity = {speed, 0, 0};
            c.ratings.set(Rating::Strength, strength);
            c.ratings.set(Rating::ThrowPower, 0);
            d.body.position = {rip ? -1. : -.82, 0, 0};
            if (rip) {
              m.ball.position = {-.35, .3, 1.7};
              reach(d.body, m.ball.position);
            } else {
              auto goal = centre(
                  at(contact::anatomy(c.body, l.law), contact::Site::Upper));
              goal[0] = -.12;
              for (bool left : {false, true}) {
                goal[1] = left ? -.06 : .06;
                reach(d.body, goal, left);
              }
              m.ball.position = {.35, .22, 1.45};
            }
            s.a = c;
            s.f.id = c.id;
            s.f.engaged = true;
            s.a.body.position = {40, 50, 0};
            s.ref.offence = s.pub.possession = c.team;
            s.track(d.id, add(s.a.body.position, d.body.position),
                    d.body.velocity);
            auto menu = s.pick();
            auto option = std::find_if(
                menu.actions.begin(), menu.actions.end(), [&](auto &o) {
                  return o.family == Family::Carry && o.pose == pose &&
                         o.effort == 1 && o.heading == 0;
                });
            check(option != menu.actions.end(), "D3 straight continuation");
            contact::Arena ar(m);
            ar.players[0].intent = {
                rip ? contact::Act::Strip : contact::Act::Drive, !rip};
            auto start = m.ball.position;
            Tick horizon = rip ? ms
                               : timing(c.ratings, l.p).cadence *
                                     Tick(l.p["horizon_steps"]);
            // Conditions are imposed here, before the arena advances.
            // The fixture starts on the ball or with both hands on the
            // carrier. A prescribed drive excludes a simultaneous rip.
            double capacity =
                l.law.security * c.body.mass * strength *
                (l.law.control +
                 l.law.handling * skill(c.ratings, Rating::BallHandling)) *
                l.law.poses[size_t(pose)];
            double force = l.law.rip * l.law.hold * kg *
                           skill(d.ratings, Rating::Strength) * l.law.wrap *
                           l.law.efficiency(d, Rating::Tackling);
            ContactPrior fixed{1, double(rip), {1, 0, 0}, 0};
            ContactLaw physics{
                l.given_grip(speed, 0, skill(d.ratings, Rating::Strength)),
                double(force > capacity), 0, 0};
            auto [loss, down] = physics.mix(fixed, horizon);
            check(physics.mix({1, double(rip), {1, 0, 0}, horizon + ms},
                              horizon) == std::pair{0., 0.},
                  "grip after horizon");
            for (Tick t = 0; t < horizon && ar.live && !ar.ball.holder.empty();
                 t += ms) {
              for (auto &player : ar.players)
                player.a.body.position =
                    add(player.a.body.position,
                        scale(player.a.body.velocity, l.law.dt));
              ar.ball.position = add(ar.players[1].a.body.position, start);
              ar.step(t);
            }
            bool y = rip ? ar.ball.holder.empty() : has(ar, "tackle");
            imposed.row(rip ? "strip" : "tackle", speed, kg, int(pose),
                        strength, rip ? loss : down, y);
            data.row(rip ? "strip" : "tackle", int(pose), kg, strength, speed,
                     option->score
                         .mass[size_t(rip ? Result::Strip : Result::Tackle)],
                     y);
          }
}
void tables(const League &l, const Path &out) {
  CSV log(out / "interpolation.csv", "test,n,median,p99,maximum");
  Random r(701);
  std::array<std::vector<double>, 6> errors;
  for (int j = 0; j < 4096; j++) {
    auto u = r.uniform(0, l.table.extent());
    auto az = r.uniform(-180, 180) * deg;
    auto tilt = r.uniform(-l.c.down_deg, l.c.up_deg) * deg;
    auto p = Vec{0, 0, r.uniform(.2, 5)};
    State s{p,
            scale(direction(az, tilt), u),
            {r.uniform(-190, 190), r.uniform(-190, 190), 0}};
    auto exact = l.flight.ground(s);
    auto approx = l.table.ground(s);
    double t = r.uniform(0, exact.time);
    auto x = l.flight.advance(s, t), y = l.table.advance(s, t);
    errors[0].push_back(norm(sub(x.p, y.p)));
    errors[1].push_back(norm(sub(x.v, y.v)));
    errors[2].push_back(std::abs(approx.time - exact.time));
    auto later =
        exact.time + r.uniform(.05, .95) * l.flight.ground(exact.after).time;
    x = l.flight.advance(s, later);
    y = l.table.advance(s, later);
    errors[3].push_back(norm(sub(x.p, y.p)));
    errors[4].push_back(norm(sub(x.v, y.v)));
    Racer athlete{{},
                  scale(direction(az, 0), r.uniform(0, l.c.top)),
                  l.c.top * r.uniform(.4, 1),
                  l.c.drive * r.uniform(.4, 1),
                  l.c.brake * r.uniform(.4, 1),
                  rated(l.p, Rating::Agility) * r.uniform(.4, 1),
                  0};
    Vec d{r.uniform(-100, 100), r.uniform(-100, 100), 0};
    errors[5].push_back(
        std::abs(travel(athlete, d, arrival(athlete, d)) - norm(d)));
  }
  int i = 0;
  for (auto name : {"position_m", "speed_mps", "first_impact_s", "second_leg_m",
                    "second_speed_mps", "race_residual_m"}) {
    auto &v = errors[i++];
    std::sort(v.begin(), v.end());
    log.row(name, v.size(), v[v.size() / 2], v[v.size() * 99 / 100], v.back());
  }
}
// Exercise absorption at binary64 rounding boundaries. Neither a small
// probability by itself nor an unchanged survival term is sufficient.
void pruning_bounds() {
  const auto tiny = std::numeric_limits<double>::epsilon() / 8;
  check(absorbed(tiny, 0, 1, .5, .5, .5), "rounded all contributions");
  check(!absorbed(tiny, 0, 1, .5, .5, 0), "first catch mass matters");
  check(!absorbed(tiny, 0, 1, 0, .5, .5), "interception location matters");
  check(!absorbed(tiny, 0, 1, .5, 0, .5), "first stop matters");
  check(!absorbed(4 * tiny, 0, .5, .5, .5, .5),
        "next defender survival matters");
  check(absorbed(.5, .5, 1, 0, 0, 0), "equal leg cannot win strict tie");
  Random rng(537);
  for (int i = 0; i < 32768; ++i) {
    auto live = rng.random(), stop = rng.random(), held = rng.random(),
         max = rng.random();
    auto upper = std::ldexp(rng.random(), -int(rng.choice(128)));
    double prior = i % 2 ? rng.random() : 0;
    if (!absorbed(upper, prior, live, max, stop, held))
      continue;
    for (double proposal : {upper, upper * rng.random(), 0.}) {
      auto state = [&](double h) {
        auto mass = live * h;
        return std::array{live * (1 - h), stop + mass, held + mass,
                          double(mass > max)};
      };
      check(state(prior) == state(std::max(prior, proposal)),
            "conservative lane bound");
    }
  }
}
static const Option &find_action(const Menu &menu, Family f, Id who = {}) {
  auto it =
      std::find_if(menu.actions.begin(), menu.actions.end(), [&](auto &o) {
        return o.family == f && (who.empty() || who == o.partner);
      });
  if (it == menu.actions.end())
    throw std::logic_error("missing family " + std::to_string(int(f)) + " " +
                           who);
  return *it;
}
static void defending(Scene &s) {
  s.f.control = false;
  s.a.body.pose = Pose::Empty;
  s.ref.offence = s.pub.possession = "B";
  s.mem.ball->updated = s.mem.ball->captured = s.ref.now;
  s.ref.game = 600 * second;
}
static void persistence_lab(Match &m, const League &l) {
  Scene s(m, l);
  defending(s);
  s.mem.ball->position = {47, 51, 0};
  s.a.ratings.set(Rating::LiveBallPursuit, .7);
  s.track("A:9", {38, 52, 0});
  s.track("B:1", {47, 51, 0});
  s.track("B:2", {47, 49, 0});
  s.a.ratings.set(Rating::Defending, .7);
  s.a.ratings.set(Rating::ZoneCoverage, .7);
  Agent agent(l, s.f, 72, s.a.ratings);
  auto menu = agent.decide(s.read(), s.f);
  auto delta = [](const Option &o) { return o.perceived - o.score.value; };
  auto a = delta(find_action(menu, Family::Mark, "B:1"));
  auto b = delta(find_action(menu, Family::Mark, "B:2"));
  check(a != b, "D4 separate mark errors");
  auto again = agent.decide(s.read(), s.f);
  check(delta(find_action(again, Family::Mark, "B:1")) == a &&
            delta(find_action(again, Family::Mark, "B:2")) == b,
        "D4 same instant stable");
  // Old mark drops from the menu. Switching to another mark still
  // requires a call about the vacated responsibility, even mid-speech.
  for (bool busy : {true, false}) {
    bool exercised = false;
    s.f.voice_wait = busy ? ms : 0;
    for (int seed = 0; seed < 256 && !exercised; seed++) {
      Agent policy(l, s.f, seed, s.a.ratings);
      Option missing{};
      missing.family = Family::Mark;
      missing.partner = "B:gone";
      policy.adopt(missing);
      auto choice = policy.decide(s.read(), s.f);
      if (choice.choice.family != Family::Mark)
        continue;
      check(choice.send && choice.send->meaning == prism::Meaning::Switch &&
                choice.send->key == missing.partner &&
                choice.send->hand == busy,
            "D5 vacated mark");
      exercised = true;
    }
    check(exercised, "D5 mark fixture");
  }
}
static void defence_lab(Match &m, const League &l, const Path &out) {
  // Vary uncertainty with identical motion, priors and draws. This
  // compares selected techniques as well as their foul prices.
  CSV sweep(out / "risk.csv",
            "velocity,sd,n,high_strikes,p_flagrant,hits_if_committed");
  for (double velocity : {-16., -8., -4., 0., 4., 8., 16.})
    for (double sd : {.01, .1, .5}) {
      Scene s(m, l);
      defending(s);
      s.f.engaged = true;
      s.track("B:1", {41, 50, 0}, {velocity, 0, 0}, sd);
      s.mem.ball->position = {41, 50, 1};
      s.mem.ball->velocity = {velocity, 0, 0};
      s.a.ratings.set(Rating::Defending, .7);
      s.a.ratings.set(Rating::Takedown, .7);
      int hits = 0, conditional = 0;
      double risk = 0;
      for (int seed = 1; seed <= 64; seed++) {
        auto menu = s.pick(seed);
        hits += menu.choice.hand == contact::Act::Hit;
        conditional +=
            menu.actions.at(menu.finish.value()).hand == contact::Act::Hit;
        for (auto &o : menu.actions)
          if (o.hand == contact::Act::Hit)
            risk = std::max(risk, o.score.mass[size_t(Result::Flagrant)]);
      }
      sweep.row(velocity, sd, 64, hits, risk, conditional);
      sweep.out.flush();
    }
  // Preserve the engaged one-metre condition. Also test pursuit at
  // ordinary D10 line separation, before the pair are in contact.
  CSV approach(out / "approach.csv",
               "side,others,rating,n,silent_pursuit,claimed_pursuit");
  CSV claims(out / "claims.csv",
             "side,others,rating,n,silent_pursuit,claimed_pursuit");
  CSV table(out / "defence.csv", "side,others,comm,options,chase,zone,claim,"
                                 "choice,head_risk,wrap_risk,strips,sheds");
  for (int side : {-1, 1})
    for (int n : {1, 5, 10}) {
      Scene s(m, l);
      defending(s);
      s.f.engaged = true;
      s.ref.defender = s.f.id;
      s.mem.ball->position = {41, 50, 1};
      s.track("B:1", {41, 50, 0}, {-4, 0, 0});
      s.track("B:2", {45, 50. + side * 9, 0});
      for (int i = 0; i < n; i++)
        s.track("A:" + std::to_string(i), {41., 50. + side * (i + .1), 0});
      prism::Word w{"A", "A:0", "call", s.ref.now, {}, "B:1"};
      w.probability[size_t(Meaning::Claim)] = 1;
      s.board.heard.push_back(w);
      double alone = 0;
      for (bool comm : {false, true}) {
        s.f.silent = !comm;
        auto menu = s.pick();
        auto &chase = find_action(menu, Family::Chase);
        auto &zone = find_action(menu, Family::Zone);
        check(zone.owner == Rating::ZoneCoverage, "zone owner");
        find_action(menu, Family::Mark, "B:2");
        find_action(menu, Family::Contain);
        find_action(menu, Family::Help);
        if (!comm)
          alone = chase.score.value;
        else
          check(chase.score.value < alone, "claim reduces duplicate pursuit");
        for (auto meaning :
             {Meaning::Claim, Meaning::Help, Meaning::Switch, Meaning::Cover})
          check(std::any_of(menu.signals.begin(), menu.signals.end(),
                            [&](auto &o) { return o.meaning == meaning; }) ==
                    comm,
                "defence signal");
        int strips = 0, sheds = 0;
        using contact::Act;
        double high = 0, low = 0;
        for (auto &o : menu.actions) {
          if (o.family == Family::Shed)
            ++sheds;
          if (o.family != Family::Finish)
            continue;
          check(o.owner == Rating::Takedown, "finish owner");
          if (o.hand == Act::Punch || o.hand == Act::Strip)
            ++strips;
          double flag = o.score.mass[size_t(Result::Flagrant)];
          if (o.hand == Act::Hit)
            high = std::max(high, flag);
          if (o.hand == Act::Wrap)
            low = std::max(low, flag);
        }
        check(strips && sheds == 3 && high > low &&
                  menu.choice.hand != Act::Hit,
              "priced high contact");
        table.row(side, n, comm, menu.actions.size(), chase.score.value,
                  zone.score.value, menu.send ? int(menu.send->meaning) : -1,
                  int(menu.choice.family), high, low, strips, sheds);
      }
      for (bool separated : {false, true}) {
        if (separated) {
          s.f.engaged = false;
          s.a.body.position[0] = 41 - 6;
        }
        for (double r : {.4, .7, .9, .99, 1.}) {
          s.a.ratings.set(Rating::Defending, r);
          s.a.ratings.set(Rating::ZoneCoverage, r);
          int count[2]{};
          for (int seed = 1; seed <= 256; seed++)
            for (int enabled : {0, 1}) {
              s.f.silent = !enabled;
              count[enabled] += s.pick(seed).choice.family == Family::Chase;
            }
          (separated ? approach : claims)
              .row(side, n, r, 256, count[0], count[1]);
        }
      }
    }
}
static void special_lab(Match &m, const League &l, const Path &out) {
  CSV table(out / "specialists.csv",
            "case,side,parameter,family,x,y,flight,takeoff,value");
  auto row = [&](Id label, int side, double param, const Option &o) {
    table.row(label, side, param, int(o.family), o.target[0], o.target[1],
              o.flight, o.takeoff, o.score.value);
  };
  for (int side : {-1, 1}) {
    Scene s(m, l);
    defending(s);
    // Incoming ball reaches a raised hand above standing reach at apex.
    s.track("B:1", {44, 50. + side * 3, 0});
    auto lim = Limits(s.a.ratings, l.p);
    double apex = std::sqrt(2 * lim.leap / lim.gravity);
    s.mem.ball->position = {40, 50. - side * 10 * apex,
                            s.a.body.standing_reach + lim.leap / 2};
    s.mem.ball->velocity = {0, side * 10., lim.gravity * apex / 2};
    auto air = s.pick();
    find_action(air, Family::Stay);
    bool jump = false, swat = false;
    for (auto &o : air.actions)
      if (o.family == Family::Meet) {
        if (o.contest == Action::Swat)
          swat = true;
        if (o.jump && o.flight >= apex && o.contest == Action::Catch) {
          // Ascending contact is allowed by §4. At full height the
          // independent solution below still requires apex timing.
          auto shoulder = s.a.body.parts[size_t(Part::LArm)].from[2];
          double remaining = std::max(0.,lim.leap-(o.target[2]-shoulder));
          double expected = apex - std::sqrt(2*remaining/lim.gravity);
          check(std::abs(o.flight - o.takeoff - expected) < 1e-10, "jump timing");
          if (!jump) {
            row("jump", side, apex, o);
            // Drive the proposed launch through the 1 ms body law and
            // require a physical palm contact on the stepped ball path.
            contact::Player player{};
            player.a = s.a;
            Motor motor;
            Cycle rng(22);
            auto selected = air;
            selected.choice = o;
            motor.accept(selected, player, 0, l, rng);
            Tick contact = -1;
            State actual{s.mem.ball->position, s.mem.ball->velocity};
            for (Tick time = 0; time < std::llround(o.flight * second);
                 time += ms) {
              motor.execute(player, time, l, lim);
              move(player.a.body, lim, motor.command);
              motor.place(player.a.body, time, l);
              actual = l.flight.advance(actual, lim.dt);
              if (Handling{l.p}.contact(player.a, motor.attempt(player.a.body),
                                        actual, time + ms, l.flight.material)) {
                contact = time + ms;
                break;
              }
            }
            check(contact > 0 && contact <= std::llround(o.flight * second),
                  "D12 stepped hand contact");
          }
          jump = true;
        }
      }
    check(jump && swat, "air menu");
    s.mem.ball->position = {40, 50. + side * 2, l.flight.material.diameter / 2};
    s.mem.ball->velocity = {};
    auto loose = s.pick();
    find_action(loose, Family::Loose);
    row("loose", side, 0, loose.choice);
    for (int depth : {10, 25, 55}) {
      Scene k(m, l);
      defending(k);
      k.a.role = k.f.role = "Keeper";
      k.a.body.position = {1, 50, 0};
      k.mem.ball->position = {double(depth), 50. + side * 8, 1};
      k.track("B:1", {double(depth), 50. + side * 8, 0});
      auto options = k.pick();
      bool inside = false, outside = false;
      for (auto &o : options.actions)
        if (o.family == Family::Guard) {
          check(o.target[0] >= 0 && o.target[0] <= l.pitch.length &&
                    o.target[1] >= 0 && o.target[1] <= l.pitch.width,
                "keeper boundary");
          if (distance(o.target, {0, 50, 0}) <= l.pitch.zone_radius)
            inside = true;
          else
            outside = true;
        }
      row("guard", side, depth, options.choice);
      table.out.flush();
      check(inside && outside &&
                (depth == 55 || side * (options.choice.target[1] - 50) > 0),
            "keeper threats");
    }
  }
  Scene keeper(m, l);
  keeper.a.role = keeper.f.role = "Keeper";
  keeper.a.body.position = {5, 50, 0};
  keeper.track("A:R", {25, 50, 0});
  auto distribution = keeper.pick();
  find_action(distribution, Family::Pass);
  for (auto &o : distribution.actions)
    check(o.family != Family::Shot, "Keeper distribution");
  row("distribute", 0, 0, distribution.choice);
  keeper.a.body.position = {20.1, 50, 0};
  keeper.track("A:back", {5, 50, 0});
  auto outside = keeper.pick();
  for (auto &o : outside.actions) {
    if (o.family == Family::Pass || o.family == Family::Exchange)
      check(o.partner != "A:back", "Keeper illegal return");
    if (o.family == Family::Carry || o.family == Family::Duel)
      check(distance(o.target, {0, 50, 0}) > l.pitch.zone_radius,
            "Keeper carry back");
  }
  row("outside", 0, 0, outside.choice);
}
static void signal_test(Match &m, const League &l) {
  contact::Player u{};
  u.a = athlete(m, "A");
  Limits k(u.a.ratings, l.p);
  contact::replan(u);
  u.a.body.velocity[2] = -2;
  contact::locomote(l.law, u, k, {});
  check(u.a.body.position[2] == 0 && u.a.body.velocity[2] == 0,
        "planted ground reaction");
  u.d.grounded = u.d.falling = true;
  u.a.body.dive_tilt = 1;
  for (Tick t = 0; t < k.rise; t += ms) {
    check(u.d.grounded, "full recovery time");
    contact::recover(u, k, t);
  }
  check(!u.d.grounded && !u.d.falling && !u.a.body.prone && !u.a.body.dive_tilt,
        "rise completes");
  for (int mirror : {-1, 1}) {
    Scene target(m, l);
    target.f.control = false;
    target.mem.ball.reset();
    target.a.body.pose = Pose::Empty;
    Vec aim{42, 50. + mirror, 2};
    auto &word = target.board.heard.emplace_back();
    word.team = "A";
    word.sender = "A:S";
    word.subject = target.f.id;
    word.probability[size_t(prism::Meaning::Pass)] = 1;
    word.meet = target.ref.now + second;
    word.point = aim;
    auto called = [&] {
      auto options = target.pick();
      return std::any_of(
          options.actions.begin(), options.actions.end(), [&](const Option &o) {
            return o.meaning == prism::Meaning::Pass && o.target == aim &&
                   o.family == Family::Run && o.flight == 1;
          });
    };
    check(called(), "received pass has timed route before sight");
    auto heard = target.pick();
    check(std::any_of(heard.actions.begin(), heard.actions.end(),
                      [&](auto &o) {
                        return o.family == Family::Meet &&
                               o.contest == Action::Catch && o.target == aim;
                      }),
          "warning enables early commitment");

    word.team = "B";
    check(!called(), "no opponent route");
    word.team = "A";
    word.meet = target.ref.now;
    check(!called(), "expired pass");
    for (bool ally : {true, false}) {
      Scene low(m, l);
      low.f.control = false;
      low.mem.ball.reset();
      low.a.body.velocity = {8, 0, 0};
      auto id = ally ? "A:1" : "B:1";
      Vec ahead{42, 50. + mirror * .1, 0};
      low.track(id, ahead);
      low.mem.tracks[id].low_profile = true;
      Option meet;
      meet.family = Family::Meet;
      meet.target = ahead;
      Command cmd{};
      check(steer(low.read(), l, meet, cmd).direction != cmd.direction,
            "avoid low body at catch");
      auto offer = low.pick();
      check(std::any_of(offer.actions.begin(), offer.actions.end(),
                        [](auto &o) { return o.collision_cost > 0; }),
            "low body priced");
      low.mem.tracks[id].low_profile = false;
      check(steer(low.read(), l, meet, cmd).direction == cmd.direction,
            "standing contest");
    }
  }
  Scene s(m, l);
  s.track("B:4", {42, 50, 0}, {-4, 0, 0});
  s.board.heard.push_back({"B", "B:4", "untranslated", s.ref.now, {}});
  auto &dist = s.board.meanings[{"B", "untranslated"}];
  dist.fill(l.p["signal_prior"]);
  size_t cursor = 0;
  auto before = dist;
  learn_signals(s.read(), s.board, cursor, l);
  check(before == dist && cursor == 0, "no hindsight");
  s.mem.tracks["B:4"].captured += ms;
  s.ref.now += ms;
  learn_signals(s.read(), s.board, cursor, l);
  check(cursor == 1 && dist[size_t(prism::Meaning::Claim)] >
                           before[size_t(prism::Meaning::Claim)],
        "opponent motion evidence");
}
} // namespace labs6
#include "fixation.hpp"
#include "motor_lab.hpp"
#include "surface.hpp"
namespace labs6 {
void catch_lab(Match,const League &,const Path &);
void probes(Match m, const League &l, const Path &out) {
  // A perceived head can require arm withdrawal even when the
  // feet have already begun to avoid. A hidden neighbour cannot.
  for (int mirror : {-1, 1}) {
    for (Id target : {"A:mate", "B:opponent"}) {
      Scene player(m, l);
      player.f.control = false;
      player.a.body.pose = Pose::Empty;
      player.mem.ball.reset();
      player.track(target, {40. + mirror, 50, 0});
      Motor hands;
      hands.action.contest = Action::Catch;
      hands.aim = {40. + mirror, 50, player.a.body.height};
      hands.track(player.read(), l, 0);
      check(hands.guard_reach, "forearm sweep across a seen head");
      player.mem.tracks.clear();
      hands.track(player.read(), l, 0);
      check(!hands.guard_reach, "no unseen guard");
      player.pick();
    }
  }
  // A circular normal at the centre of the goal line has exactly
  // half its disk above the floor, with a Rayleigh radial CDF.
  auto radius = l.pitch.goal_radius;
  for (double sd : {radius / 2, radius, radius * 2}) {
    auto mass = through_mouth(l, {}, radius, square(sd), square(sd), 0);
    check(std::abs(mass - (1 - exponential(-square(radius/sd)/2))/2) < 1e-8,
          "goal-plane joint normal");
  }
  check(through_mouth(l, {0, 0, -radius}, radius, 0, 0, 0) == 0 &&
        through_mouth(l, {0, 0, radius/2}, radius, 0, 0, 0) == 1,
        "goal-plane zero dispersion");
  lab_id="M";motor_lab(m,l,out);
  catch_lab(m,l,out);
  lab_id = "B1";
  surface_lab(m, l, out);
  lab_id = "A1";
  crossing_lab(m, l, out);
  lab_id = "D11";
  persistence_lab(m, l);
  defence_lab(m, l, out);
  signal_test(m, l);
  lab_id = "D12";
  special_lab(m, l, out);
  pruning_bounds();
  tables(l, out);
  lab_id = "D1";
  audit(m, l, out);
  lab_id = "D4";
  quality(m, l, out);
  lab_id = "D6";
  perception(m, l, out);
  lab_id = "D8";
  exchanges(m, l, out);
  lab_id = "D9";
  duels(m, l, out);
  lab_id = "D3";
  collision_replay(m, l, out);
}
} // namespace labs6

namespace labs6 {
// Witnesses of reachability. Direct inverse shooting and independent
// fixed-time inverse solves, verified against the millisecond world.
void arc_lab(Match &m,const League &l,Path out){
  Random gen(231);
  CSV log(out/"arcs.csv","trial,distance,arc,oracle,found,possible");
  for(int i=0;i<2000;i++){
    Scene s(m,l);
    auto gap=gen.uniform(5,30);
    Vec origin=s.a.body.position, p=add(origin,{gap,0,0});
    Vec run{gen.uniform(-2,2),gen.uniform(-2,2),0};
    s.a.body.velocity={gen.uniform(-2,2),gen.uniform(-2,2),0};
    s.track("A:target",p,run);
    Agent brain(l,s.f,i,s.a.ratings);
    auto result=brain.decide(s.read(),s.f);
    std::array<bool,3> found{};
    for(auto &o:result.actions) if(o.family==Family::Pass)
      found[size_t(o.arc)]=true;
    Throwing arm{l.p};
    auto release=arm.release_arm(s.a.body,Style::Over,false).tip;
    auto cap=arm.cap(s.a,Style::Over);
    auto pocket=[&](double t){
      Vec q=add(p,scale(run,t)); q[2]=release[2]; return q;
    };
    auto legal=[&](Vec v){
      Vec rel=sub(v,s.a.body.velocity);
      Request q{Style::Over,cap,bearing(rel),bearing({norm(horizontal(rel)),rel[2],0})};
      if(q.elevation>l.c.up_deg*deg || q.elevation< -l.c.down_deg*deg) return false;
      return norm(arm.launch(s.a,q).relative)+1e-6>=norm(rel);
    };
    for(int arc=0;arc<3;arc++){
      bool possible=false;
      if(!arc){
        double t=gap/cap;
        for(int j=0;j<6;j++){
          auto x=l.flight.aim(release,pocket(t),cap*.8);
          if(!x)break;
          auto hit=l.flight.plane(*x,pocket(t)[0]);
          if(!hit)break;
          double t2=0;
          // Integrate to the moving target plane.
          State a=*x;

          while(a.p[0]<pocket(t2)[0] && t2<4){a=l.flight.free(a,l.law.dt);t2+=l.law.dt;}
          if(norm(sub(a.p,pocket(t2)))<l.c.two_window && legal(x->v)){possible=true;break;}
          t=t2;
        }
      }else{
        for(double t:{1.9,2.3,2.7,3.1,3.5}){
          if(arc==1 && t<=std::sqrt(2*gap/l.flight.gravity))continue;
          auto target=pocket(t);
          Vec v=scale(sub(target,release),1/t);
          v[2]=l.flight.gravity*t/2*(arc==2?.55:1.);
          for(int j=0;j<12;j++){
            std::vector<Impact> hits;
            auto end=l.table.advance({release,v},t,&hits);
            auto miss=sub(target,end.p);
            if(norm(miss)<=l.c.two_window && hits.size()==size_t(arc-1)&&legal(v) && norm(sub(l.flight.advance({release,v},t).p,target))<=l.c.two_window){
              possible=true;break;
            }
            if(arc==2){
              auto high=v;high[2]+=.01;
              auto dz=(l.table.advance({release,high},t).p[2]-end.p[2])/.01;
              if(std::abs(dz)<.01)break;
              miss[2]=t*std::clamp(miss[2]/dz,-2.,2.);
            }
            v=add(v,scale(miss,1/t));
            if(norm(v)>2*cap)break;
          }
          if(possible)break;
        }
      }
      log.row(i,gap,arc,int(possible),int(found[arc]),int(possible||found[arc]));
    }
  }
}
}
