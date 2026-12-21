// Each sweep varies one named rating at a time. Other ratings stay at .70.
#define RATE(x)                                                                \
  std::pair { Rating::x, #x }
void Suite::movement() {
  for (Id n : {"sprint", "accelerate", "brake", "cut", "turn", "backpedal",
               "shuffle", "open_hip", "torso", "gaze", "step", "set"}) {
    bool keeper = n == "step" || n == "set";
    sweep(
        keeper ? "keeper" : "locomotion", n,
        {RATE(Speed), RATE(Acceleration), RATE(Deceleration), RATE(Agility),
         RATE(Balance)},
        [&](Athlete a, Limits k) {
          auto &b = a.body;
          if (keeper)
            a.role = "Keeper";
          Command c;
          int ticks = n == "accelerate" ? 250 : 1500;
          double cap = k.top;
          if (n == "backpedal") {
            c.mode = Mode::Back;
            c.torso = c.gaze = b.torso.angle = pi;
            cap *= k.back;
          }
          if (n == "shuffle") {
            c.mode = Mode::Shuffle;
            c.torso = c.gaze = b.torso.angle = pi / 2;
            cap *= k.shuffle;
          }
          if (n == "open_hip") {
            c.gaze = pi;
            c.torso = b.torso.angle = pi - k.gaze_range;
            cap *= 1 - (1 - k.shuffle) * c.torso / (pi / 2);
          }
          if (n == "brake" || n == "set") {
            b.velocity[0] = cap;
            c.drive = -1;
          }
          if (n == "step") {
            c.direction = pi / 2;
            c.mode = Mode::Shuffle;
            b.travel.angle = pi / 2;
            cap *= k.shuffle;
            ticks = 300;
          }
          if (n == "cut" || n == "turn") {
            b.velocity[0] = cap;
            c.direction = pi / 2;
            c.drive = 0;
            ticks = n == "turn" ? 100 : 1500;
          }
          if (n == "torso" || n == "gaze") {
            c.torso = n == "torso" ? pi / 2 : 0;
            c.gaze = pi / 2;
            c.drive = 0;
            ticks = 50;
          }
          int i = 0;
          for (; i < ticks;) {
            if (n == "turn" || n == "cut")
              c.torso = b.travel.angle;
            frame(i, a);
            move(b, k, c);
            ++i;
            if ((c.drive < 0 && !norm(b.velocity)) ||
                (n == "cut" && b.travel.angle >= pi / 2 - 1e-10))
              break;
          }
          frame(i, a, {}, "", true);
          auto v = norm(b.velocity);
          double expected = cap * (1 - std::pow(1 - k.dt * k.drive / cap, i));
          if (n == "brake" || n == "set") {
            row(i * k.dt, std::ceil(cap / (k.dt * k.brake)) * k.dt, int(!v));
          } else if (n == "turn" || n == "cut")
            row(b.travel.angle, std::min(pi / 2, i * k.dt * k.side / cap),
                b.travel.angle > 0);
          else if (n == "torso" || n == "gaze")
            row(n == "torso" ? b.torso.angle : b.gaze.angle,
                std::min(pi / 2, (n == "torso" ? k.torso : k.gaze) * i * k.dt));
          else
            row(v, expected,
                v > 0 && (n != "open_hip" ||
                          std::abs(std::abs(b.gaze.angle) - pi) < 1e-8));
        });
  }
  CSV anchor(out / "motion.csv",
             "body,t90,x90,stop_s,stop_m,radius,cut_s,fifty_s,lead_m,pass_m");
  for (int j = 0; j < 3; j++) {
    auto a = bodies[j];
    auto &b = a.body;
    for (auto &x : a.ratings.value)
      x = 1;
    Limits k(a.ratings, l.p);
    auto fast = b, slow = b;
    int i = 0;
    while (b.velocity[0] < .9 * k.top && i < 3000) {
      move(b, k, {});
      i++;
    }
    auto t = i * k.dt, x = b.position[0] - 32;
    b = fast;
    b.velocity[0] = k.top;
    Command cmd;
    cmd.drive = -1;
    i = 0;
    while (b.velocity[0] > 0 && i < 2000) {
      move(b, k, cmd);
      i++;
    }
    double stop = i * k.dt, dist = b.position[0] - 32;
    b = fast;
    b.velocity[0] = k.top;
    cmd.direction = pi / 2;
    cmd.drive = 0;
    i = 0;
    while (b.travel.angle < pi / 2 - 1e-10 && i < 2000) {
      cmd.torso = b.travel.angle;
      move(b, k, cmd);
      i++;
    }
    auto med = bodies[j];
    Limits mid(med.ratings, l.p);
    int msec = 0;
    while (med.body.position[0] < 82 && msec < 5000) {
      move(med.body, mid, {});
      msec++;
    }
    auto kf = k, ks = k;
    kf.drive *= .6;
    ks.top *= .6;
    double lead = 0;
    for (int q = 0; q < 3000; q++) {
      move(fast, kf, {});
      move(slow, ks, {});
      lead = std::max(lead, slow.position[0] - fast.position[0]);
      if (fast.position[0] > slow.position[0])
        break;
    }
    anchor.row(j, t, x, stop, dist, k.top * k.top / k.side, i * k.dt,
               msec * k.dt, lead, fast.position[0] - 32);
  }
  for (Id n : {"standing_jump", "running_jump", "lunge", "dive", "landing",
               "get_up", "keeper_jump", "keeper_dive"}) {
    sweep(n.starts_with("keeper") ? "keeper" : "airborne", n,
          {RATE(Jump), RATE(Balance), RATE(Speed)}, [&](Athlete a, Limits k) {
            Player p{a};
            if (n.starts_with("keeper"))
              p.a.role = "Keeper";
            auto &b = p.a.body;
            Command c;
            c.drive = 0;
            if (n == "lunge") {
              Motor step;
              step.planted = 0;
              step.step_distance = step_length(a, l);
              step.step_direction = {1, 0, 0};
              for (int i = 0; i < 200; i++) {
                frame(i, p.a);
                step.stride(p, i * ms, l, k, c);
              }
              row(b.position[0] - 32,
                  b.height * l.p["hip"] * (.6 + .4 * k.balance),
                  !b.prone && b.position[0] > 32);
              return;
            }
            bool diving = n.find("dive") != Id::npos || n == "get_up";
            if (diving)
              dive(b, k, 0, k.dive_share * std::sqrt(2 * k.leap * k.gravity));
            else
              c.jump = true;
            if (n == "running_jump")
              b.velocity[0] = k.top;
            int land = -1, rise = -1;
            double peak = 0, flight = 0;
            for (int i = 0; i < 2000; i++) {
              frame(i, p.a);
              move(b, k, c);
              c.jump = false;
              peak = std::max(peak, b.position[2]);
              if (b.prone && land < 0) {
                land = i;
                flight = b.position[0] - 32;
              }
              if ((land >= 0 && !b.prone) ||
                  (!diving && b.jump == Jump::Landing)) {
                rise = i;
                break;
              }
            }
            frame(rise + 1, p.a, {}, "", true);
            if (n == "get_up")
              row((rise - land) * k.dt, .38, land >= 0 && rise > land);
            else if (diving)
              row(flight,
                  k.dive_share * std::sqrt(2 * k.leap * k.gravity) *
                      std::sqrt(
                          2 *
                          (b.com_height - b.parts[size_t(Part::Torso)].radius) /
                          k.gravity),
                  land >= 0);
            else if (n == "landing")
              row((rise + 1) * k.dt,
                  std::ceil(2 * std::sqrt(2 * k.leap / k.gravity) / k.dt) *
                      k.dt,
                  rise > 0 && b.position[2] == 0);
            else
              row(peak, k.leap, rise > 0 && peak > 0);
          });
  }
}
struct Moments {
  double s{}, q{};
  int n{};
  void add(double x) {
    s += x;
    q += x * x;
    n++;
  }
  double mean() const { return s / n; }
  double sd() const { return std::sqrt(std::max(0., q / n - mean() * mean())); }
};
#include "ball.hpp"
#include "contact.hpp"
#include "noise.hpp"
