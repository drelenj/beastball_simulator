"""Fresh replays, one per distinct switch tuple, checked against historical pins."""
from audit.native.atlas52 import references
from .lab import ROOT
import sys

if __name__ == "__main__":
    references.ROOT = ROOT
    if len(sys.argv) > 1:
        references.replay(int(sys.argv[1]), 20)
    else:
        references.pin()
