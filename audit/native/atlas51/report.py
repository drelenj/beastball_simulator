"""Regenerate RB-3.51 Markdown offline. Use --check to verify the committed reports."""

from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import argparse

from . import calibration, sweep, tables, verify

ROOT = Path(__file__).parent


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    reports = {
        "ATTRIBUTION": tables.attribution,
        "RESULTS": tables.results,
        "RELIABILITY": calibration.report,
        "SWEEP": sweep.sweep,
        "IDENTITIES": verify.main,
    }
    for name, builder in reports.items():
        with redirect_stdout(StringIO()) as output:
            builder()
        text = "\n".join(s.rstrip() for s in output.getvalue().splitlines()).rstrip() + "\n"
        dest = ROOT / (name + ".md")
        if args.check:
            if dest.read_bytes() != text.encode():
                raise SystemExit(f"Report differs: {dest}")
            print("MATCH", name)
        else:
            dest.write_bytes(text.encode())


if __name__ == "__main__":
    main()
