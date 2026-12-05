# OWNER BRIEFING

1. **IMPLEMENTED** the owner’s 10 ft Keeper workbook as the default for current league runs, with the shared generic Keeper body taken from the new role medians.
2. Native can run `FINAL2_K10`, preflight it on the new workbook, and select the archived workbook explicitly for reproducibility.
3. **TESTED** the workbook, generic bodies, no-workbook legacy profiles and old and new seed-1 references. League soak results remain pending.
4. No delivery blocker.
5. For the lead’s league soak, select `FINAL2_K10` and use this branch as the engine ref.

## Source and verification

Parent `6d9567b17a9ae4b2dd69bb19beab14a38853561d` on `codex/rb-3-44-keeper`. RB-3.43a was absent at branch selection. Workbook source `claude/hp002-audit@7a9df43f899a8d252670f77aab0b14660b1754cb`. CPython 3.13.5.
Canonical workbook SHA-256 `6b68219a33627e9bf9944b99d2d73b29f9826cac7f4b2104fa39a4fdc5e46ed5`.
There are 58 changed Keeper rows in All 712 Players and the same 58 in the 26 team sheets. Ratings and non-Keeper data matched cell by cell. The roster differences are body fields and the generator version suffix. The Method & Canon and Morphology Audit notes are the only other differences. Physical Audit still has the original values.
The league height range is 2.790–3.634 m. The height transform agrees with the printed formula within 1 mm and with the independently recomputed unrounded sample SD (0.303648 m) within 0.5 mm. At the recorded new heights the maximum body-scaling residuals are 0.049775 kg mass, 0.000493 m arm span and 0.000496 m standing reach. All fall inside half a displayed unit.

## Generic Keeper

| Height | Mass | Arm span | Engine arm reach | Standing reach |
| ---: | ---: | ---: | ---: | ---: |
| 3.048 m | 260.6 kg | 3.3015 m | 1.65075 m | 3.918 m |

Current control rosters, median lab teams and generic Oracle scenes share this body. A named league Keeper uses his workbook row. An explicit body in an authored scene or an explicit experimental height remains an override. The RB-3.44 sweep scales its override from the selected workbook profile. For the original sweep inputs, pass `--book audit/native/soak/ratings-0.4.xlsx`. Historical DRILL v2 mining and model references explicitly pin the original workbook.

## References

| Book | Score | Trace | State | Config digest |
| --- | --- | --- | --- | --- |
| Historical ratings 0.4 | 57–117 | `06cf5d64f966b8f96843b039a9a6bc4b38ba6a0616d3e4620107488122816c13` | `03a1ac79e138e66620fec645f498709368e95f13ce024ab0f1227bd468ee6015` | `68f98812ba90f84c758c8584c0ced66145421d80260ee35e3a2e8fe44aab88a8` |
| K10 | 52–102 | `9887528b500bb6dbee6d6b785e28ab1e107e8f42e909975a7f3af4358b9cab4b` | `e3042cc1f0f7c100bcf8afa21a6d84bc0dcb2137f03186144bb98b6d36db44a2` | `5961cf051a1dc948decf969a778e863303b23d1ca689f3f6f0b3a4735c5439a0` |

## Gates

| Gate | Result |
| --- | --- |
| a. Full suite | 932 passed, 23 subtests passed in 650.57s (0:10:50) |
| b. Legacy and historical | Six legacy rows matched byte for byte. The historical FINAL2 workbook reproduced 57–117 and the recorded trace |
| c. Determinism | Seed 1 completed in fresh processes using the one-lane and four-lane layouts. Score, trace, state and config digest matched byte for byte. The new CLI preflight also passed |
| d. Workbook | SHA-256, row identities, ratings, height order, unit rounding and three body ratios passed |

## Reproduce

```bash
export PYTHONPATH="$PWD${PYTHONPATH:+:$PYTHONPATH}"
python3.13 -m audit.native.rb345.verify
python3.13 -m audit.native.rb345.reference /tmp/k10-one.json --lanes 1
python3.13 -m audit.native.rb345.reference /tmp/k10-four.json --lanes 4
cmp /tmp/k10-one.json /tmp/k10-four.json
python3.13 -m audit.native.soak.run preflight FINAL2_K10
python3.13 -m audit.native.soak.run preflight FINAL2 --book audit/native/soak/ratings-0.4.xlsx
python3.13 -m native.rulebook.scoring_audit --legacy
python3.13 -m pytest -q b1 native
```
