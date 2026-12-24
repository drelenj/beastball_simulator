#include "cx/core.hpp"
#include "cx/perception.hpp"
#include <iomanip>
#include <sstream>
namespace cx::prism {
// A canonical wire representation, independent of map insertion order.
// The live read cursor belongs to one passer and is never on the wire.
std::string Plan::encode() const {
  std::ostringstream out;
  out.imbue(std::locale::classic());
  out << std::setprecision(std::numeric_limits<double>::max_digits10)
      << "mesh/2 " << std::quoted(name) << ' ' << std::quoted(formation) << ' '
      << std::quoted(receiver) << ' ' << relative << ' ' << int(exit) << ' '
      << jobs.size();
  auto point = [&](Vec v) {
    for (double x : v)
      out << ' ' << x;
  };
  for (auto &[id, job] : jobs) {
    out << ' ' << std::quoted(id) << ' ' << std::quoted(job.responsibility)
        << ' ' << job.route.size();
    for (auto &[at, x] : job.route) {
      out << ' ' << at;
      point(x);
    }
    out << ' ' << job.windows.size();
    for (auto &w : job.windows) {
      out << ' ' << w.opens << ' ' << w.closes;
      point(w.place);
    }
  }
  out << ' ' << reads.size();
  for (auto &r : reads) {
    out << ' ' << std::quoted(r.receiver) << ' ' << r.window << ' ' << r.radius;
    point(r.clear);
  }
  return out.str();
}
std::string Plan::digest() const { return sha256(encode()); }
Plan Plan::decode(std::string_view bytes) {
  std::istringstream in{std::string(bytes)};
  in.imbue(std::locale::classic());
  in.exceptions(std::ios::failbit | std::ios::badbit);
  Plan q;
  Id format;
  int mode;
  size_t n;
  in >> format >> std::quoted(q.name) >> std::quoted(q.formation) >>
      std::quoted(q.receiver) >> q.relative >> mode >> n;
  auto require = [](bool ok) {
    if (!ok)
      throw std::invalid_argument("invalid play");
  };
  require(format == "mesh/2" && mode >= 0 && mode <= int(Exit::Protect));
  q.exit = Exit(mode);
  auto point = [&](Vec &v) {
    for (double &x : v)
      in >> x;
  };
  while (n--) {
    Id key;
    size_t count;
    in >> std::quoted(key);
    require(!q.jobs.contains(key));
    auto &job = q.jobs[key];
    in >> std::quoted(job.responsibility) >> count;
    while (count--) {
      Tick at;
      in >> at;
      require(at >= 0 && !job.route.contains(at));
      point(job.route[at]);
    }
    in >> count;
    while (count--) {
      auto &w = job.windows.emplace_back();
      in >> w.opens >> w.closes;
      point(w.place);
      require(w.closes > w.opens && job.route.at(w.opens) == w.place &&
              (job.windows.size() == 1 ||
               job.windows[job.windows.size() - 2].closes <= w.opens));
    }
  }
  in >> n;
  while (n--) {
    auto &r = q.reads.emplace_back();
    in >> std::quoted(r.receiver) >> r.window >> r.radius;
    point(r.clear);
    require(r.radius > 0 && r.window < q.jobs.at(r.receiver).windows.size());
  }
  require(q.encode() == bytes);
  return q;
}
void Plan::snap(Tick at) {
  if (!relative)
    return;
  for (auto &[id, job] : jobs) {
    std::map<Tick, Vec> installed;
    for (auto &[t, x] : job.route)
      installed.emplace(t + at, x);
    job.route.swap(installed);
    for (auto &w : job.windows) {
      w.opens += at;
      w.closes += at;
    }
  }
  relative = false;
}

Referee::Referee(const Match &m) : rules(m.rules), p(m.standards) {
  cutoff = Tick(rules["cutoff_s"]) * second;
  protect = Tick(p["protected_s"]) * second;
  state.game = Tick(rules["period_s"]) * second;
  state.drive = Tick(rules["drive_s"]) * second;
}
Witness Referee::blank() const {
  Witness w;
  for (Id key : {"period_s", "drive_s", "snap_s", "cutoff_s"})
    w.keys[key] = rules[key];
  for (Id key : {"game_us", "drive_us", "snap_us", "radio", "hurry"})
    w.state[key] = 0;
  w.state["protected_s"] = p["protected_s"];
  return w;
}
void Referee::record(Id type, Id section, Id actor) {
  // Moving a map allocates a fresh sentinel on MSVC. Link the
  // provisioned witness directly into the log on a live stoppage.
  if (terminal.empty())
    log.push_back(blank());
  else
    log.splice(log.end(), terminal);
  auto &w = log.back();
  w.id = std::to_string(log.size() - 1);
  w.actor = std::move(actor);
  w.instant = state.now;
  w.type = std::move(type);
  w.section = std::move(section);
  w.state.at("game_us") = double(state.game);
  w.state.at("drive_us") = double(state.drive);
  w.state.at("snap_us") = double(state.snap);
  w.state.at("radio") = double(state.radio);
  w.state.at("hurry") = double(state.hurry);
}
void Referee::close() {
  for (auto &[team, q] : pending)
    for (auto &t : q)
      record("lost " + t.content.name, "6.6", team);
  pending.clear();
  state.radio = false;
}
void Referee::whistle(Id offence, Id receiver, Id defence, bool fresh,
                      bool toss) {
  close();
  ++revision;
  coaches.clear();
  prior.clear();
  state.phase = toss ? Phase::Toss : Phase::Scrimmage;
  state.snapped = -1;
  state.hurry = false;
  state.radio = !toss;
  state.offence = offence;
  state.receiver = receiver;
  state.defender = defence;
  state.snap = toss ? 0 : Tick(rules["snap_s"]) * second;
  if (fresh)
    state.drive = Tick(rules["drive_s"]) * second;
  record(toss ? "toss" : "whistle", "6.6", offence);
  record(fresh ? "drive reset" : "drive paused", "10.1", offence);
}
bool Referee::send(Id team, Message kind, Plan plan) {
  if (!state.radio)
    return false;
  auto &q = pending[team];
  if (kind == Message::Preload) {
    size_t n = coaches[team].alternatives.size();
    for (auto &t : q)
      n += t.kind == kind;
    if (n >= p["preloads"])
      return false;
  }
  Tick time = Tick(p[kind == Message::Play         ? "play_ms"
                     : kind == Message::Adjustment ? "adjustment_ms"
                                                   : "preload_ms"]) *
              ms;
  q.push_back({(q.empty() ? state.now : q.back().finished) + time, kind, plan});
  record("send " + plan.name, "6.6", team);
  return true;
}
bool Referee::hurry(const Id &id) {
  if (state.phase != Phase::Scrimmage || state.hurry || id.empty() ||
      id != state.receiver)
    return false;
  // A declaration at the same instant as a completion wins the tie.
  for (auto &[team, last] : prior)
    if (last.first == state.now) {
      ++revision;
      coaches[team] = last.second;
      record("discard at hurry", "6.6", team);
    }
  state.hurry = true;
  close();
  record("hurry", "6.6", id);
  return true;
}
bool Referee::release(bool set, bool legal) {
  bool snap = state.phase == Phase::Scrimmage;
  if ((!snap && state.phase != Phase::Toss) || !set || !legal || !state.game ||
      !state.drive)
    return false;
  if (snap && (state.radio || !state.snap)) {
    record("early snap denied", "6.6", state.offence);
    return false;
  }
  close();
  state.phase = Phase::Live;
  state.snapped = state.now;
  ++revision;
  record(snap ? "snap" : "toss released", snap ? "6.6" : "6.5", state.offence);
  record("live clocks", "10.1", state.offence);
  // Provision the next stoppage witness outside the live clock loop.
  terminal.push_back(blank());
  return true;
}
void Referee::timeout(bool start) {
  if (start) {
    if (state.phase == Phase::Timeout)
      return;
    paused = state.phase;
    state.phase = Phase::Timeout;
    state.radio = true;
  } else {
    if (state.phase != Phase::Timeout)
      return;
    state.phase = paused;
    if (paused == Phase::Scrimmage) {
      state.snap = Tick(rules["snap_s"]) * second;
      state.hurry = false;
    } else
      close();
  }
  record(start ? "timeout" : "resume", "10.1", state.offence);
}
void Referee::step() {
  state.now += ms;
  auto run = [&](Tick &time) { time = std::max<Tick>(0, time - ms); };
  if (state.phase == Phase::Live) {
    run(state.game);
    if (!state.offence.empty())
      run(state.drive);
    if (!state.drive) {
      state.phase = Phase::Dead;
      record("drive turnover", "10.1", state.offence);
    }
  } else if (state.phase == Phase::Scrimmage) {

    if (state.snap <= cutoff && state.game > protect) {
      run(state.game);
      if (state.game == protect)
        record("protected stop", "10.1", state.offence);
    }
    run(state.snap);
    if (state.snap == cutoff) {
      close();
      record("cutoff", "6.6", state.offence);
      record(state.game > protect ? "game runs" : "protected", "10.1",
             state.offence);
    }
    if (!state.snap) {
      state.phase = Phase::Dead;
      record(warned.insert(state.offence).second ? "delay warning"
                                                 : "delay minor",
             "6.6", state.offence);
    }
  }
  if (!state.game && state.phase != Phase::Dead) {
    close();
    state.phase = Phase::Dead;
    record("period end", "10.1", state.offence);
  }
  for (auto &[team, q] : pending) {
    if (q.empty() || q.front().finished > state.now)
      continue;
    ++revision;
    auto &message = q.front();
    auto &b = coaches[team];
    auto &c = message.content;
    prior[team] = {state.now, b};
    if (message.kind == Message::Play)
      b.play = c;
    else if (message.kind == Message::Preload)
      b.alternatives[c.name] = c;
    else {
      for (auto &[id, job] : c.jobs)
        b.play.jobs[id] = job;
      if (!c.reads.empty()) {
        b.play.reads = c.reads;
        b.play.exit = c.exit;
      }
      if (!c.receiver.empty())
        b.play.receiver = c.receiver;
      if (!c.formation.empty())
        b.play.formation = c.formation;
    }
    record("delivered " + c.name, "6.6", team);
    q.pop_front();
  }
}
Id designate(std::span<const Candidate> list, bool attack, Id snapper,
             Tick remaining) {
  Id winner;
  double high = -1;
  for (auto &c : list) {
    if (!c.active || c.excluded)
      continue;
    if (attack && (!c.field || c.id == snapper || c.arrival >= remaining))
      continue;
    auto v = attack ? c.playmaking : c.defending;
    if (v > high || (v == high && c.id < winner)) {
      winner = c.id;
      high = v;
    }
  }
  return winner;
}
double audible(double d, const Rules &p) {
  auto portion = d / p["hearing_m"];
  if (portion > 1)
    return 0;
  return 1 - (1 - p["hear_edge"]) * std::max(0., portion - p["hear_full"]) /
                 (1 - p["hear_full"]);
}
void MessageBoard::infer(size_t word, Meaning observed, double instinct,
                         const Rules &p) {
  auto &w = heard.at(word);
  auto &dist = meanings.at({w.team, w.code});
  dist.at(size_t(observed)) +=
      p["evidence_base"] + p["evidence_skill"] * instinct;
}
} // namespace cx::prism
