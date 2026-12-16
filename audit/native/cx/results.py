"""Run from checkout root. Offline analysis only. The raw records are immutable."""

import ast, json, csv, re
from pathlib import Path
from collections import Counter, defaultdict
from functools import cache
from statistics import mean

D = Path(__file__).parent


def read(k):
    return json.loads((D / "data" / (k + ".json")).read_text())


def write(name, rows):
    (D / (name + ".md")).write_text("\n".join(rows).rstrip() + "\n")


def row(xs):
    return (
        "|"
        + "|".join(str(x).replace("|", "&#124;").replace("\n", " ") for x in xs)
        + "|"
    )


def table(fields, rows):
    return [row(fields), row(["---"] * len(fields)), *(row(r) for r in rows), ""]


def source(f):
    return (
        D / "patched_core_FINAL5" / (Path(f).name + ".txt")
        if f.startswith("core_src/")
        else Path(f)
    )


@cache
def parse(f):
    return ast.parse(source(f).read_text())


def classify(f, n):
    module = Path(f).stem
    key = f"{module} {n}".lower()
    if module == "match":
        if n.startswith("c4b_") or n in {
            "c3_desired",
            "c3_step",
            "c3_span",
            "c3_run",
            "c3_cross",
            "c3_driven",
            "c3_at",
            "c3_recover",
            "c3_ground",
            "c3_zone_left",
            "c3_no_time",
            "c4c_body",
            "c4c_launch",
            "c4c_land_due",
            "c4c_land",
        }:
            return "Locomotion and body"
        if n in {
            "c3_bal",
            "c3_add",
            "c3_rate",
            "c3_push",
            "c4a_shares",
            "c3_reconcile",
            "c3_sync",
        }:
            return "Contact and blocking"
    if n in {
        "advance_ball",
        "ball_motor",
        "archer_motor",
        "platform_motor",
        "ballistic",
    }:
        return "Ball flight and material"
    if n in {
        "catch_contacts",
        "window",
        "execute_handoff",
        "handoff_reason",
        "hands_delay",
        "hands_ready",
        "secure",
    }:
        return "Catch and transfer"
    if n in {"core_maneuver", "reflex_gain", "stretch_maximum"}:
        return "Locomotion and body"
    if (
        module in {"throw_search", "emergence_intents", "attack_design", "attack_reads"}
        or n == "decide"
    ):
        return "Cognition / " + module
    if module in {
        "review",
        "discipline",
        "scoring",
        "authorities",
        "possession",
        "zone_residence",
        "archery",
    }:
        return "Rules and referee"
    if module == "substrate" or n.startswith("install"):
        return "Substrate and installers"
    if module in (
        "atlas",
        "adaptive",
        "league_table",
        "book22",
        "playbook",
        "attacks",
        "plays",
        "manual",
    ):
        return "Coaching and ATLAS"
    if re.search("fatigue|rotation|substitut|reserve|endurance", key):
        return "Fatigue and rotation"
    if module in (
        "cognition",
        "prism_core",
        "cognition_rb3",
        "cognition_v3",
        "blitz_archery",
        "contact_layer",
        "play_options",
        "attack_options",
        "attack_reads",
        "archer_cycle",
        "read_handoff",
        "ep_currency",
        "pass_range",
        "positioning",
        "paired_policy",
        "turnovers",
        "prism_registry",
        "individuation",
        "throw_speed",
        "learned_values",
    ):
        return "Cognition / " + module
    if re.search(
        "perception|communication|signal|memory|capture|frame|occlu|visible|radar|sight|run_calls|read_ball|reaction_clock|belief",
        key,
    ):
        return "Perception and memory"
    if re.search("view|observ|evidence|track|snapshot|course|report_fields", key):
        return "Observation construction"
    if re.search("formation|restart|period_start|toss|snap|scrim|inbound", key):
        return "Restarts"
    if re.search(
        "handoff_block|carrier_moves|contact|collision|hold|grip|shove|tackle|strip|grounding|balance|descen|brace|block|c3_rho|c3_settle|engage",
        key,
    ):
        return "Contact and blocking"
    if re.search(
        "ball_material|flight|bounce|fly|c3_free|drag|launch|advance_arrow|trajectory|ground_time",
        key,
    ):
        return "Ball flight and material"
    if re.search(
        "catch|handoff|c4c|secure|transfer|acquire|release|touch|intercept", key
    ):
        return "Catch and transfer"
    if re.search(
        "movement|prism_motion|edge_control|run_by|locomot|motion|travel|steer|brak|jump|keeper_motor|speed|strain|lunge|body|move|step_player|c3_drive",
        key,
    ):
        return "Locomotion and body"
    if module in (
        "rules",
        "geometry",
        "possession",
        "engine",
        "scoring",
        "discipline",
        "zone_residence",
        "authorities",
        "archery",
        "review",
        "boundary",
    ):
        return "Rules and referee"
    return "Orchestration and records"


def profile():
    a = [read("profile" + str(i)) for i in range(5)]
    for i, r in enumerate(a[:4]):
        assert all(
            r[k] == read("snap" + str(i))[k]
            for k in ("score", "steps", "trace_hash", "state_hash", "config_digest")
        )
    out = [
        "# Python replay and profiles",
        "",
        "Garvian Guardians vs Ala Apex on the explicit K10 workbook. Each seed 1 passed all four preflight comparisons. Each of the four instrumented games matched a separate snapshot run including step count. Raw hosted run 49924716472.",
        "",
    ]
    out += table(
        "Build Seed A B Steps Trace State Config".split(),
        [
            (
                r["name"],
                r["seed"],
                *r["score"].values(),
                r["steps"],
                r["trace_hash"],
                r["state_hash"],
                r["config_digest"],
            )
            for r in a
        ],
    )
    out += [
        "## Throughput",
        "",
        "Use the same soak Build, statistics enabled, recording off. Plain times exclude workbook and construction. Short runs use PC7 seed 1, separate drivers and equal terminal state digests after 500 advances. Decisions count emitted intents. Call counts include builtins.",
        "",
    ]
    short = [read(x) for x in ("local", "hosted")]
    pl = read("plain")
    out += table(
        [
            "Environment",
            "Python",
            "Steps",
            "Decisions",
            "Plain s",
            "Steps/s",
            "Decisions/s",
            "Profile s",
            "Calls",
        ],
        [
            [
                k,
                r.get("python", a[0]["python"]),
                r["steps"],
                r["decisions"],
                round(t, 4),
                round(r["steps"] / t, 2),
                round(r["decisions"] / t, 2),
                round(r["wall"], 3) if "calls" in r else "—",
                sum(x[3] for x in r.get("calls", [])) or "—",
            ]
            for k, r in zip(
                ["Local PC7", "Hosted PC7", "Hosted FINAL5 full"], [*short, pl]
            )
            for t in [r.get("plain", r["wall"])]
        ],
    )
    out += [
        "Full profiles cover soak play including setup and output. Cumulative seconds overlap. Grouped shares below use exclusive engine time, with Python library, builtins and generated helpers separate.",
        "",
    ]
    out += table(
        ["Full", "Profile s", "Calls"],
        [
            [i, round(r["wall"], 2), sum(x[3] for x in r["calls"])]
            for i, r in zip(["F1", "F2", "E1", "E2", "P1"], a)
        ],
    )
    out += [
        "## Driver time shares",
        "",
        "Inclusive time in non-overlapping top-level calls from MatchDriver.advance. Physics includes the installed port step. Orchestration is the residual including scheduler and ledger overhead. This table includes descendants in the parent category. The self-time tables below keep library work separate.",
        "",
    ]
    phases = [
        ("native/rulebook/port.py", "capture"),
        ("native/cognition.py", "decide"),
        ("native/rulebook/port.py", "step"),
        ("native/rulebook/port.py", "view"),
    ]
    rows = []
    for label, r in zip(("Local PC7", "Hosted PC7", "Hosted FINAL5"), short + [a[0]]):
        times = [
            sum(t for f, l, n, c, t, s in r["calls"] if (f, n) == pair)
            for pair in phases
        ]
        times.append(r["wall"] - sum(times))
        rows.append([label, *[round(t / r["wall"] * 100, 2) for t in times]])
    out += table(
        [
            "Profile",
            "Sensing %",
            "Cognition %",
            "Physics %",
            "Observation %",
            "Orchestration %",
        ],
        rows,
    )
    for r, k in zip(short + [a[0]], ["Local 500", "Hosted 500", "Hosted FINAL5 full"]):
        out += ["## " + k, ""]
        times = Counter()
        for f, l, n, c, t, s in r["calls"]:
            group = (
                classify(f, n).split(" /")[0] if real(f) else "Library and generated"
            )
            times[group] += s
        out += table(
            ["Subsystem", "Self s", "%"],
            [
                (g, round(t, 5), round(100 * t / sum(times.values()), 2))
                for g, t in times.most_common()
            ],
        )
        out += table(
            ["Top 40 cumulative", "Calls", "Cum s", "Self s"],
            [
                (f"`{f}:{l} {n}`", c, round(t, 5), round(s, 5))
                for f, l, n, c, t, s in sorted(r["calls"], key=lambda x: -x[4])[:40]
            ],
        )
    write("PROFILE", out)
    return a[:4]


def real(f):
    return not f.startswith(("/", "<")) and f != "builtin"


def active(a):
    calls = defaultdict(lambda: [0] * 4)
    groups = defaultdict(list)
    for i, r in enumerate(a):
        for f, l, n, c, *_ in r["calls"]:
            if real(f) or f == "<string>":
                calls[f, l, n][i] += c
    for (f, l, n), cts in sorted(calls.items()):
        groups[classify(f, n) if real(f) else "Generated / unattributed"].append(
            (f, l, n, cts)
        )
    out = [
        "# Code-object census",
        "",
        "cProfile.getstats uses the interpreter profile hook and live code objects. F1/F2 are FINAL5_K10, E1/E2 are FINAL4_K10_ATLAS_EB7. The number is co_firstlineno. Counts include recursive calls. Equal triples are summed, including generated constructors with identical names. All third-party, VM and builtin entries remain in data/profile0–3.json. Classifications group each body once by its main job. Read core_src lines only against patched_core_FINAL5.",
        "",
        "Switch key per row records the configurations in which it ran. Both means at least one of each. A sample-only hit cannot establish switch necessity. Entry points and helpers inherit caller guards. The last column adds directly referenced switches found in the body.",
        "",
        "F = " + ", ".join(a[0]["switches"]),
        "",
        "E = " + ", ".join(a[2]["switches"]),
        "",
    ]
    switches = set(a[0]["switches"] + a[2]["switches"])
    for label, flags in read("selectors").items():
        out += [
            label
            + " effective flags, including inherited settings = "
            + ", ".join(flags),
            "",
        ]
        switches.update(flags)
    group_table = table(
        ["Subsystem", "Unique triples", "F1 calls", "F2", "E1", "E2"],
        [
            (g, len(rows), *map(sum, zip(*(x[3] for x in rows))))
            for g, rows in sorted(groups.items())
        ],
    )
    out += group_table
    out += [
        "## Never-called comparison",
        "",
        "Compare function names within the same file as the lead. F1 intersects the reported negatives below. The other column is new coverage outside F1. Test-only bodies and unobserved historical policy paths have no transfer presumption. Substrate code keeps its original filename. Replacement lambdas count under their installing file even when an old method has the same purpose.",
        "",
    ]
    lines = (D / "never_called_FINAL5_K10.txt").read_text().splitlines()
    compare = []
    for title, body in zip(lines[2::2], lines[3::2]):
        f = title.split(":")[0]
        old = set(body.split()[1:])
        a1 = {n for (file, l, n), c in calls.items() if f == file and c[0]}
        extra = {n for (file, l, n) in calls if f == file} - a1
        compare.append(
            [
                f,
                len(old),
                ", ".join(sorted(old & a1)) or "—",
                ", ".join(sorted(old & extra)) or "—",
            ]
        )
    out += table(["File", "Lead absent", "Seen F1", "New F2/E"], compare)
    out += [
        "The 180 name-level negatives agree for F1. The only additional hit is patched engine.end_flight at line 1424, once in F2. That is resolution of an outstanding clock-finishing flight. It is event dependent and needs no switch difference. Pocket overrides remain attributed to their actual installing modules.",
        "",
    ]
    for g, entries in sorted(groups.items()):
        out += ["## " + g, ""]
        rows = []
        for f, l, n, counts in entries:
            guard = ""
            if real(f) and source(f).exists():
                node = functions(f).get((l, n))
                if node:
                    guard = ", ".join(
                        sorted(
                            (
                                {
                                    str(getattr(k, "value", ""))
                                    for k in ast.walk(node)
                                    if isinstance(k, ast.Constant)
                                }
                                | {
                                    k.attr
                                    for k in ast.walk(node)
                                    if isinstance(k, ast.Attribute)
                                }
                            )
                            & switches
                        )
                    )
            rows.append(
                [
                    f"`{f}:{l} {n}`",
                    *counts,
                    (
                        "Both"
                        if any(counts[:2]) and any(counts[2:])
                        else "F" if any(counts[:2]) else "E"
                    ),
                    guard,
                ]
            )
        out += table(["Code", "F1", "F2", "E1", "E2", "Key", "Local guards"], rows)
    write("ACTIVE_PATH", out)
    return calls


@cache
def functions(f):
    return {
        (
            min([x.lineno] + [k.lineno for k in getattr(x, "decorator_list", [])]),
            getattr(x, "name", "<lambda>"),
        ): x
        for x in ast.walk(parse(f))
        if isinstance(x, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda))
    }


def inventory(calls):
    byname = defaultdict(set)
    for (f, l, n), c in calls.items():
        if c[0]:
            byname[f].add(n)

    def ran(f, n, line):
        if n == "<module>":
            return "setup" if "<module>" not in byname[f] else "F1"
        if not source(f).exists():
            return "unresolved"
        matches = [
            (k, x)
            for k, x in functions(f).items()
            if k[1] == n and k[0] <= line <= x.end_lineno
        ]
        if not matches:
            return "name only" if n in byname[f] else "—"
        key = min(matches, key=lambda item: item[1].end_lineno - item[0][0])[0]
        c = calls.get((f, *key), [0] * 4)
        return "F1" if c[0] else "other" if any(c) else "—"

    out = [
        "# Rating consumers and fixed settings",
        "",
        "Cross-check of every supplied site against the compiled-function census. F1 means the enclosing function ran, other means only another sample, — means no call. Setup can precede profiling. Name only indicates a legacy location without a matching lexical body. Neither dispatch nor a name match establishes that a particular conditional read fired. See DETAILS for branch overrides.",
        "",
    ]
    rows = []
    for name, groups in sorted(
        json.loads((D / "ratings_consumers.json").read_text()).items()
    ):
        for label, files in groups.items():
            for f, sources in files.items():
                for item in sources:
                    n, ln = item.rsplit(":", 1)
                    rows.append((name, label, f + " " + item, ran(f, n, int(ln))))
    out += table(["Rating", "Lead", "Enclosing site", "Trace"], rows)
    out += [
        "Of 655 sites the lead labelled ran, 634 resolve to F1 functions. Ten are module-scope setup entries outside the timed call. Eleven are anonymous functions whose specific first line did not run even though another lambda in that file ran. These are not positive witnesses. The kernel player_contacts wrapper runs but C3 returns before the legacy resistance term. The remaining C3 grip decay at line 1532 does use the flat slot.",
        "",
    ]
    fx = []
    slots = []
    for f in sorted({f for f, _, _ in calls if real(f) and source(f).exists()}):
        for node in ast.walk(parse(f)):
            if isinstance(node, ast.Call) and ast.unparse(node.func).split(".")[-1] in (
                "owned_effect",
                "rating_effect",
            ):
                kind = "effect"
            elif (
                f.startswith("core_src/")
                and isinstance(node, ast.Attribute)
                and isinstance(node.ctx, ast.Load)
                and node.attr in ("awareness", "contact_resistance", "decision_speed")
            ):
                kind = "slot"
            else:
                continue
            parents = [
                (k, x)
                for k, x in functions(f).items()
                if k[0] <= node.lineno <= x.end_lineno
            ]
            if not parents:
                continue
            (l, n), x = min(parents, key=lambda pair: pair[1].end_lineno - pair[0][0])
            counts = calls.get((f, l, n), [0] * 4)
            sign = (
                "−"
                if (f, node.lineno)
                in [("native/cognition_v3.py", 80), ("native/cognition_v3.py", 116)]
                else "+"
            )
            if (f, node.lineno) == ("native/cognition.py", 22):
                sign = "legacy delegate"
            if kind == "effect":
                fx.append(
                    [f + ":" + str(node.lineno), n, sign, ast.unparse(node), *counts]
                )
            else:
                slots.append(
                    [f + ":" + str(node.lineno), n, ast.unparse(node), *counts]
                )
    out += [
        "## RT-07",
        "",
        "Local sign at insertion. Effect is scale × (rating − .70) with an agent check. Takedown lowers the subtracted threshold, increasing net value. Evasion lowers minimum time. Scales can multiply signed geometry. Disruption hold and carrier scales are 2 and 1.5, takedown load range .8. Blitz agents bypass both old Disruption terms. Includes dormant sites for contrast.",
        "",
    ]
    out += table(
        ["Site", "Body", "Sign", "Expression", "F1", "F2", "E1", "E2"], sorted(fx)
    )
    out += ["## RT-03 kernel slots", ""]
    out += table(["Site", "Body", "Read", "F1", "F2", "E1", "E2"], sorted(slots))
    out += [
        "## FN-07",
        "",
        "Rechecked the lead’s site list for all settings. For configuration fields the last column lists reached functions containing the attribute or literal name. For assumptions it gives coverage of each lead site. A constructor, validation, serialization, fallback or flag check can reference a number without applying it to simulation.",
        "",
    ]
    fields = defaultdict(set)
    for (f, l, n), cts in calls.items():
        if not real(f) or not source(f).exists():
            continue
        node = functions(f).get((l, n))
        if not node:
            continue
        todo = list(ast.iter_child_nodes(node))
        while todo:
            item = todo.pop()
            if isinstance(item, (ast.Lambda, ast.FunctionDef, ast.ClassDef)):
                continue
            if isinstance(item, ast.Attribute):
                key = item.attr
            elif isinstance(item, ast.Name) and isinstance(item.ctx, ast.Load):
                key = item.id
            elif isinstance(item, ast.Constant) and isinstance(item.value, str):
                key = item.value
            else:
                key = None
            if key:
                fields[key].add(f"{f}:{n}" + ("" if cts[0] else " (other)"))
            todo.extend(ast.iter_child_nodes(item))
    rows = []
    for src, n, v, lead, k, where in list(
        csv.reader((D / "fixed_numbers_inventory.csv").open())
    )[1:]:
        sites = re.findall(r"([^ ]+\.py):([^ :]+):(\d+)", where)
        checked = ", ".join(
            f"{f}:{body} {ran(f,body,int(ln))}" for f, body, ln in sites
        )
        rows.append([src, n, v, lead, checked or ", ".join(sorted(fields[n])) or "—"])
    out += table(["Source", "Key", "Value", "Lead", "Reachable mentions"], rows)
    counts = Counter((r[3], r[-1] != "—") for r in rows if r[0].endswith(".py"))
    out += [
        "The module-constant cross-check below counts reachable lexical references including attribute names across both configurations. A same-named identifier in a different module can be coincidental. The lead flag is for F1 only.",
        "",
    ] + table(
        ["Lead", "Reached mention", "Count"],
        [(*k, v) for k, v in sorted(counts.items())],
    )
    write("CONSUMERS", out)


def measures():
    r = read("measured")
    assert r["state_hash"] == read("snap0")["state_hash"]
    out = [
        "# Measurement probes",
        "",
        "Garvian vs Ala FINAL5_K10 seed 1. Same final hash as the unmodified run. Raw event joins, sums and denominators are in data/measured.json. These are descriptive observations within one game.",
        "",
        "## BM-06 and FN-01",
        "",
        "Live step endpoints, active surface athletes. Speed in m/s, other rows in m. Potential uses current rated v²/a lateral or v²/2a braking. Observed equivalents use finite differences including impacts and numerical near-straight motion. Stopped path is measured through contiguous deceleration to ≤0.3 m/s. Latency and decision are actual travelled distances to the first sampled endpoint at or after each interval, grouped by initial speed in 5 m/s bands. Restarts interrupt windows.",
        "",
    ]
    out += table(
        ["Quantity or lower speed edge", "n", "P10", "P50", "P90"],
        [[k, *v] for k, v in r["motion"].items()],
    )
    fast = r["turns"]
    hard = [z for z in fast if z[2] >= 1]
    nearby = [
        event
        for event in r["tackles"]
        if any(
            event["data"]["target"] == pid and 0 <= event["t_ms"] - now <= 300
            for now, pid, *_ in hard
        )
    ]
    out += [
        f"Carrier ≥ half current maximum speed on {len(fast)} samples. {len(hard)} meet or exceed nominal lateral acceleration. {len(nearby)} of {len(r['tackles'])} tackle events have this same-carrier proxy in the preceding 300 ms. Causation is unidentifiable from a replay. This is neither a count of failed evasions nor a counterfactual treatment effect.",
        "",
        "## PM-01",
        "",
        "Once per new delivered track capture, gap to previous observed frame in ms, compared with velocity at capture. Horizontal is mean Euclidean error, vertical is mean signed course error for matched ball frames. No interpolation over unseen seconds.",
        "",
    ]
    out += table(
        ["Entity and gap", "n", "XY m/s", "n Z", "Z m/s"],
        [
            [
                k,
                c["n"],
                round(c["xy"] / c["n"], 4),
                c.get("nz", 0),
                round(c["z"] / c["nz"], 4) if c.get("nz") else "—",
            ]
            for k, c in sorted(r["errors"].items())
        ],
    )
    out += [
        "## KA-08",
        "",
        "Release-to-target base distance in 20 m bands. Δv is horizontal vector change by first terminal arrow event. Hits mean intended geometric impact, including off-panel impacts.",
        "",
    ]
    arrows = list(r["arrows"].values())
    rows = []
    for distance in sorted({int(a["distance"] // 20) * 20 for a in arrows}):
        group = [a for a in arrows if int(a["distance"] // 20) * 20 == distance]
        for low, high in [(0, 1), (1, 5), (5, float("inf"))]:
            cell = [a for a in group if low <= a.get("dv", -1) < high]
            if cell:
                rows.append(
                    [
                        distance,
                        low,
                        len(cell),
                        sum(a["hit"] for a in cell),
                        round(mean(a["hit"] for a in cell), 4),
                    ]
                )
    out += table(["Distance m from", "Δv m/s from", "n", "Hits", "Rate"], rows)
    out += [
        f"{len(arrows)} releases. {sum('end' not in a for a in arrows)} without a matched terminal event.",
        "",
        "## CN-05",
        "",
        "All hit-stick events. Pair with first same-pair collision at or after firing within one configured decision interval. Gaps are centre distances. A missing collision is not a zero impulse.",
        "",
    ]
    hits = r["hits"]
    out += [
        f"{len(hits)} firings, {sum('impulse' in h for h in hits)} matched collisions.",
        "",
    ]
    out += table(
        ["ms", "Gap m", "Hit Δv m/s", "J N·s", "Collision Δv m/s"],
        [
            [
                h["time"],
                round(h["gap"], 4),
                h["dv_mps"],
                h.get("impulse", "—"),
                h.get("collision_dv", "—"),
            ]
            for h in hits
        ],
    )
    out += [
        "## AT-01 and AT-08",
        "",
        f"Calls {r['play_calls']}. Review events {sum(v for k,v in r['events'].items() if 'review' in k)}. See ACTIVE_PATH separately for review utility/constructor calls.",
        "",
    ]
    write("MEASUREMENTS", out)


if __name__ == "__main__":
    measures()
    inventory(active(profile()))
