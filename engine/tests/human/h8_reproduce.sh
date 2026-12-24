#!/usr/bin/env bash
# From repository root, with full git history and a new absolute scratch path W.
set -euo pipefail
[[ $W = /* && ! -e $W ]] || { echo 'Use a new absolute scratch directory W'; exit 1; }
mkdir "$W"
export W PYTHONDONTWRITEBYTECODE=1
unset CX_ARM CX_EXTRA CX_H8_TRACE CX_REFERENCE
run=engine/tests/human/h8_run.sh
build_variant() {
    local version=$1 source=$2
    mkdir "$W/$version-src"
    git archive "$source" engine | tar -x -C "$W/$version-src"
    if [[ $version == receiver ]]; then
        git show 5d365ae33:engine/src/delivery.cpp > "$W/$version-src/engine/src/delivery.cpp"
    fi
    cmake -S "$W/$version-src/engine" -B "$W/$version" -DCMAKE_BUILD_TYPE=Release -DCX_PYTHON=OFF
    cmake --build "$W/$version" -j2 --target cx_decide cx_minute
}
build_variant basebin 5d365ae33
build_variant review-bin 4cdbd1cd
build_variant receiver HEAD
build_variant final-bin HEAD
cmake --build "$W/final-bin" -j2 --target cx_h8_range
cp "$W/final-bin/cx_h8_range" "$W/envelope"
bash "$run" basebin base lead cal pl2 TL1 T2 TL2S solo newTL1 newT2 newTL2S fresh
CX_H8_TRACE=1 bash "$run" review-bin review dev gate
CX_H8_TRACE=1 bash "$run" review-bin sample live fit
# Rebuild the fitted file in scratch and compare it to the checked-in prior.
python - "$W" <<'PY'
import os, sys
from pathlib import Path
sys.path.insert(0,'engine/tests/human')
from h8 import data,fit
prior=Path('engine/rules/reception-v1.txt').resolve()
os.chdir(sys.argv[1])
Path('engine/rules').mkdir(parents=True)
fit(data('sample','fit'))
assert prior.read_text()==Path('engine/rules/reception-v1.txt').read_text()
PY
bash "$run" receiver rx gate
CX_H8_TRACE=1 bash "$run" final-bin final dev gate pl2 live fresh
bash "$run" final-bin final newTL1 newT2 newTL2S solo cal
for p in 85 100; do
    arm=$(python -c "print($p/100)")
    CX_ARM=$arm bash "$run" review-bin "arm$p" gate
    CX_ARM=$arm bash "$run" final-bin "final$p" gate
done
for i in 1 2 3; do
    for b in basebin final-bin; do
        for fixture in base front; do
            "$W/$b/cx_minute" engine/rules/section13.txt engine/rules/epv-v2.txt "$W/$b-$fixture-$i.csv" "$fixture" 2
        done
    done
done
python engine/tests/human/h8_tables.py
