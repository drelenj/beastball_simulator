#include "lab.hpp"
namespace lab {
namespace {
// Ideal lateral position and two-hand tracking at the plane. No cognitive
// advantage for any rating or position. The threat is sighted at release.
std::optional<Touch> meet(const Match &m, const Flight &f, Athlete &keeper,
                          State shot, Vec target) {
  Handling h{m.standards};
  auto &b = keeper.body;
  b.position = {target[0], target[1], 0};
  b.torso.angle = std::numbers::pi;
  Attempt intent{Action::Catch, Hold::Two, 0, true, false};
  for (Tick at = 0; shot.p[0] <= target[0]; at += ms) {
    intent.target = shot.p;
    if (auto hit = h.contact(keeper, intent, shot, at, f.material)) {
      // The two palms present the plane bisecting the two contact normals.
      auto arms = h.arms(b, intent);
      Vec centre{};
      for (auto hand : arms)
        centre = add(centre, scale(add(hand.tip, hand.wrist), .25));
      auto delta = sub(shot.p, centre);
      if (norm(delta) > 1e-10)
        hit->normal = unit(delta);
      return hit;
    }
    shot = f.free(shot, f.dt);
  }
  return {};
}
bool crosses(const Match &m, const Flight &f, State shot) {
  if (shot.v[0] <= 0)
    return false;
  while (shot.v[0] > 0 && shot.p[0] < m.field.length) {
    auto after = f.advance(shot, f.dt);
    if (after.p[0] >= m.field.length) {
      double t = (m.field.length - shot.p[0]) / (after.p[0] - shot.p[0]);
      shot = f.advance(shot, f.dt * t);
      break;
    }
    shot = after;
  }
  return shot.p[0] + 1e-6 >= m.field.length &&
         goal(m.field, shot.p[1], shot.p[2], f.material.diameter / 2);
}
} // namespace
void saves(const Match &m, const std::filesystem::path &out) {
  auto &p = m.standards;
  auto a = prototype(m);
  a.ratings.set(Rating::ThrowPower, 1);
  auto k = prototype(m, "B");
  k.role = "keeper";
  // Median 0.5-K10 workbook dimensions (all 58 KPR rows).
  k.body.standing_reach = 3.918;
  k.body.arm_span = 3.3015;
  build_body(k.body, p);
  Flight f(m);
  Throwing model{p};
  Handling hands{p};
  CSV map(out / "saves.csv",
          "distance,share,lateral,height,goalkeeping,catching,reachable,elev_"
          "deg,contact_ms,ready,speed_at_hand,p_secure,p_live_save,p_goal");
  constexpr int trials = 256;
  for (int d = 5; d <= 45; d += 5)
    for (double share : {.6, .7, .8, .9, 1.})
      for (double y : {-2.5, -2., -1., 0., 1., 2., 2.5})
        for (double z : {.25, 1., 1.5, 2., 2.5, 2.8}) {
          Vec target = {m.field.length, m.field.width / 2 + y, z};
          if (!goal(m.field, target[1], z, f.material.diameter / 2))
            continue;
          auto origin = model.release_arm(a.body, Style::Over, false).tip;
          origin[0] = m.field.length - d;
          origin[1] = m.field.width / 2;
          auto request =
              aim(f, p, origin, target, share * model.cap(a, Style::Over));
          std::optional<Touch> touch;
          int live = 0;
          if (request) {
            auto s = State{origin, model.launch(a, *request).world};
            auto through = f.plane(s, m.field.length);
            check(through && norm(sub(through->p, target)) < 1e-5,
                  "placed shot");
            touch = meet(m, f, k, s, target);
            if (touch) {
              auto failed = *touch;
              failed.chance = 0;
              Cycle bank(1712);
              for (int i = 0; i < trials; ++i) {
                auto out = resolve(std::span(&failed, 1), f.material, p, bank);
                if (!crosses(m, f, out.ball))
                  ++live;
              }
            }
          }
          for (auto g : ratings)
            for (auto c : ratings) {
              k.ratings.set(Rating::Catching, c);
              k.ratings.set(Rating::Goalkeeping, g);
              if (!request) {
                map.row(d, share, y, z, g, c, 0, "", "", "", "", "", "", "");
                continue;
              }
              if (!touch) {
                map.row(d, share, y, z, g, c, 1, request->elevation / deg, "",
                        0, "", 0, 0, 1);
                continue;
              }
              auto speed = norm(sub(touch->ball.v, touch->velocity));
              bool ready = touch->at >= std::llround(p["set_s"] * second);
              auto secure = hands.probability(
                  speed, hands.capacity(k, Hold::Two, ready, false));
              auto loose = (1 - secure) * live / trials;
              map.row(d, share, y, z, g, c, 1, request->elevation / deg,
                      touch->at / ms, ready, speed, secure, loose,
                      1 - secure - loose);
            }
        }
}
} // namespace lab
