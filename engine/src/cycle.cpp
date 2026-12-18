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
void Cycle::step(Match &m, Sense observe, Policy decide,
                 const std::vector<Id> &hits) {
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
    if (now >= a->body.thaw)
      move(a->body, Limits(a->ratings, m.standards), clocks.at(id).active);
  now += ms;
  // Contact phase has no solver yet. Inputs are already validated hit facts for
  // §9.3.
  std::set<Id> resolved(hits.begin(), hits.end());
  auto first_witness = witnesses.size();
  for (const Id &id : resolved) {
    auto &body = order.at(id)->body;
    auto previous = body.immune_until;
    if (now < previous)
      continue;
    auto times = freeze(m.rules, now);
    body.thaw = times[0];
    body.immune_until = times[1];
    witnesses.push_back({"freeze/" + id + "/" + std::to_string(now),
                         id,
                         now,
                         "freeze",
                         "9.3",
                         {{"freeze_s", m.rules["freeze_s"]},
                          {"immunity_s", m.rules["immunity_s"]}},
                         {{"previous_immunity_us", double(previous)},
                          {"hit_us", double(now)},
                          {"thaw_us", double(body.thaw)},
                          {"immune_until_us", double(body.immune_until)}}});
    pending.push_back({now, id, "freeze"});
  }
  for (auto i = first_witness; i < witnesses.size(); ++i)
    m.situation.rule_events.push_back(witnesses[i].id);
  events.insert(events.end(), pending.begin(), pending.end());
}
} // namespace cx
