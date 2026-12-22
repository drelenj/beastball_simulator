#include "../../src/air_math.hpp"
#include "../decision/fixture.hpp"
#include "cx/solid.hpp"
#include <sstream>
namespace nulla {
using namespace labs6;
namespace ct = cx::contact;
using ct::Act;
using ct::Player;
using ct::Site;
constexpr double pi = std::numbers::pi;
struct Suite {
  Match m;
  League l;
  Path out;
  std::array<Athlete, 3> bodies;
  CSV rows, frames;
  Suite(char **v)
      : m(load_match(v[1])), l(m, v[2]), out(v[3]),
        rows(out / "runs.csv",
             "group,action,body,axis,rating,n,done,metric,oracle,residual,bias,"
             "ratio,anchor_n,anchor_yes"),
        frames(out / "frames.csv",
               "group,action,body,rating,ms,id,x,y,z,vx,vy,torso,gaze,pose,"
               "jump,prone,dive,lx,ly,lz,rx,ry,rz,bx,by,bz,holder") {
    std::ifstream in(v[4]);
    std::string s;
    getline(in, s);
    for (int i = 0; i < 9; i++) {
      getline(in, s);
      if (i % 4)
        continue;
      auto &a = bodies[i / 4];
      a = athlete(m, "A");
      a.role = "field";
      auto &b = a.body;
      std::replace(s.begin(), s.end(), ',', ' ');
      std::istringstream f(s);
      double ratio;
      int key;
      check(bool(f >> key >> b.height >> ratio >> b.arm_span >>
                 b.standing_reach >> b.mass) &&
                i == key,
            "body");
      build_body(b, l.p);
      b.position = {32, m.field.width / 2, 0};
    }
  }
  int size{};
  double r{};
  Id axis, group, name;
  bool recording{};
  template <class F>
  void sweep(Id g, Id n, std::initializer_list<std::pair<Rating, Id>> keys,
             F run) {
    group = g;
    name = n;
    for (size = 0; size < 3; size++)
      for (auto [key, label] : keys)
        for (double rating : {.4, .65, .7, .8, 1.}) {
          const bool physical =
              key == Rating::Speed || key == Rating::Acceleration ||
              key == Rating::Deceleration || key == Rating::Agility ||
              key == Rating::Jump || key == Rating::ThrowPower ||
              key == Rating::Strength;
          if (physical ? rating == .4 : (rating == .65 || rating == .8))
            continue;
          auto a = bodies[size];
          axis = label;
          r = rating;
          a.ratings.set(key, r);
          recording = label == keys.begin()->second &&
                      (r == .7 || ((group == "physics" || group == "strips") &&
                                   (r == .4 || r == 1)));
          run(a, Limits(a.ratings, l.p));
        }
  }
  void row(double result, double expected, int made = 1, int n = 1,
           double bias = 0, double ratio = 0, int trials = 0, int yes = 0) {
    check(std::isfinite(result + expected + bias + ratio) && made <= n,
          "measurement");
    rows.row(group, name, size, axis, r, n, made, result, expected,
             std::abs(result - expected), bias, ratio, trials, yes);
  }
  void frame(int i, const Athlete &a, Vec ball = {}, Id holder = "",
             bool end = false) {
    if (!recording || (!end && i % 32))
      return;
    auto &b = a.body;
    Attempt q;
    q.placed = true;
    auto h = Handling{l.p}.arms(b, q);
    auto x = h[0].tip, y = h[1].tip;
    if (!norm(ball)) {
      ball = b.position;
      ball[2] += b.com_height;
    }
    frames.row(group, name, size, r, i, a.id, b.position[0], b.position[1],
               b.position[2], b.velocity[0], b.velocity[1], b.torso.angle,
               b.gaze.angle, int(b.pose), int(b.jump), b.prone, b.diving, x[0],
               x[1], x[2], y[0], y[1], y[2], ball[0], ball[1], ball[2], holder);
  }
  void pursuit();
  void inflight();
  void impacts();
  void solve(int);
  void movement();
  void hands();
  void throws();
  void precision();
  void duels();
  void physics();
  void hplace(Body &b, Palms &p, Vec x) {
    Handling{l.p}.place(b, p, x, true, l.law.dt, l.c.palm_speed);
  }
};
#include "catalog.hpp"
#include "first.hpp"
#include "impacts.hpp"
#include "inflight.hpp"
#include "solve.hpp"
} // namespace nulla
int main(int argc, char **argv) {
  if (argc < 6)
    return 2;
  std::filesystem::create_directories(argv[3]);
  nulla::Suite suite(argv);
  if (argc > 7 && std::string(argv[6]) == "solve") {
    suite.solve(std::stoi(argv[7]));
    return 0;
  }
  if (argc > 6 && std::string(argv[6]) == "inflight") {
    suite.inflight();
    return 0;
  }
  if (argc == 6) {
    suite.pursuit();
    suite.inflight();
  }
  if (argc > 6 && std::string(argv[6]) == "pursuit") {
    suite.pursuit();
    return 0;
  }
  if (argc > 6 && std::string(argv[6]) == "duels") {
    suite.duels();
    return 0;
  }
  suite.impacts();
  if (argc > 6 && std::string(argv[6]) == "impacts")
    return 0;
  suite.precision();
  suite.movement();
  suite.hands();
  suite.throws();
  suite.duels();
}
