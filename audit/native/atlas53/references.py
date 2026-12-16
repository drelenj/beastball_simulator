"""Fresh replays, one per distinct switch tuple, checked against historical pins."""

from audit.native.atlas52 import references
from .lab import ROOT
import sys


def groups():
    table = dict(references.GROUPS)
    for name in ("FINAL5_K10_PC7R_GZ", "FINAL5_K10_PC7R_GZP"):
        table[tuple(references.run.CONFIGS[name])] = [name]
    return table


if __name__ == "__main__":
    references.GROUPS = groups()
    references.ROOT = ROOT
    if len(sys.argv) > 1:
        references.replay(int(sys.argv[1]), 20)
    else:
        references.pin()
