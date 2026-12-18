"""CX-4 SPEC output and source-boundary checks. Run after cx_prism."""

from pathlib import Path
import sys, math, re
from engine.tests.throw_labs import digest, table, read
from native import individuation as ind, prism_registry as legacy

folder = Path(sys.argv[1])
root = Path("engine")
# Traverse all view types. The *only* exemption for a body or rating is Self.
source = "\n".join(
    (root / "include/cx" / name).read_text()
    for name in ("state.hpp", "motion.hpp", "perception.hpp")
)
source = re.sub("//[^\n]*", "", source)
types = {}
for definition in re.finditer(r"\bstruct\s+(\w+)\s*\{", source):
    depth = 1
    for i in range(definition.end(), len(source)):
        depth += (source[i] == "{") - (source[i] == "}")
        if not depth:
            types[definition[1]] = source[definition.end() : i]
            break
seen = set()


def walk(name):
    if name in seen:
        return
    seen.add(name)
    if name == "Self":
        assert (
            "const Body &body;" in types[name]
            and "const Ratings &ratings;" in types[name]
        )
        return
    doc = types[name]
    for hidden in (
        "Ratings",
        "Rating",
        "Body",
        "Athlete",
        "Match",
        "Core",
        "Scene",
        "Coach",
        "Referee",
        "ByRating",
        "Utterance",
        "Segment",
        "Mind",
    ):
        assert not re.search(r"\b" + hidden + r"\b", doc), (name, hidden)
    for word in re.findall(r"\b\w+\b", doc):
        if word in types:
            walk(word)


walk("AthleteView")
assert {
    "Tracks",
    "Knowledge",
    "Motion",
    "Assignment",
    "MessageBoard",
    "Self",
    "Officials",
    "PublicState",
} <= seen, seen
print("P9 view scan", sorted(seen))

table(
    folder,
    "python",
    "rating half_deg radar_m clarity_sd_m tracks retention_ms forecast_factor",
    [
        (
            x,
            math.degrees(ind.visual_half_angle(x)),
            legacy.radar_radius(x),
            legacy.clarity_sd(x),
            legacy.memory_limit(x),
            legacy.retention_ms(x),
            legacy.forecast_factor(x),
        )
        for x in (i / 10 for i in range(4, 11))
    ],
)

rows = list(read(folder / "landing.csv"))
result = []
for key in ("along", "across"):
    for method in ("raw", "bias"):
        value = sum(float(r[method + "_" + key]) for r in rows) / len(rows)
        prefix = "reference_sd_" if method == "raw" else "sd_"
        se = math.sqrt(
            sum(float(r[prefix + key]) ** 2 / int(r["n"]) for r in rows)
        ) / len(rows)
        result.append(("corrected" if method == "bias" else method, key, value, se, value / se))
        print("P3", *result[-1])
        if method == "bias":
            assert abs(value) <= 3 * se
table(folder, "landing_pool", "estimate axis mean_m se_m z", result)
# All simulated state and outcome digests are bitwise. The test-only
# inverse bearing in sensing.csv calls atan2, which varies across libm.
outputs = (
    "sight optical_bits build landing memory forecast priors posterior "
    "boundary hearing signals stress witness"
)
with (folder / "signature.txt").open("w", newline="\n") as f:
    for name in outputs.split():
        print(name, digest(folder / (name + ".csv")), file=f)
