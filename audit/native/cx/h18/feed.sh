#!/bin/sh
# Alternative given actions. Identical incoming passes, noise streams and
# appointment times. No runtime policy selects either control.
set -eu
build=${1:-build}
lab=audit/native/cx/h18
where=$(mktemp -d)
trap 'rm -rf "$where"' EXIT
sed -e '/^  void jumps(/,/^  void spots(/s/Style::Over/Style::Touch/g' \
    -e '/^  run(\&Bank::spots/,$d' engine/tests/decision/aerial.cpp > "$where/aerial.cpp"
echo '}' >> "$where/aerial.cpp"
cp engine/tests/decision/abilities.cpp "$where"
patch -s -d "$where" -p0 < "$lab/shoulder.patch"
for action in aerial abilities
do
  c++ -std=c++20 -O3 -DNDEBUG -ffp-contract=off -Iengine/include -Iengine/tests/decision \
    "$where/$action.cpp" "$build/libcx_core.a" -o "$where/$action"
done
"$where/aerial" engine/rules/section13.txt engine/rules/epv-v2.txt "$where/feed"
"$where/abilities" engine/rules/section13.txt engine/rules/epv-v2.txt "$where/shoulder" control
awk -F, 'NR==1 || $3=="catch_release"' "$where/feed/jump.csv" | gzip -n > "$lab/touch.csv.gz"
gzip -n -c "$where/shoulder/clearance.csv" > "$lab/shoulder.csv.gz"
