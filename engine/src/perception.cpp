#include "cx/perception.hpp"
#include <numeric>
namespace cx::prism {
using namespace air;
Motion AthleteView::predict(const Id &id, Tick at, const Rules &p) const {
  auto &k = others.at(id);
  auto job = own.play.jobs.find(id);
  return forecast(memory.tracks.at(id), at, k,
                  skill(self.ratings, Rating::Anticipation), p,
                  job == own.play.jobs.end() ? nullptr : &job->second);
}
Id stub(AthleteView v) {
  Id best;
  double high = -1;
  for (auto &[id, m] : v.memory.tracks) {
    auto &k = v.others.at(id);
    if (k.team != v.team)
      continue;
    auto val = k.traits[size_t(Catch)].mean;
    if (val > high) {
      best = id;
      high = val;
    }
  }
  return best;
}
Core::Core(const Match &m, int64_t seed) : physics(m), streams(seed), ref(m) {
  Scene scene(m);
  for (auto &[id, a] : scene.players) {
    auto &mind = minds[id];
    mind.next =
        ms * streams.stream("phase", id).choice(Tick(m.standards["sense_ms"]));
    for (auto &[other, b] : scene.players)
      if (other != id) {
        mind.profiles.start(*a, *b, m.standards,
                            streams.stream("practice/" + other, id));
      }
  }
}
void Core::scrimmage(const Match &m, Id offence, Id snapper, Vec receiver_spot,
                     bool fresh, Id chosen) {
  // Roster assignment happens outside cognition. Only the official designations
  // are public, never the rank, eligibility scores or exact time estimates.
  std::vector<Candidate> options, defence;
  Tick remaining = Tick(m.rules["snap_s"]) * second;
  for (auto &status : m.situation.personnel) {
    if (!status.on_field || status.frozen || status.excluded)
      continue;
    auto player = std::find_if(m.roster.begin(), m.roster.end(),
                               [&](auto &a) { return a.id == status.id; });
    if (player == m.roster.end())
      throw std::invalid_argument("public roster");
    if (status.team != offence) {
      if (!player->ratings.value[size_t(Rating::Defending)])
        continue;
      defence.push_back({status.id, true, true, false, false, 0,
                         skill(player->ratings, Rating::Defending), 0});
      continue;
    }
    if (status.id == snapper || status.role == "KPR" || status.role == "ARC" ||
        status.role == "keeper" || status.role == "archer" ||
        status.role == "Keeper" || status.role == "Archer")
      continue;
    auto b = player->body;
    auto delta = sub(receiver_spot, b.position);
    double distance = norm(delta);
    // Formation ETA from the universal sprint law, starting set and facing
    // the spot. Formation contact and route choice are outside this fixture.
    b.position = {};
    b.velocity = {};
    b.travel = {};
    b.torso = {};
    Tick arrival = 0;
    Limits limits(player->ratings, m.standards);
    while (arrival < remaining && b.position[0] < distance) {
      move(b, limits, {});
      arrival += ms;
    }
    if (chosen.empty() || chosen == status.id)
      options.push_back({status.id, true, true, false, false,
                         skill(player->ratings, Rating::Playmaking), 0,
                         arrival});
  }
  auto receiver = designate(options, true, snapper, remaining);
  if (receiver.empty())
    throw std::invalid_argument("no eligible snap receiver");
  ref.whistle(offence, receiver, designate(defence, false, {}, 0), fresh);
}
AthleteView Core::view(const Match &m, const Athlete &a) const {
  auto &mind = minds.at(a.id);
  auto published = m.situation;
  published.clock = ref.state.game;
  published.play_clock = ref.state.drive;
  published.possession = ref.state.offence;
  return {
      a.team,   {a.body, a.ratings}, mind.memory,          mind.profiles.known,
      mind.own, mind.board,          std::move(published), ref.state};
}
bool Core::signal(const Match &m, Utterance u) {
  auto &clock = ref.state;
  Scene scene(m);
  if (!scene.players.contains(u.sender))
    return false;
  bool attack = scene.players.at(u.sender)->team == clock.offence;
  if (u.meaning == Meaning::SwitchPlay || u.meaning == Meaning::ChangeJob ||
      u.meaning == Meaning::Cover) {
    if (u.sender != (attack ? clock.receiver : clock.defender))
      return false;
    if ((u.meaning == Meaning::Cover) == attack)
      return false;
    if (u.meaning == Meaning::SwitchPlay &&
        !minds.at(u.sender).own.alternatives.contains(u.key))
      return false;
  }
  if (u.hand) {
    for (auto &[id, a] : scene.players)
      if (id == u.sender ||
          scene.visible(Camera(*a, m.standards), id, u.sender) & Upper)
        signs[clock.now +
              (id == u.sender ? 0 : timing(a->ratings, m.standards).sense)]
            .emplace_back(id, u);
  } else
    messages[clock.now + Tick(m.standards["say_ms"]) * ms].push_back(u);
  return true;
}
void Core::broadcast(const Scene &s, const Utterance &u) {
  auto &from = *s.players.at(u.sender);
  for (auto &[id, a] : s.players) {
    double d = norm(sub(a->body.position, from.body.position));
    if (id != u.sender &&
        streams.stream("hearing/" + u.sender, id).random() >= audible(d, ref.p))
      continue;
    signs[ref.state.now].emplace_back(id, u);
  }
}
void Core::sync(const Scene &s) {
  for (auto &[id, a] : s.players) {
    auto &plan = ref.coaches[a->team];
    if (!copies.contains(id) || copies.at(id) != plan)
      minds.at(id).own = copies[id] = plan;
  }
}
std::map<Id, Id> Core::step(const Match &m, const std::map<Id, Cue> &cues,
                            Id (*choose)(AthleteView)) {
  Tick now = ref.state.now;
  bool capture_due =
      std::any_of(minds.begin(), minds.end(),
                  [&](const auto &pair) { return pair.second.next == now; });
  Scene scene(m, capture_due);
  auto &p = m.standards;
  sync(scene);
  for (auto &[id, a] : scene.players) {
    auto &mind = minds.at(id);
    if (mind.next == now) {
      mind.frames.push_back(
          capture(m, scene, *a, now, cues, streams.stream("sense", id)));
      mind.next += timing(a->ratings, p).sense;
    }
  }
  if (auto events = messages.extract(now); events)
    for (auto &u : events.mapped())
      broadcast(scene, u);
  if (auto events = signs.extract(now); events)
    for (auto &[id, u] : events.mapped()) {
      auto &mind = minds.at(id);
      auto &team = scene.players.at(u.sender)->team;
      Word word{team, u.sender, u.code, now, {}};
      if (team == scene.players.at(id)->team) {
        word.probability[size_t(u.meaning)] = 1;
        auto &own = mind.own;
        if (u.meaning == Meaning::SwitchPlay &&
            own.alternatives.contains(u.key))
          own.play = own.alternatives.at(u.key);
        if (u.meaning == Meaning::ChangeJob || u.meaning == Meaning::Cover)
          own.play.jobs[u.key] = u.job;
      } else {
        auto [it, fresh] = mind.board.meanings.try_emplace({team, u.code});
        if (fresh)
          it->second.fill(p["signal_prior"]);
        auto &counts = it->second;
        double total = std::accumulate(counts.begin(), counts.end(), 0.);
        for (size_t i = 0; i < counts.size(); ++i)
          word.probability[i] = counts[i] / total;
      }
      mind.board.heard.push_back(word);
    }
  for (auto &[id, a] : scene.players) {
    auto &mind = minds.at(id);
    if (!mind.frames.empty() &&
        mind.frames.front().at + timing(a->ratings, p).sense == now) {
      mind.memory.receive(mind.frames.front(), mind.profiles, *a, p);
      mind.frames.pop_front();
    }
    // Random walk and propagation advance lazily to the decision instant.
    if (mind.decision == now)
      mind.memory.advance(now, ref.state.phase == Phase::Live, physics, *a, p,
                          streams.stream("drift", id));
  }
  std::map<Id, Id> decisions;
  for (auto &[id, a] : scene.players) {
    auto &mind = minds.at(id);
    if (mind.decision == now) {
      decisions[id] = choose(view(m, *a));
      mind.decision += timing(a->ratings, p).cadence;
    }
  }
  ref.step();
  sync(scene);
  return decisions;
}
} // namespace cx::prism
