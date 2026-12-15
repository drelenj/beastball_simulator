# RB-3.50d revised evidence

Use this directory for the open-menu experiment. The parent directory's PC8 and EB7 samples, script and tables belong to the earlier specification at 866c6c5. Only its PC7 decision probes, measurements, card cue definitions and offline replay are reused. The revised identity file is authoritative.

## Reproduction

Run from the repository root under CPython 3.13 with the K10 dependencies on PYTHONPATH. The observer records a full match. The CLI replay uses the uninstrumented soak code path. Use an empty output directory for a new experiment since the runner skips existing results.

```sh
export PYTHONPATH="$PWD${PYTHONPATH:+:$PYTHONPATH}"
d=audit/native/atlas50d/revision
bash "$d/run.sh" all
bash "$d/gates.sh"
bash "$d/history.sh" 0
bash "$d/history.sh" 1
m=audit.native.atlas50d.revision
python3.13 -m "$m.pin"
python3.13 -m "$m.recall"
python3.13 -m "$m.dense"
python3.13 -m "$m.report" >"$d/RESULTS.md"
python3.13 -m "$m.ledger" >"$d/LINKS.md"
python3.13 -m "$m.ledger" PC8 1 > /tmp/pc8-1.jsonl
```

## Evidence contract

* Each game has two files. `N.json.gz` stores config, seed, scores, hashes, counters, calls and the true event and resolution streams. `N.choices.gz` stores one JSON array per decision. The common columns are time in ms, actor, active restart ID, intent family, target, aim, speed, intent ID, menus and details. Each menu contains the stage, winner and rows. The carrier, pass and finishing rows contain label, motor action, receiver, aim, speed, value, value after error and source. The compact rows on other stages contain label and both values. The parent game supplies the seed and config.
* The carrier details include control age, position, available throw speed, failed-attempt feedback, card and receiver checks. A target row contains ID, frame age, raw distance, nominal speed, arrival margin and co-occurring legacy screens. These are counterfactual diagnostic flags on delivered tracks. They can differ from the actual later projected checks. The script records its own ordered gates. `search` stores endpoint, speed trials, scores, margins and catch estimates or nonconvergence, and the winning shot plan. The full shot grid is deterministic from the constants in throw_search. True identities and outcomes never enter a planning input.
* The original PC7 observer ran first, before changes to the engine. It retained intent IDs at carrier menus and targeted releases. Revised records also retain all intent IDs, target coordinates, material, heights, freeze list, additional restart detail and the shot witness. Comparison wall times include these instrumentation differences and contention with tests. Existing PC7 probe files in the parent supply observed positive first predicates. Its missing negative predicates, some clearance failures, untried alternatives and admission-only rejections cannot be inferred exactly. No outcome is imputed to movement-only decisions. The ledger links resolved commands by ID, then release events by time and actor or transfer command. Its terminal event is the next relevant official event, which can be absent.
* `recall.jsonl` retains the original one-receiver screen using capture positions. `recall-envelope.jsonl` expands to multiple receivers and reports conservative projection bounds. `recall-all.jsonl` uses the same 500 decisions and reconstructs projected receiver legality using the handler's Instinct and age. The selection requires at least one fresh non-frozen receiver outside the raw zone screen. All fresh non-frozen receivers there are checked. No changed decision is replayed forward. `dense.jsonl` counts valid trajectories for all five speeds and three catch heights or five central shot heights. The motor supplies the pitch for each endpoint. This measures option existence per target, with one goal option per field handler. It cannot establish optimality of the selected arc or rule out other trajectories.
* `RESULTS.md` groups cards by request. The first summary counts the final branch, including scan and ordinary. In the funnel a selection means selecting the named script preference. The comparison includes repeated decisions. An ordinary winner includes a live carry to a card landmark without the premium. The paired unit is the game seed. The ledger's box turnover counter includes scoring restarts, so use the separate end-type table for types. Script gates measure preference availability. Candidate feasibility belongs to the independent search check.

Use `python3.13 -m audit.native.atlas50d.revision.checks` for CHECKS.md. The initial comparison (recall.jsonl) and projection envelope review (recall-envelope.jsonl) are archived exploratory passes. The final scripts reproduce recall-all.jsonl and dense.jsonl. The CL alias has a separate historical pin and is checked independently with `python3.13 -m audit.native.soak.run preflight FINAL2_K10_CL`. The history script runs its current distinct switch tuple under FINAL3_K10.
