#pragma once
#include "contact.hpp"
namespace cx::contact {
struct Deflection {
  size_t player;
  Site site;
  Vec centre, normal, impulse;
  double fraction;
  bool hand{}; // Distinguish solid hand from the shared Forearm site.
  // Use the same last-offensive-touch witness as the hand contest.
  void credit(air::Credit &score, const Arena &arena, Tick now) const {
    const auto &a = arena.players.at(player).a;
    air::Touch t{};
    t.id = a.id;
    t.team = a.team;
    t.at = now;
    t.ball.p = centre;
    score.touch(t);
  }
};
// One flight's release clearance. Advance once after each free step, after
// offering all capture windows. Previous and current are ball centres.
// A receiver's working palms are the catch sensors. When their
// outer capsule first overlaps an incoming ball, allow it to enter
// the common capture volume. A miss stays a solid hand contact.
struct Pocket {
  bool left{}, right{};
  static Pocket approach(const air::Handling &, const Athlete &,
                         const air::Attempt &, const Ball &, Tick);
};
struct Solid {
  double e, mu;
  Id source;
  bool left{};
  explicit Solid(const Rules &p) : e(p["ball_body_e"]), mu(p["ball_body_mu"]) {}
  void release(Id id, bool arm) {
    source = std::move(id);
    left = arm;
  }
  std::optional<Deflection> resolve(Arena &, Vec previous, const air::Window &,
                                    bool hand_event = false,
                                    std::span<const Pocket> = {});
};
} // namespace cx::contact
