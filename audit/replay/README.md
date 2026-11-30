# Replay export + 3D visualizer

- `beastball_visualizer.html`: Neon's Three.js replay visualizer (owner-supplied, 29 Nov 2026) with one change by Claude:
  player labels use `names` from the replay file when present.
- `export_replay.py`: runs a real Native match (FINAL = E1 + Archer rebuild + C4 + C5, Garvian-Ala seed 1) and writes the
  visualizer's extended frame format (players with role / frozen / carrier, score, arrows, filtered events, names).
  Run from a checkout of `codex/blitz-1-data` (7360932) with PYTHONPATH at the repo root:
  `python3 export_replay.py <ratings-0.4.xlsx> out.json 100 1` (every_ms, periods). Period 1 at 100 ms is about 23 MB;
  the delivered file was thinned to 200 ms and stripped of fields the viewer infers (about 4.6 MB).
- Names come from `native.nbl_roster.load_nbl_workbook(...)[team].display_players`.
