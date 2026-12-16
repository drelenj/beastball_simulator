"""Estimate proof-step throughput including Python binding overhead, excluding I/O."""

import json, time, statistics, subprocess, platform
from engine.tests.harness import OUT, RULES, driver, F, harvest, decode, _cx


def benchmark():
    m = _cx.Match(RULES)
    g = driver(F, 1).port.geom
    states = [
        decode(harvest(OUT / f"{i}-{j:02}.gz")[1])[0]
        for i in range(4)
        for j in range(25)
    ]
    frames = [
        (
            [(p["x"], p["y"]) for p in s["players"].values()],
            (s["ball"]["y"], s["ball"]["z"], s["ball"]["radius"]),
        )
        for s in states
    ]
    print(
        "# CX proof benchmark\n\nCommit `"
        + subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
        + "` on "
        + platform.platform()
        + ". Python "
        + platform.python_version()
        + "."
    )
    print(
        "One step visits one reference frame. Median of seven batches of 100 passes over 100 predecoded frames. Includes Python loop and individual binding calls. No simulated game step exists in CX-1.\n"
    )
    print("|Step|Python µs|CX µs|Python steps/s|CX steps/s|\n|---|---:|---:|---:|---:|")
    for what in ("Zone × 44", "Goal", "Combined"):
        times = []
        for version in (g, m):
            zone = version.zone
            goal = m.goal if version is m else g.legal_goal

            def batch():
                for _ in range(100):
                    for roster, b in frames:
                        if what != "Goal":
                            for x, y in roster:
                                zone(x, y)
                        if what != "Zone × 44":
                            goal(*b)

            samples = []
            for _ in range(7):
                t = time.perf_counter()
                batch()
                samples.append((time.perf_counter() - t) / 10000)
            times.append(statistics.median(samples))
        a, b = times
        print(f"|{what}|{a*1e6:.4f}|{b*1e6:.4f}|{1/a:,.0f}|{1/b:,.0f}|")


if __name__ == "__main__":
    benchmark()
