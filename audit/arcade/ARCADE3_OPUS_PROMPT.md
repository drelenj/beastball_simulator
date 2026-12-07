# ARCADE-3 — Update Super Beast Bowl to the current Beastball build and rosters

You are Claude Opus, builder for the Beastball arcade game. DreLen owns Beastball and is the only one who decides canon and ACCEPTS work. The arcade is a separate TypeScript game, not the simulator: arcade results are never simulator evidence.

## Repositories
- Arcade: github.com/drelenj/Super-Beast-Bowl, folder `arcade_claude/` (TypeScript + Vite + Canvas 2D; README.md has every command). It was last updated 22 Nov 2026 against Rulebook 1.0 and the 16 Nov rulings (`docs/RULE_MATRIX.md`, 115 rule tests). Pushing to `main` deploys GitHub Pages (drelenj.github.io/Super-Beast-Bowl), so work on a branch named `claude/arcade-3` and do NOT push or merge to `main` until DreLen approves.
- Simulator (source of truth, read only): github.com/drelenj/beastball_simulator, branch `codex/rb-3-46c` @ 78e57427ed80037f6058e281e3b16f08a5ac3833. Its default league configuration FINAL3_K10 is the current build. Read the rules from the code, not from memory: `native/rulebook/config.py`, `audit/native/soak/run.py` (CONFIGS, FINAL3), `native/rules.py`, `native/rulebook/*.py` (formation, plays, handoff_block, archery, discipline, period_start), `native/blitz_archery.py`, `native/contact_layer.py`, `native/play_options.py`, `native/prism_core.py`, and `audit/native/TECHNICAL_CHANGELOG.md`.
- Rosters: github.com/drelenj/beastball_simulator, branch `claude/hp002-audit`, file `audit/rosters/NBL_2026-27_Opening_Night_Rosters_ratings-0.4_overall-trials_keepers-10ft.xlsx` (sha256 6b68219a33627e9bf9944b99d2d73b29f9826cac7f4b2104fa39a4fdc5e46ed5; check it). Sheets include `All 712 Players`, `Player Ratings`, team sheets and `Method & Canon`.

## Current canon to bring in (verified from the FINAL3_K10 config; confirm each in the code)
1. Teams: 11 field players + 1 Keeper + 1 Archer per side (the arcade has 10 field players).
2. 3 tackles per possession; the possession ends on the third (the arcade has 2). 30 s play clock carries through tackles; fresh after a score or turnover; expiry is a turnover.
3. Banded scoring (canon for now): carry goal 7; thrown goals by release distance 2 (under 10 m), 3 (10–20 m), 4 (20 m+); half goal 1; full-goal award 3; own goal 2.
4. Archer: draw-aim-release cycle scaled by his ratings; 5 arrows per possession; freeze points per period from one shared pool, 5 in regulation periods and 3 in overtime; a ball-carrier freeze costs 2 points, an off-ball freeze 1 (replaces 15 arrows / 5 freezes per possession).
5. Keepers: league Keepers normalized around 10 ft with exact ratings and reach/mass ratios kept (from the workbook); generic Keepers stand exactly 10 ft (3.048 m). Keeper Zone 20 m; 5 s own-zone residence limit.
6. Scrimmage (football style): straight-back snap to a designated receiver; the tackled carrier snaps with the tackler across from him; ball at y = 50 with the spot setting only x; 5 m neutral zone (20 m at the snap-40 start). Nobody may cross into the neutral zone until the snap has travelled 5 m. At snap initiation no offensive player other than the snapper and receiver may be in the snap lane (pre-snap motion elsewhere is legal). Players may line up inside a Keeper Zone; its clock starts only once players can legally move after the snap.
7. Boundaries: a carrier stays in bounds until part of his body touches the surface out of bounds (the ball over the line in his hand is not out). The end line works like the sideline for carriers, except inside the goal mouth, where the ball breaking the plane is a carry goal.
8. Movement: top speed = 44.704 m/s × speed rating; all physical and skill performance comes from ratings, with no position-only constants.
9. Rotation: planned minutes (coach plan) with energy fallback (out at 0.60, back at 0.75).
10. Contact layer, ON by default (owner ruling 6 Dec 2026): sustained blocking (a pushing contest per blocker–defender pair; outcomes stalemate, drive back, overpowered, shed; defender sheds by rip, swim or spin, or fights through or disengages); lane plays and lane reading (carrier runs the open gap); a quick game (short routes, early led pass); carrier contact choices dodge / run through / brace; defender choices contain / drive / hit-stick; off-ball push / stab / hip-jockey / avoid within the legal band (below the neck, above the hip; no pulling or gripping); the carrier reacting to a visible Archer draw (cut, hand off or pass). Port the behaviour faithfully in spirit; you cannot import the Python. Decisions read what the athlete perceives, and ratings change decision quality, never tendency (a better rating chooses better; it does not choose more often).

Anything you find in the code that differs from this list wins over the list; report it. Anything canon does not settle goes in `docs/ARCADE3_CANON_QUESTIONS.md` with the arcade default you chose; never invent canon silently.

## Rosters
- Rebuild `data/rosters.json` from the workbook above with `scripts/build_roster.py` adapted to its columns. Keep validation strict and failing loudly.
- Use the workbook's canon ratings (physical, technical, cognitive, ratings version 0.4) wherever the arcade has a matching rating. Drop the ARCADE-DERIVED tech-1.0 values wherever a canon rating now exists, and keep a derived value only where none does, labelled as such.
- Show the interim Overall "OVR 0.422" as the player's Overall; keep the Opening-day OVR as a secondary field.
- Use the workbook's heights, masses, reach and Keeper heights unchanged.
- Check `data/roster_overrides.json` (Kamasi Sinella) against the workbook. Keep an override only if the workbook lacks the canonical value, and report it.
- 26 franchises, 2 Keepers and 2 Archers each. Report any roster the build rejects.

## Process
1. Read first. Produce `docs/ARCADE3_DELTA.md`: every rule, constant and behaviour where the arcade differs from FINAL3_K10, with the simulator file and line that proves it. Send that to DreLen before large code changes.
2. Implement on `claude/arcade-3`. Update `docs/RULE_MATRIX.md` and add rule tests for every changed rule (3 tackles, carry 7, Archer budget, snap hold and snap lane, Keeper Zone lining-up, carrier boundary and end line, 11 field players).
3. Keep determinism (same seed, same match), phone, keyboard and gamepad controls, Human vs AI, AI vs AI and Human vs Human modes. Difficulty may change AI reaction time and decision noise only, never a rating.
4. Gates: `npm run typecheck`, `npm run lint`, `npm test`, `npm run build`, and the smoke, browser, touch and catch checks from the README (Playwright, headless). Run `npm run stats` (20 AI vs AI matches) and report points per team, possessions, scoring split and turnovers by type. These are arcade numbers, not simulator evidence.
5. Report starting with an OWNER BRIEFING in plain English (1 accomplished, 2 what the game can do now, 3 not done or unproven, 4 blocking, 5 recommended action). Then the delta table, gate results, the stats, screenshots, and the open canon questions. Use DESIGN COMPLETE / IMPLEMENTED / TESTED; only DreLen ACCEPTS.
