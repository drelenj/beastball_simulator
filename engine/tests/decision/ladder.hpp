#pragma once
// Start at possession, with the same sensory, decision and motor path as D10.
// The drill names a skill, never a receiver, aim, technique or outcome.
namespace labs6 {
struct Drill {
  Id rung;
  int offence{}, defence{}, metres{}, route{};
  double tackle{}, evasion{};
  GridTest::Shape shape;
  double weight{},dx{},dy{},second_y{};
  double speed{}; // scripted runner on route 0 straight, 1 curve, 2 one late cut
  bool scripted() const { return rung=="dodge" || rung=="T2"; }
  bool pass() const { return offence > 1; }
  void line_up(Athlete &a, int index, const League &l, prism::Plan &plan,
               int side) const {
    auto &b = a.body;
    shape.apply(b, l.p);
    bool attack = a.team == "A", runner = attack && index != 1;
    b.position = {l.pitch.length / 5, l.pitch.width / 2, 0};
    if(rung=="solo") b.position={double(metres),dy,0};
    if (rung=="T2") {
      if(!attack) {
        b.position[0]+=dx;
        b.position[1]+=side*dy;
        a.ratings.set(Rating::Tackling, tackle);
      }
    } else if (rung=="dodge") {
      if(!attack){
        b.position[0]+=dx+(index?8:0);
        b.position[1]+=index?second_y:dy;
      }
      for(auto &v:a.ratings.value)v=.80;
    } else if (rung=="TL2S" && !attack) {
      b.position[0]+=metres+(index?8:0);
      if(index) b.position[1]+=second_y;
      a.ratings.set(Rating::Tackling,tackle);
    } else if (!attack) {
      b.position[0] += pass() ? metres / 2. : metres;
      b.position[1] += side * (index ? -1 : 1) *
                       (pass()         ? metres / 4.
                        : defence == 1 ? 0.
                                       : b.arm_span);
      a.ratings.set(Rating::Tackling, tackle);
    } else if (runner) {
      b.position[0] += metres;
      if (index == 2)
        b.position[1] -= side * metres / 2.;
      if (route != 0)
        b.velocity[0] = Limits(a.ratings, l.p).top / 2;
      if (route != 1)
        plan.jobs[a.id].route[4 * second] =
            add(b.position, scale(b.velocity, 4));
    } else
      a.ratings.set(Rating::Evasion, evasion);
    b.torso.angle = b.gaze.angle = (!attack || runner) ? std::numbers::pi : 0.;
    if (pass() && runner && route)
      b.torso.angle=0;
    b.travel.angle = attack ? 0. : std::numbers::pi;
    if(rung=="solo" && route)b.torso.angle=b.travel.angle=b.gaze.angle=side*std::numbers::pi/2;
  }
};
void play(Match, const League &, int, bool, double, int, Id, Stats &,
          const Drill *);
inline void ladder(const Match &m, const League &l, Stats &stats, Path out,
                   Id rung, int only) {
  auto grid = std::getenv("CX_GRID");
  if (!grid)
    throw std::runtime_error("supply CX_GRID");
  std::ifstream file(grid);
  std::string line;
  GridTest::Shape body{};
  while (std::getline(file, line)) {
    if (!line.starts_with("4,"))
      continue;
    std::replace(line.begin(), line.end(), ',', ' ');
    std::istringstream row(line);
    int id;
    double ratio;
    row >> id >> body.height >> ratio >> body.span >> body.reach >> body.mass;
  }
  check(body.height > 0, "median body");
  CSV cases(out / "cases.csv",
            "seed,rung,attack,defence,metres,route,tackling,evasion");
  int seed = 0;
  // Fresh random streams for a result not used while building.
  const int fresh=std::getenv("CX_FRESH")?std::atoi(std::getenv("CX_FRESH")):0;
  auto visit = [&](int a, int d, int gap, int route, int tk, int ev,
                   int repeat) {
    ++seed;
    if (rung=="PL3" && std::getenv("CX_OUTDIG") && route!=1) return;
    if (rung=="PL3" && std::getenv("CX_CARD0") && route) return;
    // Open 3v2 comparison, two mirrors of all 12 cells per stream.
    if (rung=="PL2" && std::getenv("CX_LIVE") && (d!=2 || repeat>=2)) return;
    if (only && seed != only)
      return;
    Drill exercise{rung, a, d, gap, route, tk / 10., ev / 10., body};
    exercise.dx=gap;
    if(rung=="TL2S") exercise.second_y=repeat%2 ? (repeat%4==1 ? 10 : -10) : 0;
    cases.row(seed, rung, a, d, gap, route, exercise.tackle, exercise.evasion);
    play(m, l, seed + fresh, false, l.pitch.length / 5, repeat % 2 ? -1 : 1, rung,
         stats, &exercise);
  };
  if(rung=="dodge"){
    for(int d:{1,2}) for(double w:{.5,1.,2.}){
      Random gen(411+fresh);
      for(int i=1;i<=200;i++){
        Drill q{rung,1,d,0,0,.8,.8,body,w,gen.uniform(10,40),gen.uniform(-6,6),gen.uniform(-10,10)};
        ++seed;
        if(only && seed!=only)continue;
        if(std::getenv("CX_TRACE_H5") && (d!=2 || w<1 || i>65)) continue;
        play(m,l,i+fresh,false,l.pitch.length/5,1,rung,stats,&q);
      }
    }
  } else if(rung=="T2") {
    for(int route:{0,1,2}) for(double speed:{5.,7.}) for(double x:{10.,20.,30.})
      for(double y:{0.,4.}) for(int i=0;i<10;i++){
        ++seed;
        if(only && seed!=only)continue;
        auto level=std::getenv("CX_TACKLE");
        Drill q{rung,1,1,0,route,level?std::atoi(level)/10.:.7,.7,body,0,x,y};
        q.speed=speed;
        cases.row(seed,rung,1,1,x,route,speed,y);
        play(m,l,seed+fresh,false,l.pitch.length/5,i%2?-1:1,rung,stats,&q);
      }
  } else if (rung=="solo") {
    CSV starts(out/"starts.csv","seed,x,y,sideways");
    for(int i=0;i<10;i++) for(int x:{20,40,60,80})for(int y:{5,20,35,50,65})for(int turn:{0,1}){
      ++seed;
      if(only && seed!=only)continue;
      Drill q{rung,1,0,x,turn,.7,.7,body};
      q.dy=y;
      starts.row(seed,x,y,turn);
      play(m,l,seed,false,x,i%2?-1:1,rung,stats,&q);
    }
  } else if (rung == "PL3") {
    int reps =
        std::getenv("CX_GROUPS") ? std::atoi(std::getenv("CX_GROUPS")) : 1;
    for (int n = 0; n < reps; n++)
      for (int card = 0; card < 4; card++)
        for (int mirror = 0; mirror < 2; mirror++)
          visit(3,
                std::getenv("CX_CARDS") ? (std::getenv("CX_ALIGN") ? 3 : 4) : 2,
                12, card, 7, 7, mirror);
  } else if (rung == "PL1" && std::getenv("CX_CALIBRATION")) {
    // Independent extension. Fixed routes bracket the two most common arcs.
    seed=std::getenv("CX_EXTRA")?10280:10000;
    for(int rep=0;rep<(std::getenv("CX_EXTRA")?50:std::getenv("CX_PAIR")?140:std::getenv("CX_H4")?480:240);rep++)
      for(int gap:{10,15})
        visit(2,0,gap,0,7,7,rep);
  } else if (rung == "PL1" || rung == "PL2") {
    for (int rep = 0; rep < 6; ++rep)
      for (int gap = 5; gap <= 20; gap += 5)
        for (int route = 0; route < 3; ++route)
          if (rung == "PL1")
            visit(2, 0, gap, route, 7, 7, rep);
          else
            for (int d : {1, 2})
              visit(d + 1, d, gap, route, 7, 7, rep);
  } else {
    check(rung == "TL1" || rung == "TL2" || rung=="TL2S", "rung");
    for (int rep = 0, reps = std::getenv("CX_REPS") ? std::atoi(std::getenv("CX_REPS")) : 12; rep < reps; ++rep)
      for (int gap = 10; gap <= 40; gap += 5) {
        auto level=std::getenv("CX_TACKLE");
        visit(1, rung == "TL1" ? 1 : 2, gap, 0, level?std::atoi(level):7, 7, rep);
        if (rung == "TL1" && rep < 2 && !std::getenv("CX_EVEN_ONLY"))
          for (int t = 4; t <= 10; t++)
            for (int e = 4; e <= 10; e++)
              if (t != 7 || e != 7)
                visit(1, 1, gap, 0, t, e, rep);
      }
  }
}
} // namespace labs6
