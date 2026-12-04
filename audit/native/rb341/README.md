# RB-3.41 trial reproduction

The engine base is `5271537`. Use CPython 3.13.5 and the ratings 0.4 workbook. The workbook sha256 is `47b48af7a19035428d517582370fa1782b542980c783edf3dfb20619cf437fba`.

```bash
export PYTHONPATH="$PWD${PYTHONPATH:+:$PYTHONPATH}"
book=audit/native/soak/ratings-0.4.xlsx
sha256sum "$book"
bash audit/native/rb341/run.sh "$book" 2
python3.13 -m audit.native.rb341.report "$book"
git fetch origin soak-results/FINAL2-47190760661
python3.13 -m audit.native.rb341.verify
bash audit/native/rb341/history.sh "$book"
```

The second argument sets the number of lanes. The default is available CPU cores minus one, with a minimum of one. Each phase finishes before the next starts. The third argument optionally picks a starting phase, for example `03`. The trial checks existing records against the current roster digest, teams and seed before reuse. Every match launches in a fresh interpreter. Shard assignment and worker count never enter the config or match seed. Use the same lane count for all workers sharing a queue at one time.

Part A shares the four FINAL2 wide seed-1 controls from the DEV run. Its second seed uses the same frozen teams, sides and strength estimates. The group reset changes only the selected ratings for the stronger franchise, using league means by roster position.

The C6a implementation applies the original miss factor to the entire anchored capacity. The supplied shorthand places the 400-unit floor outside the miss factor, while the actual baseline multiplies it too. Applying the original miss factor retains exact anchor intent and leaves the out-of-reach zero-capacity limit intact. The C6b exponent also controls handoff security. The receiver-safe speed uses the same capacity and analytically inverts the selected exponent at 90% security.

The four matching archived FINAL2 soak games carry named box scores and exact identity references. Fresh replays collect the boundary, stretch, shots and Archer witnesses omitted by the soak records. The verifier compares their scores and hashes against the archive. Fetch the pinned soak branch to reproduce the archive checks.

No league soak is started by these commands.
