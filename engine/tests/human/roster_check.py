import sys
from pathlib import Path
from _cx import Match, Rating

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "python"))
from roster import import_men

m = Match(sys.argv[1])
people = list(import_men(m))
assert len(people) == 647 and len({p[1] for p in people}) == 26
assert sum(p[2] == "Keeper" for p in people) == 58
for i, p in enumerate(people):
    eye, reach, *_ = m.geometry(i)
    assert eye > 0 and abs(reach - p[6]) <= 0.02 * p[6]
    for k, v in p[3].items():
        assert m.rating(i, k) == v
    assert m.rating(i, Rating.Injury) is None
