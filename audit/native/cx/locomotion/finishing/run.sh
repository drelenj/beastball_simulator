#!/bin/sh
set -eu
cd "$(dirname "$0")"
mkdir -p results
dir=$(mktemp -d)
trap 'rm -rf "$dir"' EXIT
"${CXX:-c++}" -std=c++20 -ffunction-sections -fdata-sections -Wl,--gc-sections -ffp-contract=off -fno-fast-math -O2 -Iengine/include finish.cpp engine/src/*.cpp -o "$dir/play"
"$dir/play"
