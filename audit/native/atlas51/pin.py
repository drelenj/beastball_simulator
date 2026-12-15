import gzip
import json
from audit.native.soak.run import K10_IDENTITIES, K10_BOOK_SHA
from .sample import KEYS, ROOT


def main():
    pins = json.loads(K10_IDENTITIES.read_text())
    for arm, dest, n in [("PC7R", None, 4), ("PC9", "serial", 4), ("EB8", "adaptive", 2)]:
        for i in range(1, n + 1):
            a = json.load(gzip.open(ROOT / arm / f"{i}.json.gz"))
            assert (a["status"], a["invariants"]) == ("final", "passed")
            if dest:
                b = json.load(gzip.open(ROOT / dest / f"games/ga-s0{i}.json.gz"))
                for k in KEYS:
                    assert a[k] == b[k], (arm, i, k)
            print(a["config"], i, "MATCH" if dest else "FINAL", *(a[k] for k in KEYS[:4]))
            if i == 1:
                pins[a["config"]] = dict(workbook_sha256=K10_BOOK_SHA, **{k: a[k] for k in KEYS[:4]})
    K10_IDENTITIES.write_text(json.dumps(pins, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
