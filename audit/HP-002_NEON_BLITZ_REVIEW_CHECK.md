# HP-002: Neon's blitz review, checked (Claude, 28 Nov 2026)

- Keeper save drop: CONFIRMED in soak data (box saves / faced: A6 soak 33.3%, E1 soak 22.4%, shots faced 48.5 vs 46.9).
  The Garvian-Ala ladders RB-3.35-3.38 stayed 27-31% (box) through R3; RB-3.39 tables have no Keeper rows. Cause open.
- Play clock: CONFIRMED rise (A6 1.1 -> E1 5.9 per team per game; possession end reason "possession_expiry" 5.8).
  Candidates: 3 tackles under one 30 s play clock (canon interaction) or edge-control stalls. Open.
- edge_control.update turn-away: CONFIRMED logic: diameter = 2 v^2 / turning is computed whenever the request opposes
  the velocity; at 20 m/s it is about 70 m, so the near-edge early exit never fires and `opposite` is set for any edge
  within 70 m on the short-turn side, i.e. almost anywhere on a 100 m field.
- Stretch: RB-3.39 E1 raised stretch starts 0.6 -> 10 per team per game with stretch goals unchanged (0.4 -> 0.6).
- turnovers.boundary_risk segments (aim -> stop): PLAUSIBLE (the aim-to-stop segment is not a planned trajectory).
- gate_contact chasing a pre-release course: PLAUSIBLE.
- Catch capacity exponent 3.6 with the 8th-power cutoff: CONFIRMED earlier (lead's RB-3.33 review table: at 55 m/s
  security is 13% at Catching .60, 63% at .65, 97% at .70).
- Physical rating scaling (roster.py): owner canon sets the speed band (1.25x fastest/slowest); not a blitz target.
