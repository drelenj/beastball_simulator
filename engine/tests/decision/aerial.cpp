#include "../../src/air_math.hpp"
// CX-H17. The fixture fixes the action, target, execution form and clock.
// All contact, movement, delivery and ball flight use the match laws.
#include "cx/solid.hpp"
#include "spot.hpp"
#include <iomanip>
#include <sstream>
using namespace labs6;
namespace {
struct Bank {
  const League &l;
  Match world;
  Throwing arm;
  Handling hands;
  const Flight &f;
  std::map<std::array<double, 10>, spot::Solution> cache;
  int seed{}, trial{};
  bool exact{};
  std::ostringstream digest;
  explicit Bank(const League &league, Match m)
      : l(league), world(m), arm{l.p}, hands{l.p}, f(l.flight) {
    world.roster = {athlete(m, "A")};
    world.ball.holder.clear();
  }
  // The one switch is scoped to this test executable, off between maps.
  void start(bool clean, int index) {
    exact_execution = exact = clean;
    seed = index;
    trial = 0;
    digest.str("");
  }
  void record(std::string result, double time, double measure) {
    check(std::isfinite(measure), "non-finite measurement");
    digest << result << ',' << std::llround(time * 1000) << ','
           << std::llround(measure * 1000000) << ';';
  }
  auto solve(const Athlete &a, double dx, double z, double drift, double share,
             Style style) {
    auto &b = a.body;
    auto h = arm.release_arm(b, style, false).tip[2];
    std::array<double, 10> key{dx,
                               z - h,
                               drift,
                               share,
                               arm.cap(a, style),
                               b.velocity[0],
                               b.velocity[1],
                               b.velocity[2],
                               double(style),
                               b.torso.angle};
    if (!cache.contains(key))
      cache[key] =
          spot::Inverse{f, arm, a, {dx, 0, z - h}, {0, drift, 0}, share, style}
              .solve();
    return cache.at(key);
  }
  // Pair the launch streams. Isolate direction, speed and the extra
  // angular scatter due to movement. These are counterfactuals, not
  // additive scalar distances.
  struct Errors {
    double all{}, aim{}, pace{}, moving{}, time{}, speed{}, arm{};
    bool floor{};
  };
  Errors shoot(Athlete a, spot::Solution solution, double distance, double z,
               double lateral, int pair, Tick begin = 0) {
    Cycle rng(pair);
    auto q = solution.request;
    auto wind = Windup::begin(a, q, begin, arm);
    auto clean = arm.launch(a, q);
    Vec point = add(clean.point, {distance, 0, 0});
    point[2] = z;
    Vec drift{0, lateral, 0};
    auto get = [&](State ball) { return spot::arrive(f, ball, point, drift); };
    auto delivered = a;
    auto released = wind.finish(delivered, wind.release, arm, rng);
    check(bool(released), "throw motor refused");
    auto hit = get(released->ball());
    auto err = norm(hit.miss);
    Errors e{err,
             err,
             err,
             0,
             hit.time,
             norm(released->world),
             norm(released->relative),
             hit.floor};
    if (!exact) {
      Cycle isolate(pair);
      auto aim = arm.launch(a, q, &isolate.stream("throw.aim", a.id));
      auto pace =
          arm.launch(a, q, nullptr, &isolate.stream("throw.touch", a.id));
      auto aimed = get(aim.ball());
      e.aim = norm(aimed.miss);
      e.pace = norm(get(pace.ball()).miss);
      Cycle paired(pair);
      auto &angles = paired.stream("throw.aim", a.id);
      auto sigma = clean.sigma_angle / clean.movement;
      auto yaw = q.azimuth + sigma * normal(angles);
      auto pitch = q.elevation + sigma * normal(angles);
      auto bodyOnly = clean.ball();
      bodyOnly.v =
          add(clean.body, scale(direction(yaw, pitch), norm(clean.relative)));
      e.moving = norm(sub(aimed.miss, get(bodyOnly).miss));
    }
    return e;
  }
  void jumps(std::ostream &out) {
    for (std::string action : {"jump_shot", "jump_pass", "catch_release"})
      for (int distance : {10, 20})
        for (double phase : {.25, .50, .85}) {
          int pair = seed * 100000 + ++trial;
          for (double share : {.8, .9, 1.})
            for (int rating = 5; rating <= 10; rating++) {
              auto m = world;
              contact::Arena arena(m, pair);
              auto &u = arena.players.front();
              auto &a = u.a;
              auto &b = a.body;
              a.ratings.set(Rating::Jump, rating / 10.);
              const bool combo = action == "catch_release";
              b.pose = combo ? Pose::Empty : Pose::Loaded;
              Limits k(a.ratings, l.p);
              auto response = timing(a.ratings, l.p);
              // One second of approach following the response, then turn
              // toward the spot. The run-up is oblique to the throw.
              auto angle = std::numbers::pi / 6;
              b.travel.angle = b.torso.angle = b.gaze.angle = angle;
              int begin = int((response.reaction + response.sense) / ms);
              int jump = begin + int(second / ms);
              double duration = 2 * std::sqrt(2 * k.leap / k.gravity);
              int release =
                  jump + int(std::lround(duration * phase / k.dt)) - 1;
              int taken = -1, landing = -1;
              Cycle random(pair);
              Motor motor;
              motor.action.family = Family::Meet;
              motor.action.contest = Action::Catch;
              motor.hands_since = begin * ms;
              motor.sighted = true;
              auto &palms = random.stream("motor.palms", a.id);
              for (auto &e : motor.palms.error)
                e = execution_error(
                    palms, placement_sd(a.ratings, Rating::Catching, l.p));
              Attempt attempt{Action::Catch, Hold::Two, begin * ms, true};
              attempt.placed = true;
              contact::Solid solid(l.p);
              const int meet = jump + int(std::lround(duration / 4 / k.dt));
              // Construct the incoming feed to the prescribed point from
              // the same no-contact approach, then play forward with contact.
              auto stride = [&](Body &body, int i) {
                if (i < begin)
                  return;
                Command c;
                c.direction = angle;
                c.torso = i >= jump ? 0 : angle;
                c.gaze = 0;
                c.jump = i == jump;
                c.holding_set =
                    combo && i < meet && (i - begin) * k.dt >= l.c.set_s;
                move(body, k, c);
              };
              State feed;
              auto &ball = arena.ball;
              bool stopped = false;
              std::string reason = "pending";
              if (combo) {
                auto preview = b;
                for (int i = 0; i <= meet; i++)
                  stride(preview, i);
                feed = {
                    add(preview.position,
                        {.38, 0, preview.parts[size_t(Part::LArm)].from[2]}),
                    {-10, 0, 0}};
                motor.aim = feed.p;
                motor.meeting = meet * ms;
                for (int i = 0; i < meet; i++)
                  feed = f.free(feed, -k.dt);
              }
              Athlete at;
              for (int i = 0; i <= jump + int(duration / k.dt) + 3; i++) {
                stride(b, i);
                if (combo && taken < 0 && !stopped) {
                  motor.incoming_path = sub(feed.v, b.velocity);
                  motor.place(b, ms * i, l);
                  auto previous = feed.p;
                  if (i)
                    feed = f.free(feed, k.dt);
                  ball.position = feed.p;
                  ball.velocity = feed.v;
                  if (auto hit =
                          hands.contact(a, attempt, feed, ms * i, f.material)) {
                    auto outcome = resolve(std::span<const Touch>(&*hit, 1),
                                           f.material, l.p, random);
                    if (outcome.holder == a.id) {
                      taken = i;
                      b.pose = Pose::Exposed;
                    } else {
                      reason = hit->chance < .5 ? "catch_speed" : "catch_draw";
                      stopped = true;
                    }
                  } else if (i >= begin &&
                             norm(sub(feed.p, b.position)) <
                                 b.standing_reach + f.material.diameter) {
                    WorldPose pose;
                    pose.transform(b);
                    contact::subdivide(u.rig, pose, arena.law);
                    auto mask = contact::Pocket::approach(hands, a, attempt,
                                                          ball, ms * i);
                    if (auto block = solid.resolve(
                            arena, previous, {}, false,
                            std::span<const contact::Pocket>(&mask, 1))) {
                      reason = block->hand ? "catch_edge" : "catch_body";
                      stopped = true;
                    }
                  }
                }
                if (i == release)
                  at = a;
                if (i >= jump && b.jump == Jump::Landing) {
                  landing = i;
                  break;
                }
              }
              check(landing > release, "jump landing");
              // Earlier throws can load during approach. A received ball can
              // only start a windup after it is secured.
              auto setup = at;
              setup.body.pose = combo ? Pose::Exposed : Pose::Loaded;
              auto wind = Windup::begin(
                  setup, Request{Style::Over, arm.cap(setup, Style::Over)}, 0,
                  arm);
              Tick start = ms * release - wind.release;
              double lateral = action == "jump_shot" ? 0 : 4;
              double z = action == "jump_shot" ? 1.5 : 1.4;
              Errors result;
              double height = 0, planned = 0;
              if (combo && (taken < 0 || taken > release)) {
                if (reason == "pending")
                  reason = "not_in_control";
              } else if (start < (combo ? taken : begin) * ms)
                reason = "late_load";
              else {
                auto sol = solve(at, distance, z, lateral, share, Style::Over);
                reason = sol.reason;
                if (sol.solved) {
                  planned = sol.time;
                  result = shoot(at, sol, distance, z, lateral, pair, start);
                  height = arm.release_arm(at.body, Style::Over, false).tip[2];
                  reason = result.floor                           ? "floor"
                           : result.all > f.material.diameter / 2 ? "off_spot"
                                                                  : "on_spot";
                }
              }
              record(reason, result.time, result.all);
              out << exact << ',' << seed << ',' << action << ',' << distance
                  << ',' << phase << ',' << share << ',' << rating << ','
                  << reason << ',' << jump << ',' << taken << ',' << release
                  << ',' << start / double(ms) << ',' << height << ','
                  << at.body.torso.angle << ',' << result.arm << ','
                  << result.speed << ',' << planned << ',' << result.time << ','
                  << result.all << ',' << landing << ',' << b.position[0] << ','
                  << b.position[1] << ',' << norm(b.velocity) << ','
                  << landing + 1 - release << '\n';
            }
        }
  }
  void spots(std::ostream &out) {
    for (int gait = 0; gait <= 3; gait++)
      for (int bearing : {0, 90, -90, 135, 180}) {
        if (!gait && bearing)
          continue;
        for (double side : {0., 4.})
          for (int distance = 5; distance <= 40; distance += 5) {
            int pair = seed * 100000 + ++trial;
            for (Rating k :
                 {Rating::ThrowPower, Rating::ThrowAccuracy, Rating::Touch})
              for (int i = 5; i <= 10; i++) {
                auto a = world.roster.front();
                a.body.pose = Pose::Loaded;
                a.ratings.set(k, i / 10.);
                Limits lim(a.ratings, l.p);
                auto speed = gait == 0   ? 0.
                             : gait == 1 ? lim.walk / 2
                             : gait == 2 ? lim.top / 2
                                         : lim.top;
                a.body.travel.angle = bearing * deg;
                a.body.velocity = scale(direction(bearing * deg, 0), speed);
                // Release-plane control. The torso faces downfield at release.
                auto sol = solve(a, distance, 1.4, side, 1., Style::Over);
                Errors e;
                if (sol.solved)
                  e = shoot(a, sol, distance, 1.4, side, pair);
                auto why = !sol.solved                       ? sol.reason
                           : e.floor                         ? "floor"
                           : e.all > f.material.diameter / 2 ? "off_spot"
                                                             : "on_spot";
                record(why, e.time, e.all);
                out << exact << ',' << seed << ',' << gait << ',' << bearing
                    << ',' << distance << ',' << side << ','
                    << (k == Rating::ThrowPower ? "power"
                        : k == Rating::Touch    ? "touch"
                                                : "accuracy")
                    << ',' << i << ',' << why << ',' << sol.need << ','
                    << sol.limit << ',' << sol.time << ',' << e.time << ','
                    << e.all << ',' << e.aim << ',' << e.pace << ',' << e.moving
                    << ',' << e.speed << '\n';
              }
          }
      }
  }
};
} // namespace
int main(int argc, char **argv) {
  check(argc == 4, "rules ep output");
  auto match = load_match(argv[1]);
  League league(match, argv[2]);
  Bank bank(league, match);
  Path root(argv[3]);
  std::filesystem::create_directories(root);
  std::ofstream proof(root / "digest.txt");
  auto run = [&](auto fn, std::string name, std::string header, int repeats) {
    std::ofstream output(root / (name + ".csv"));
    output << header << "\n";
    std::string first;
    for (int i = 1; i <= 5 + repeats; i++) {
      bool clean = i <= 5;
      bank.start(clean, clean ? i : i - 5);
      std::ostringstream rows;
      rows << std::setprecision(15);
      (bank.*fn)(rows);
      if (clean) {
        auto hash = sha256(bank.digest.str());
        if (i == 1)
          first = hash;
        check(first == hash, "seed changed exact action");
        proof << name << ' ' << i << ' ' << hash << '\n';
      }
      if (!clean || i == 1)
        output << rows.str();
      exact_execution = false;
    }
  };
  run(&Bank::jumps, "jump",
      "exact,seed,action,distance,phase,share,tenths,result,takeoff,catch_ms,"
      "slot,windup,height,torso,arm,speed,planned,flight,error,landing,x,y,"
      "land_speed,until_ground_ms",
      4);
  run(&Bank::spots, "spots",
      "exact,seed,gait,bearing,distance,lateral,rating,tenths,result,required,"
      "capacity,planned,seconds,error,aim_only,speed_only,extra_motion,launch",
      8);
}
