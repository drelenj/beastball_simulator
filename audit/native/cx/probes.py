"""Read-only C0 probes. Frame truth is kept outside Native."""

from collections import Counter, defaultdict
from math import hypot, dist
from statistics import quantiles
from .reference import F, driver, check, dump


def summary(xs):
    if not xs:
        return [0]
    q = quantiles(xs * 2 if len(xs) == 1 else xs, n=10, method="inclusive")
    return [len(xs), *[round(q[i], 4) for i in (0, 4, 8)]]


def measure():
    d = driver(F, 1)
    p = d.port
    s, e = p.m.s, p.m.e
    emit, capture, view = e.emit, p.capture, p.view
    shots, hits = {}, []
    truth, seen, used = {}, {}, {}
    errors = defaultdict(Counter)
    motion = defaultdict(list)
    prev = {}
    turns = []
    windows = {}
    stops = {}

    def window(key, t, v, path, a):
        when, bucket, base = windows.get(key, (t, None, path))
        if t >= when:
            if bucket is not None:
                motion[key[1] + " " + bucket].append(path - base)
            windows[key] = (
                t
                + (
                    p.config.latency_ms
                    if key[1] == "latency"
                    else p.decision_interval_ms(a.id)
                ),
                str(5 * int(v // 5)),
                path,
            )

    path_total = Counter()

    def frame(now, observers=None):
        capture(now, observers)
        for pid in observers if observers is not None else p.active_ids():
            f = p.frames[pid][-1]
            for t in f.tracks:
                key = (pid, t.entity)
                who = s.ball if t.entity == "BALL" else s.players[t.entity]
                v = seen.get(key)
                seen[key] = now
                truth[pid, t.entity, now] = (
                    None if v is None else now - v,
                    who.vx,
                    who.vy,
                    who.vz,
                )
        if len(truth) > 100000:
            for k in list(truth):
                if k[2] < now - 5000:
                    del truth[k]

    def observe(pid, *args, **kw):
        v, b = view(pid, *args, **kw)
        if b:
            for t in b.tracks:
                k = (pid, t.entity, t.captured_ms)
                if k not in truth or used.get(k[:2], -1) >= k[2]:
                    continue
                used[k[:2]] = k[2]
                dt, x, y, z = truth[k]
                kind = "ball" if t.entity == "BALL" else s.players[t.entity].role
                gap = (
                    "first"
                    if dt is None
                    else (
                        "1-100"
                        if dt <= 100
                        else (
                            "101-200"
                            if dt <= 200
                            else "201-400" if dt <= 400 else "401+"
                        )
                    )
                )
                c = errors[kind + " " + gap]
                c["n"] += 1
                c["xy"] += hypot(t.vx - x, t.vy - y)
                if (
                    kind == "ball"
                    and b.ball_course
                    and b.ball_course.captured_ms == t.captured_ms
                ):
                    c["nz"] += 1
                    c["z"] += b.ball_course.vz - z
        return v, b

    def note(event, rule, **data):
        if event == "arrow_release":
            t = s.players[data["target"]]
            shots[data["arrow"]] = dict(
                distance=dist(data["origin"], (t.x, t.y, t.z)),
                target=t.id,
                v=[t.vx, t.vy],
            )
        if (
            event.startswith("arrow_")
            and event != "arrow_release"
            and data.get("arrow") in shots
        ):
            item = shots[data["arrow"]]
            t = s.players[item["target"]]
            if "end" not in item:
                item.update(
                    end=event,
                    dv=dist(item["v"], (t.vx, t.vy)),
                    hit=event == "arrow_geometry_impact" and t.id == data["target"],
                )
        if event == "hit_stick_contact":
            a, t = (s.players[data[k]] for k in ("actor", "target"))
            hits.append(dict(data, time=s.now, gap=hypot(a.x - t.x, a.y - t.y)))
        return emit(event, rule, **data)

    p.view, p.capture, e.emit = observe, frame, note
    while not d.final:
        start = s.live_ms
        d.advance()
        dt = (s.live_ms - start) / 1000
        if dt <= 0:
            prev.clear()
            windows.clear()
            stops.clear()
            continue
        for a in s.players.values():
            if not a.active or a.role == "archer":
                continue
            speed = a.speed
            motion["speed"].append(speed)
            motion["stop potential"].append(speed**2 / (2 * a.a.braking))
            motion["turn potential"].append(speed**2 / a.a.turning)
            if a.id in prev:
                x, y, u, v = prev[a.id]
                path = hypot(x - a.x, y - a.y)
                path_total[a.id] += path
                for key in ["decision", "latency"]:
                    window((a.id, key), s.live_ms, speed, path_total[a.id], a)
                if speed < hypot(u, v):
                    stops.setdefault(a.id, path_total[a.id] - path)
                else:
                    stops.pop(a.id, None)
                if speed <= 0.3 and a.id in stops:
                    motion["stopped path"].append(path_total[a.id] - stops.pop(a.id))
                lateral = abs(u * a.vy - v * a.vx) / max(speed, 1e-15) / dt
                if lateral > 1e-6:
                    motion["radius observed"].append(speed**2 / lateral)
                decel = (hypot(u, v) - speed) / dt
                if decel > 1e-6:
                    motion["stop observed"].append(speed**2 / (2 * decel))
                if a.id == s.ball.carrier and speed >= 0.5 * a.a.maximum_speed:
                    turns.append((s.now, a.id, lateral / a.a.turning, speed))
            prev[a.id] = a.x, a.y, a.vx, a.vy
    g = d.result()
    log = e.log
    for hit in hits:
        for z in log:
            if z["t_ms"] < hit["time"]:
                continue
            if z["t_ms"] > hit["time"] + p.config.decision_ms:
                break
            w = z["data"]
            if z["event"] == "c3_collision" and {w["a"], w["b"]} == {
                hit["actor"],
                hit["target"],
            }:
                hit.update(
                    impulse=w["impulse_Ns"],
                    collision_dv=w["dv_a" if w["a"] == hit["target"] else "dv_b"],
                )
                break
    dump(
        "measured",
        dict(
            check(g, F, 1),
            arrows=shots,
            hits=hits,
            turns=turns,
            tackles=[z for z in log if z["event"] == "tackle_count"],
            events=Counter(z["event"] for z in log),
            motion={k: summary(xs) for k, xs in motion.items()},
            errors=errors,
            play_calls=len(g.get("play_calls", [])),
        ),
    )


if __name__ == "__main__":
    measure()
