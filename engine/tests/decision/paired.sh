#!/usr/bin/env bash
# Run from the repository root in a full clone. Use the current D10
# observer, including tick-start posture, for each historical policy.
set -eu
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
out=${1:?output directory}
mkdir -p "$out"
for stage in before interception receivers preprice combined; do
  dir="$work/$stage"
  mkdir -p "$dir"
  cp -R engine "$dir/engine"
  case "$stage" in
    before|interception)
      rev=846046ed
      if test "$stage" = before; then rev=c2d69e8b; fi
      for file in menu.cpp menu.hpp delivery.cpp navigation.cpp specialists.cpp; do
        git show "$rev:engine/src/$file" >"$dir/engine/src/$file"
      done
      if test "$stage" = before; then
        # The original motor has no between-decision corrections.
        echo 'void cx::decision::Motor::track(const cx::prism::AthleteView &,const cx::decision::League &,cx::Tick){}' >>"$dir/engine/src/specialists.cpp"
      fi
      ;;
    preprice)
      git show ad1f13b5:engine/src/delivery.cpp >"$dir/engine/src/delivery.cpp"
      ;;
    receivers)
      git show 846046ed:engine/src/navigation.cpp >"$dir/engine/src/navigation.cpp"
      ;;
  esac
  # Only play replays use the archived policies. The new low-body
  # assertions intentionally require the combined navigation policy.
  cmake -S "$dir/engine" -B "$dir/build" -DCMAKE_BUILD_TYPE=Release
  cmake --build "$dir/build" --target cx_decide -j2
  CX_FAST_ONLY=1 "$dir/build/cx_decide" engine/rules/section13.txt engine/rules/epv-v1.txt "$out/$stage" plays
done
CX_FAST_ONLY=1 "$dir/build/cx_decide" engine/rules/section13.txt engine/rules/epv-v1.txt "$out/combined" k1
python3 engine/tests/decision/live_report.py "$out"/{before,interception,receivers,preprice,combined,tables}
cp "$out/preprice/predictions.csv" "$out/tables/preprice_predictions.csv"
