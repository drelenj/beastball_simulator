"""Exact equality including signed zero, cached Gaussian, int and UTF-8 seeds."""

import hashlib, random, struct
import _cx

seeds = [
    0,
    1,
    -31,
    2**158 + 7,
    "",
    "\0abc",
    "beastball/atlas/1/1/A",
    "native/sensor/1/B:ø",
    "beastball/rb/period-start-coin/1",
    "λ" * 100,
]
for key, src in _cx.streams(31, ["A0", "B0"]).items():
    seeds_by_stream = dict(
        roster=32,
        ball=132,
        contact=242,
        arrow=338,
        policy=440,
        coin="beastball/rb/period-start-coin/31",
    )
    seed = seeds_by_stream.get(key)
    if key.startswith("atlas"):
        seed = "beastball/atlas/1/31/" + key[-1]
    if key.startswith("sensor"):
        seed = "native/sensor/31/" + key[7:]
    assert src.getstate() == random.Random(seed).getstate(), key
for method, args in [
    ("random", [()]),
    ("uniform", [(-1.7, 2.7)]),
    ("gauss", [(0.0, 1.0), (0.2, 0.7)]),
    ("gammavariate", [(0.25, 1.0), (1.0, 1.0), (5.3, 2.0)]),
    ("getrandbits", [(k,) for k in (0, 1, 5, 32, 33, 64, 51)]),
    ("choice", [(range(k),) for k in (2, 3, 13, 1001)]),
]:
    encode = struct.Struct("<Q" if method in ("choice", "getrandbits") else "<d").pack
    digest = hashlib.sha256()
    count = 0
    for seed in seeds:
        py = random.Random(seed)
        cpp = _cx.Random(seed)
        assert cpp.getstate() == py.getstate()
        a = getattr(py, method)
        b = (
            (lambda seq: cpp.index(len(seq)))
            if method == "choice"
            else getattr(cpp, method)
        )
        for i in range(100000):
            params = args[i % len(args)]
            u, v = a(*params), b(*params)
            if encode(u) != encode(v):
                raise AssertionError((method, seed, i, params, u, v))
            digest.update(encode(v))
            count += 1
            if i == 132:
                assert cpp.getstate() == py.getstate()
                new = _cx.Random(0)
                new.setstate(py.getstate())
                assert new.getstate() == cpp.getstate()
                cpp.setstate(new.getstate())
                py.setstate(cpp.getstate())
        assert cpp.getstate() == py.getstate()
    print(method, count, digest.hexdigest(), flush=True)
# Also exercise the permutation operation found in historical roster setup.
digest = hashlib.sha256()
for seed in seeds:
    py = random.Random(seed)
    cpp = _cx.Random(seed)
    for i in range(100000):
        expected = list(range(7))
        observed = cpp.shuffle(expected)
        py.shuffle(expected)
        assert expected == observed, (seed, i)
        digest.update(bytes(observed))
    assert cpp.getstate() == py.getstate()
print("shuffle", 1000000, digest.hexdigest())
