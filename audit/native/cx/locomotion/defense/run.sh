#!/bin/sh
set -eu
cd "$(dirname "$0")"
sh ./offense.sh
mkdir -p results
engine=${ENGINE:-engine}
bin=$(mktemp)
trap 'rm -f "$bin"' EXIT
"${CXX:-c++}" -std=c++20 -Wall -Wextra -O2 -fno-fast-math -ffp-contract=off -I"$engine/include" defense.cpp "$engine/src/motion.cpp" -o "$bin"
"$bin" "$engine/rules/physical-v2.txt"
python3 aggregate.py
