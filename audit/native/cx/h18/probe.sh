#!/bin/sh
# Supplementary measurement. Run from the repo root against the local
# Release build. Only the private copies below are instrumented.
set -eu
build=${1:-build}
lab=audit/native/cx/h18
where=$(mktemp -d)
trap 'rm -rf "$where"' EXIT
if [ "${2:-all}" != palms ]; then
cp engine/tests/decision/given.cpp engine/src/engagement.cpp "$where"
patch -s -d "$where" -p0 < "$lab/probe.patch"
c++ -std=c++20 -O3 -DNDEBUG -ffp-contract=off -Iengine/include -Iengine/tests/decision \
  "$where/given.cpp" "$where/engagement.cpp" "$build/libcx_core.a" -o "$where/probe"
"$where/probe" > "$lab/outer.csv"
fi
cp engine/tests/decision/abilities.cpp "$where"
for tag in palm descent
do
  patch -s -d "$where" -p0 < "$lab/$tag.patch"
  c++ -std=c++20 -O3 -DNDEBUG -ffp-contract=off -Iengine/include -Iengine/tests/decision \
    "$where/abilities.cpp" "$build/libcx_core.a" -o "$where/test"
  "$where/test" engine/rules/section13.txt engine/rules/epv-v2.txt "$where/$tag" control
  if [ "$tag" = palm ]
  then
    "$build/cx_abilities" engine/rules/section13.txt engine/rules/epv-v2.txt "$where/plain" control
    cmp "$where/palm/clearance.txt" "$where/plain/clearance.txt"
    tag=palms
    gzip -n -c "$where/palm/clearance.csv" > "$lab/$tag.csv.gz"
  else
    gzip -n -c "$where/$tag/clearance.csv" > "$lab/$tag.csv.gz"
  fi
done
