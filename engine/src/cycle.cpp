#include "cx/motion.hpp"
namespace cx {
void Cycle::claim(const Id &id) {
  if (id.empty() || !identities.insert(id).second)
    throw std::invalid_argument("reused id");
}
Random &Cycle::stream(const Id &system, const Id &id) {
  auto it = bank.find({system, id});
  if (it != bank.end())
    return it->second;
  return bank
      .try_emplace({system, id}, "cx/2/" + std::to_string(seed) + "/" +
                                     std::to_string(system.size()) + "/" +
                                     system + id)
      .first->second;
}
void Cycle::step(Match &m, Sense observe, Policy decide) {
  double dt = m.standards["tick_us"];
  if (dt != ms)
    throw std::invalid_argument("clock grid");
  std::map<Id, Athlete *> order;
  for (auto &a : m.roster) {
    if (!a.id.starts_with(a.team + ":") || a.id.size() == a.team.size() + 1 ||
        !order.emplace(a.id, &a).second)
      throw std::invalid_argument("identity");
    if (!clocks.contains(a.id)) {
      claim(a.id);
      clocks.try_emplace(a.id);
    }
  }
  if (order.size() != clocks.size())
    throw std::invalid_argument("removal from stable roster");
  std::vector<Event> pending;
  // Capture callbacks see exactly one immutable match frame.
  for (auto &[id, a] : order) {
    auto &clock = clocks.at(id);
    if (now == clock.capture) {
      clock.capture += timing(a->ratings, m.standards).sense;
      auto captured = observe(m, id, now, stream("sense", id));
      captured.ball.delivered = clock.capture;
      clock.observations.emplace(clock.capture, std::move(captured));
      pending.push_back({now, id, "capture"});
    }
  }
  for (auto &[id, a] : order) {
    auto &q = clocks.at(id).observations;
    if (auto entry = q.extract(now); entry) {
      a->perceived = std::move(entry.mapped());
      pending.push_back({now, id, "delivery"});
    }
  }
  for (auto &[id, a] : order) {
    auto &clock = clocks.at(id);
    if (now == clock.decision) {
      auto t = timing(a->ratings, m.standards);
      clock.decision += t.cadence;
      clock.requests.emplace(now + t.reaction,
                             decide({a->body, a->ratings}, a->perceived,
                                    m.situation, stream("policy", id)));
      pending.push_back({now, id, "decision"});
    }
  }
  for (auto &[id, a] : order) {
    auto &clock = clocks.at(id);
    if (auto entry = clock.requests.extract(now); entry) {
      clock.active = entry.mapped();
      pending.push_back({now, id, "motor"});
    }
  }
  // Independent motion reads only its own start body and committed command.
  for (auto &[id, a] : order)
      move(a->body, Limits(a->ratings, m.standards), clocks.at(id).active);
  now += ms;
  events.insert(events.end(), pending.begin(), pending.end());
}
} // namespace cx
