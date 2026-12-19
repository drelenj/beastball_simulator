#!/usr/bin/env bash
# Run from the root of a full clone. The first commit is the
# observer-only replay, followed by the two hand-only P1 controls.
set -euo pipefail
mkdir -p "${1:?output directory}"
out=$(cd "$1" && pwd)
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
for name in before schedule palms unpriced rigid final; do
  case "$name" in
    before) rev=875bf7c7 ;;
    schedule) rev=ec112b88 ;;
    palms) rev=e77fa337 ;;
    unpriced|rigid) rev=c3644412 ;;
    final) rev=HEAD ;;
  esac
  dir=$work/$name
  mkdir -p "$dir"
  git archive "$rev" engine | tar -xf - -C "$dir"
  if [[ "$name" == unpriced ]]; then
    # Restore only the CX-6E path price and omit the new time loss.
    git show 2802a40c:engine/src/navigation.cpp > "$dir/engine/src/navigation.cpp"
    sed -i 's/o.score.value -= o.recovery_cost;/o.recovery_cost=0;/' "$dir/engine/src/specialists.cpp"
  fi
  cmake -S "$dir/engine" -B "$dir/build" -DCMAKE_BUILD_TYPE=Release
  cmake --build "$dir/build" --target cx_decide --parallel 2
  args=("$dir/build/cx_decide" "$dir/engine/rules/section13.txt" "$dir/engine/rules/epv-v1.txt" "$out/$name")
  if [[ "$name" == final ]]; then
    "${args[@]}"
  elif [[ "$name" == unpriced || "$name" == rigid ]]; then
    CX_FAST_ONLY=1 "${args[@]}" plays
    if [[ "$name" == rigid ]]; then
      CX_FAST_ONLY=1 "${args[@]}" p1
    fi
  else
    CX_FAST_ONLY=1 "${args[@]}" p1
    if [[ "$name" == before ]]; then
      CX_FAST_ONLY=1 "${args[@]}" plays
      for file in P1 plays; do
        git show "2802a40c:audit/native/cx/decisions/$file.csv" | cmp - "$out/before/$file.csv"
      done
    fi
  fi
done
python3 engine/tests/decision/catch_report.py "$out"/{before,schedule,palms,unpriced,rigid,final,cx6f}
python3 engine/tests/decision/report.py "$out/final" --gate
