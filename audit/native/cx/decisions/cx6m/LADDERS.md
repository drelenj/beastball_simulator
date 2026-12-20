# OWNER BRIEFING

1. I ran the same passing exercise with and without the fitted loose-ball table, then tested live passing against defenders and tackling across a rating grid.
2. The four drills run without placeholder opponents. There are 12 replays per drill, with gaze and timed decisions.
3. Neither passing gate passed. At even ratings the first tackler missed on 33 of 56 committed trials. The body gate remains open.
4. No equipment or rule change was used. The floating-hands result is a separate measurement.
5. Review the individual misses alongside the [trial definitions](METHODS.md) before changing sport rules.

## Passing

The control and fit use identical starts and all the M motor changes. The EP table for loose play is the only difference. Of the 107 PL1 starts producing a throw under both tables, 106 changed at least one recorded choice or launch field. The other fitted trial had no release. Times in the table are median predicted decision-to-arrival time, including delay and windup.

|PL1 route|Control completed|Fitted completed|Reachable, control → fitted|Time in seconds|Speed in m/s|Downfield aim from start, m|
|---|---:|---:|---:|---:|---:|---:|
|Stationary|12/36|21/35|24 → 26|0.86 → 1.68|37.77 → 21.48|15.50 → 16.35|
|Led|7/36|18/36|10 → 22|2.78 → 1.73|43.93 → 34.37|42.88 → 38.44|
|Timed|10/36|15/36|10 → 21|2.62 → 1.73|42.86 → 33.92|52.51 → 38.39|
|All|29/108|54/107|44 → 69|2.44 → 1.73|42.82 → 31.18|32.78 → 31.77|

|Fitted exercise|Starts|No release|Intended reachable|Completed|Intercepted|Loose|Direct out|
|---|---:|---:|---:|---:|---:|---:|---:|
|PL1|108|1|69/107|54/107|0|53|0|
|PL2 2v1|108|6|76/102|56/102|0|46|0|
|PL2 3v2|108|8|82/100|59/100|0|41|0|
|PL2 both|216|14|158/202|115/202|0|87|0|

Routes specify the starting job. After the warning a receiver may pursue a different spot. A completion to another teammate would count for the team. Every fitted completion went to the intended player. See [paired choices](choices_PL1.csv), [PL1](PL1.csv) and [PL2](PL2.csv) including the distance splits.

## Tackling

|Exercise|Trials|Committed|Credited in those|Rate|All tackles|No commitment|Both committed|Concurrent|
|---|---:|---:|---:|---:|---:|---:|---:|---:|
|TL1 even 0.7|84|56|23|41.07%|24|28|—|—|
|TL1 full grid|756|475|176|37.05%|194|281|—|—|
|TL2 even 0.7|84|62|35|56.45%|41|22|38|15|

|Miss classification|TL1 even|TL1 full|TL2|
|---|---:|---:|---:|
|Approach|20|195|13|
|Evasion|7|20|6|
|Wrap|3|58|4|
|Drive|0|4|0|
|Grip lost|2|15|4|
|Other collision|1|7|0|

|Tackling minus Evasion|−0.6|−0.5|−0.4|−0.3|−0.2|−0.1|0|0.1|0.2|0.3|0.4|0.5|0.6|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|Tackles/committed|1/4|10/20|11/32|11/36|11/44|27/59|39/112|21/51|12/40|14/31|9/22|6/16|4/8|

[TL1](TL1.csv) and [TL2](TL2.csv) give the breakdown by separation, rating pair and gap. Zero gap includes all equal pairs. The gaps have unequal sample sizes. The two smallest denominators are four and eight.

## Hands

[All 108 selected wrist-only forearm losses](forearms.csv) used identical launch rows. Of those 108, 73 were reachable under CX-6L and 72 under M. Forearm-first counts were 108 in the original wrist-only comparison, 56 on the L receiver paths and 41 on M. Window entries rose from 11 to 19 and secures from 11 to 19 in the two replays. This test selects prior failures and is separate from the gate.

In the [median-body cell](builds.csv), 823/1,311 reachable throws were secured. Overall completion was 823/1,800. First solid body contact was 49.11%, forearm-first 6.28%, back or edge 3.56%, and window entry 45.83%. [Floating hands](FH.csv) secured 1,618/1,800 at 0.7 on those launches, a 44.17 percentage point gap against overall completion. The grid runs 3,720 body trials and 26,040 floating-hand trials. All 12,600 independent CX-6K fixed-release floating-hand rows matched across the seven ratings.

## Clips

Each folder contains twelve seed-named clips plus a scan in its parent directory. All four sets are plain JSON. See [PL1](PL1/replays), [PL2](PL2/replays), [TL1](TL1/replays) and [TL2](TL2/replays).
