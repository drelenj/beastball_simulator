#pragma once
#include "../../src/menu.hpp"
#include "fixture.hpp"

namespace labs6 {
// Counterfactual quote outside the decision. The lead asks for a price
// even if a different coarse winner caused a different refinement.
// Replay the exact (rounded back to launch angles) standing P1 command.
// Report a common-menu reconstruction error beside the native quote.
inline void quote(const League &l, const prism::AthleteView &view,
                  const Facts &f, const Predictor &prior, int seed,
                  const Option &winner, std::istream &input, CSV &output) {
  std::string line;
  if (seed == 100000)
    std::getline(input, line);
  std::getline(input, line);
  std::replace(line.begin(), line.end(), ',', ' ');
  std::istringstream row(line);
  int id, chosen, arc, style, mode;
  Option old{};
  auto &q = old.request;
  row >> id >> chosen >> arc >> style >> mode >> q.speed >> q.elevation >>
      q.azimuth >> q.spin_rate >> q.spin_axis[0] >> q.spin_axis[1] >>
      q.spin_axis[2] >> old.delay >> old.flight >> old.target[0] >>
      old.target[1] >> old.target[2];
  check(row && id == seed && chosen == 1, "P1 quote bank");
  old.arc = Arc(arc);
  q.style = Style(style);
  q.mode = ThrowMode(mode);
  old.partner = winner.partner;
  old.family = Family::Pass;
  Workspace scratch(l);
  Search s(l, view, f, prior, scratch);
  check(s.people.size() == 1 && s.people[0].id == winner.partner &&
            norm(s.a.body.velocity) == 0,
        "P1 quote scene");
  auto price = [&](Option o) {
    o.score = {};
    auto d = Throwing{l.p}.launch(s.a, o.request);
    auto t = o.flight + o.delay + secs(d.load + d.action + d.plant + d.brake);
    std::vector<Impact> impacts;
    auto end = l.table.advance(d.ball(), o.flight, &impacts);
    Proposal plan{o.variant,
                  o.arc,
                  o.request,
                  o.flight,
                  norm(sub(end.p, o.target)),
                  t,
                  end,
                  d,
                  impacts.empty() ? Impact{} : impacts[0],
                  o.target,
                  o.delay};
    s.prepare(o.target);
    s.batch(&plan, 1);
    s.deliver(scratch.passages.front(), o, d, end, t, plan.error, o.target,
              &s.people[0], impacts);
    // The fixture has no opponents. With near=0 the production
    // loose-ball branch prices the whole drop mass as own recovery.
    auto loose = o.score.mass[size_t(Result::Drop)] *
                 l.at(end.p, f.attack, s.count, s.clock - t, Phase::Live,
                      Side::Loose, 1.);
    return std::pair{o.score, loose};
  };
  auto [chosen_price, chosen_loose] = price(winner);
  auto [k, k_loose] = price(old);
  output.row(seed, winner.score.value, chosen_price.value, k.value,
             k.mass[size_t(Result::Catch)] + k.mass[size_t(Result::Immediate)],
             k.mass[size_t(Result::Drop)], k_loose, chosen_loose);
}
} // namespace labs6
