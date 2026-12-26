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
void Core::Schedule::enqueue(Tick at, size_t i) {
  heap.emplace_back(at, i);
  std::push_heap(heap.begin(), heap.end(), std::greater<Due>{});
}
void Core::Schedule::pop(Tick now) {
  ready.clear();
  while (!heap.empty() && heap.front().first <= now) {
    std::pop_heap(heap.begin(), heap.end(), std::greater<Due>{});
    if (heap.back().first == now)
      ready.push_back(heap.back().second);
    heap.pop_back();
  }
}
Core::Core(const Match &m, int64_t seed)
    : physics(m), streams(seed), scene(m, false), build(m.standards), ref(m) {
  auto n = m.roster.size();
  decisions.data.reserve(n);
  senses.ready.reserve(n);
  choices.ready.reserve(n);
  for (auto &[id, a] : scene.players) {
    auto &mind = minds[id];
    slots.push_back(
        {&mind, &streams.stream("sense", id), &streams.stream("drift", id),
         timing(a->ratings, m.standards), Retention(*a, m.standards),
         Noise(m.standards, 1 - skill(a->ratings, Rating::Clarity)),
         Camera(*a, m.standards)});
    for (auto &f : mind.frames) {
      f.seen.data.reserve(n);
      f.anonymous.reserve(n);
    }
    mind.rays.targets.reserve(n);
    mind.memory.tracks.data.reserve(n);
    mind.memory.radar.reserve(n);
    copies.try_emplace(id);
    mind.next =
        ms * streams.stream("phase", id).choice(Tick(m.standards["sense_ms"]));
    senses.enqueue(mind.next, slots.size() - 1);
    choices.enqueue(mind.decision, slots.size() - 1);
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
    if (!status.on_field || status.excluded)
      continue;
    auto player = std::find_if(m.roster.begin(), m.roster.end(),
                               [&](auto &a) { return a.id == status.id; });
    if (player == m.roster.end())
      throw std::invalid_argument("public roster");
    if (status.team != offence) {
      if (!player->ratings.value[size_t(Rating::Defending)])
        continue;
      defence.push_back({status.id, true, true, false, 0,
                         skill(player->ratings, Rating::Defending), 0});
      continue;
    }
    if (status.id == snapper || status.role == "KPR" ||
        status.role == "keeper" ||
        status.role == "Keeper")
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
      options.push_back({status.id, true, true, false,
                         skill(player->ratings, Rating::Playmaking), 0,
                         arrival});
  }
  auto receiver = designate(options, true, snapper, remaining);
  if (receiver.empty())
    throw std::invalid_argument("no eligible snap receiver");
  ref.whistle(offence, receiver, designate(defence, false, {}, 0), fresh);
}
AthleteView Core::view(const Match &m, const Athlete &a) const {
  publish(m);
  return current_view(a);
}
void Core::publish(const Match &m) const {
  published = m.situation;
  published.clock = ref.state.game;
  published.play_clock = ref.state.drive;
  published.possession = ref.state.offence;
}
AthleteView Core::current_view(const Athlete &a) const {
  auto &mind = minds.at(a.id);
  return {a.team,   {a.body, a.ratings}, mind.memory, mind.profiles.known,
          mind.own, mind.board,          published,   ref.state};
}
bool Core::signal(const Match &m, Utterance u, const GeometryFrame *frame) {
  auto &clock = ref.state;
  Scene scene(m, u.hand && !frame);
  if (u.hand && frame) {
    if (frame->time != clock.now)
      throw std::logic_error("stale geometry");
    scene.borrow(*frame);
  }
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
        (exact_execution ? 0 : streams.stream("hearing/" + u.sender, id).random()) >= audible(d, ref.p))
      continue;
    signs[ref.state.now].emplace_back(id, u);
  }
}
void Core::sync(const Scene &s) {
  if (synced == ref.revision)
    return;
  synced = ref.revision;
  for (auto &[id, a] : s.players) {
    auto it = ref.coaches.find(a->team);
    const auto &plan = it == ref.coaches.end() ? empty : it->second;
    if (!copies.contains(id) || copies.at(id) != plan)
      minds.at(id).own = copies[id] = plan;
    auto &book = minds.at(id).own;
    if (ref.state.snapped >= 0) {
      book.play.snap(ref.state.snapped);
      // A runner gets his schedule, never a private progression or its cursor.
      if (id != book.play.receiver)
        book.play.reads.clear();
    }
  }
}
void Core::dispatch(const Scene &scene, Tick now, const Rules &p) {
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
        word.subject = u.meaning==Meaning::Cover ? u.job.responsibility : u.key;
        word.recipient = u.meaning==Meaning::Cover ? u.key : u.job.responsibility;
        if(u.meaning==Meaning::Pass && !u.job.route.empty()){
          word.meet=u.job.route.begin()->first;
          word.point=u.job.route.begin()->second;
        }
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
}
const Rows<Id> &Core::step(const Match &m, const std::map<Id, Cue> &cues,
                           Id (*choose)(AthleteView),
                           const GeometryFrame *frame) {
  using Clock = StageCost::Clock;
  auto start = profile ? Clock::now() : Clock::time_point{};
  auto split = [&](StageCost::Duration StageCost::*stage) {
    if (profile) {
      auto end = Clock::now();
      profile->*stage += end - start;
      start = end;
    }
  };
  auto now = ref.state.now;
  senses.pop(now);
  choices.pop(now);
  bool capture_due = !senses.ready.empty(),
       decision_due = !choices.ready.empty();
  if (capture_due || decision_due || !messages.empty() || !signs.empty() ||
      synced != ref.revision)
    scene.bind(m);
  sync(scene);
  split(&StageCost::mesh);
  if (capture_due) {
    if (frame) {
      if (frame->time != now)
        throw std::logic_error("stale geometry");
      scene.borrow(*frame);
    } else
      scene.refresh();
    for (size_t i : senses.ready) {
      auto &s = slots[i];
      auto &mind = *s.mind;
      auto &c = s.camera;
      c.eye = scene.volume(i).eye;
      c.axis = direction(scene.roster[i]->body.gaze.angle, 0);
      mind.rays.project(scene, i, c, m.ball.position, s.noise);
      split(&StageCost::occlusion);
      expose(mind.frames[mind.write], m, scene, i, now, cues, *s.sense, c,
             s.noise, mind.rays);
      split(&StageCost::capture);
    }
  }
  scene.shared = nullptr;
  if (!messages.empty() || !signs.empty())
    dispatch(scene, now, m.standards);
  split(&StageCost::mesh);
  // Merge the two due lists so delivery still precedes drift for
  // each athlete, with no full-roster clock scan.
  size_t x = 0, y = 0;
  while (x < senses.ready.size() || y < choices.ready.size()) {
    auto a = x < senses.ready.size() ? senses.ready[x] : slots.size();
    auto b = y < choices.ready.size() ? choices.ready[y] : slots.size();
    auto i = std::min(a, b);
    auto &s = slots[i];
    auto &mind = *s.mind;
    if (a == i) {
      ++x;
      mind.write ^= 1;
      if (mind.pending)
        mind.memory.receive(mind.frames[mind.write], mind.profiles,
                            *scene.roster[i], m.standards, s.retention, build,
                            profile);
      mind.pending = true;
      mind.next += s.timing.sense;
      senses.enqueue(mind.next, i);
    }
    if (b == i) {
      ++y;
      mind.memory.advance(now, ref.state.phase == Phase::Live, physics,
                          s.retention, *s.drift);
    }
  }
  split(&StageCost::memory);
  decisions.clear();
  if (decision_due) {
    publish(m);
    for (size_t i : choices.ready) {
      auto &s = slots[i];
      auto &a = *scene.roster[i];
      decisions[a.id] = choose(current_view(a));
      s.mind->decision += s.timing.cadence;
      choices.enqueue(s.mind->decision, i);
    }
  }
  split(&StageCost::view);
  ref.step();
  sync(scene);
  split(&StageCost::mesh);
  return decisions;
}
} // namespace cx::prism
