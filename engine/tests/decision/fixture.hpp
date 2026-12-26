#pragma once
#include "../contact/lab.hpp"
#include "cx/core.hpp"
#include "cx/decision.hpp"
#include <numeric>
namespace labs6 {
using namespace cx;
using namespace cx::air;
using namespace cx::decision;
using Agent = cx::decision::Policy;
using contact::tests::athlete;
using lab::check;
using lab::CSV;
using Path = std::filesystem::path;
inline bool equal(const Option &a, const Option &b) {
  return a.lane == b.lane && a.closing == b.closing && a.bend == b.bend && a.motion_gap == b.motion_gap && a.mark == b.mark &&
         a.route_known == b.route_known && a.scheduled == b.scheduled &&
         a.receipt == b.receipt && a.opportunity == b.opportunity &&
         a.route_seconds == b.route_seconds && a.retained == b.retained &&
         a.rendezvous == b.rendezvous && a.reception == b.reception &&
         a.arrival_velocity == b.arrival_velocity &&
         a.intercept == b.intercept && a.intercept_s == b.intercept_s &&
         a.stoop == b.stoop && a.then == b.then && a.lunge == b.lunge &&
         a.recovery_cost == b.recovery_cost && a.foul_cost == b.foul_cost &&
         a.fall_cost == b.fall_cost && a.set_delay == b.set_delay &&
         a.collision_cost == b.collision_cost && a.drag == b.drag &&
         a.height == b.height && a.takeoff == b.takeoff && a.jump == b.jump &&
         a.dive == b.dive && a.drive == b.drive && a.contest == b.contest &&
         a.hands == b.hands && a.same_plan(b) && a.target == b.target &&
         a.play == b.play && a.meaning == b.meaning && a.planned == b.planned &&
         a.owner == b.owner && a.effort == b.effort && a.heading == b.heading &&
         a.delay == b.delay && a.flight == b.flight &&
         a.perceived == b.perceived && a.change == b.change &&
         a.uncovered == b.uncovered && a.score.value == b.score.value &&
         a.score.loose_ep == b.score.loose_ep && a.score.mass == b.score.mass &&
         a.request.left == b.request.left &&
         a.request.speed == b.request.speed &&
         a.request.elevation == b.request.elevation &&
         a.request.azimuth == b.request.azimuth &&
         a.request.spin_axis == b.request.spin_axis &&
         a.request.spin_rate == b.request.spin_rate;
}
inline size_t checks{};
inline const League *oracle{};
inline std::unique_ptr<CSV> pairs;
inline Id lab_id;
inline void paired(const Menu &fast, const Menu &ref, int seed, Tick time,
                   const Id &who) {
  const auto &candidate = fast.choice;
  const auto &best = ref.choice;
  bool active = !ref.actions.empty();
  bool same = active ? (!fast.actions.empty() && candidate.same_plan(best))
                     : fast.actions.empty() && fast.gaze == ref.gaze;
  auto it = std::find_if(ref.actions.begin(), ref.actions.end(),
                         [&](auto &x) { return x.same_plan(candidate); });
  bool missing = active && it == ref.actions.end();
  // Compare like for like, under reference pricing. Fail closed when
  // the selected option cannot be found in the reference menu.
  double gap = missing  ? std::numeric_limits<double>::max()
               : active ? best.score.value - it->score.value
                        : 0;
  pairs->row(lab_id, seed, time, who, active, same, missing, gap,
             int(best.family), int(candidate.family), ref.actions.size(),
             fast.actions.size(), fast.trials);
}

// D2 runs outside the timing window. Pin exact field bits in evaluation
// order, including options which never win and refinements of those options.
struct MenuWitness {
  std::string bytes;
  size_t menus{}, actions{}, signals{};
  void put(uint64_t word) {
    for (int i = 0; i < 8; i++) {
      bytes.push_back(char(word & 255));
      word >>= 8;
    }
  }
  void real(double x) { put(std::bit_cast<uint64_t>(x)); }
  void text(std::string_view s) {
    put(s.size());
    bytes.append(s);
  }
  void option(const Option &o) {
    if (o.family > Family::Signal) {
      real(o.height);
      real(o.takeoff);
      put(o.drag);
      put(o.jump);
      put(o.dive);
      if (o.contest != Action::Leave)
        put(o.set_delay);
      if (o.dive) {
        real(o.recovery_cost);
        real(o.fall_cost);
        real(o.foul_cost);
      }
      put(o.drive);
      put(size_t(o.contest));
      put(size_t(o.hands));
    }
    put(size_t(o.family));
    put(o.variant);
    text(o.partner);
    text(o.play);
    put(size_t(o.owner));
    put(size_t(o.pose));
    put(size_t(o.move));
    put(size_t(o.hand));
    put(size_t(o.arc));
    put(size_t(o.kind));
    put(size_t(o.meaning));
    put(o.controlled);
    put(o.planned);
    put(o.lunge);
    put(size_t(o.then.family));
    for (auto x : o.then.target)
      real(x);
    real(o.then.value);
    real(o.then.error);
    put(size_t(o.request.style));
    put(size_t(o.request.mode));
    put(o.request.left);
    for (auto x : o.target)
      real(x);
    for (auto x : o.request.spin_axis)
      real(x);
    for (auto x : o.score.mass)
      real(x);
    for (auto x : {o.request.spin_rate, o.request.speed, o.request.azimuth,
                   o.request.elevation, o.heading, o.effort, o.delay, o.flight,
                   o.score.value, o.perceived, o.change})
      real(x);
  }
  void record(const Menu &m) {
    menus++;
    actions += m.actions.size();
    signals += m.signals.size();
    put(m.actions.size());
    put(m.signals.size());
    put(m.selected);
    put(m.trials);
    put(m.refined);
    put(m.bounded);
    put(m.unsearched);
    text(m.gaze);
    real(m.gaze_angle);
    for (const auto &o : m.actions)
      option(o);
    for (const auto &o : m.signals)
      option(o);
    if (bytes.size() > 1024 * 1024)
      bytes = sha256(bytes);
  }
};
inline MenuWitness witness;
inline void boundary(const Menu &a, const Menu &b) {
  for (auto &o : a.actions)
    if (!std::isfinite(o.score.value)) {
      std::cerr << "bad " << int(o.family) << " " << o.partner << " score "
                << o.score.value << "\n";
      throw std::runtime_error("nan");
    }
  check(a.read == b.read, "D2 private progression");
  check(a.spell == b.spell, "D2 carry forecast");
  if (a.send && b.send)
    check(a.send->sender == b.send->sender && a.send->code == b.send->code &&
              a.send->hand == b.send->hand && a.send->key == b.send->key &&
              a.send->meaning == b.send->meaning && *a.send == *b.send,
          "D2 message");
  check(a.trials == b.trials && a.refined == b.refined &&
            a.bounded == b.bounded && a.unsearched == b.unsearched &&
            std::equal(a.failures.begin(), a.failures.end(), b.failures.begin(),
                       b.failures.end(),
                       [](auto &x, auto &y) {
                         return x.receiver == y.receiver && x.arc == y.arc &&
                                x.reason == y.reason && x.at == y.at;
                       }),
        "D2 search");
  check(a.gaze == b.gaze && a.gaze_angle == b.gaze_angle &&
            a.hurry == b.hurry && a.selected == b.selected &&
            a.finish == b.finish && a.send.has_value() == b.send.has_value() &&
            std::equal(a.actions.begin(), a.actions.end(), b.actions.begin(),
                       b.actions.end(), equal) &&
            std::equal(a.signals.begin(), a.signals.end(), b.signals.begin(),
                       b.signals.end(), equal),
        "D2 hidden state");
  for (auto &o : a.actions)
    check(std::isfinite(o.perceived) &&
              std::abs(std::accumulate(o.score.mass.begin(), o.score.mass.end(),
                                       0.) -
                       1) < 1e-8,
          "outcomes");
  witness.record(a);
  ++checks;
}
void probes(Match, const League &, const Path &);
void drives(Match, const League &, const Path &);
} // namespace labs6
