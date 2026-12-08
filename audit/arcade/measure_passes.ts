import { Engine } from '/tmp/sbb/arcade_claude/src/engine/engine';
import { runHeadless, defaultSettings, TEAMS } from '/tmp/sbb/arcade_claude/src/engine/match';
const rows: any[] = [];
const orig = (Engine.prototype as any).passTo;
(Engine.prototype as any).passTo = function (a: any, r: any) {
  const e = this as any;
  const gx = e.oppGoalX(a.team), dir = Math.sign(gx);
  let nearest = 99, ahead = 99;
  for (const o of e.ath) {
    if (o.team === a.team || o.role === 'archer' || !e.active(o)) continue;
    const d = Math.hypot(o.x - a.x, o.y - a.y); nearest = Math.min(nearest, d);
    const fwd = (o.x - a.x) * dir; if (fwd > -1 && Math.abs(o.y - a.y) < fwd * 0.8 + 3) ahead = Math.min(ahead, d);
  }
  rows.push({ phase: e.phase, snapPass: !!(e.restart && e.restart.kind), hold: e.time - e.holderSince, nearest, ahead, gain: (r.x - a.x) * dir, dist: Math.hypot(r.x - a.x, r.y - a.y), dGoal: Math.hypot(gx - a.x, a.y), snap: e.phase, tc: e.tackleCount });
  return orig.call(this, a, r);
};
const names = TEAMS.map((t: any) => t.franchise);
let poss = 0, games = 0;
const N = Number(process.argv[2] || 4);
for (let g = 0; g < N; g++) {
  const s = defaultSettings(1000 + g);
  const e: any = runHeadless(names[(2 * g) % names.length], names[(2 * g + 7) % names.length], s);
  poss += e.events.filter((v: any) => v.type === 'possession' || v.type === 'restart').length; games++;
}
const q = (arr: number[], p: number) => { const s = [...arr].sort((a, b) => a - b); return s[Math.floor(p * (s.length - 1))]; };
const pct = (f: (r: any) => boolean) => (100 * rows.filter(f).length / rows.length).toFixed(0) + '%';
const hold = rows.map((r) => r.hold);
console.log(JSON.stringify({ games, passes: rows.length, passesPerTeamGame: rows.length / games / 2,
  holdBeforePass_s: { p10: q(hold, .1), median: q(hold, .5), p90: q(hold, .9) },
  passedWithin_0_6s: pct((r) => r.hold < 0.6), passedWithin_1s: pct((r) => r.hold < 1),
  nearestDefender_m_median: q(rows.map((r) => r.nearest), .5),
  passedWithNoDefenderWithin8m: pct((r) => r.nearest > 8),
  passedWithClearLaneAhead_10m: pct((r) => r.ahead > 10),
  passedOpenAndEarly: pct((r) => r.nearest > 8 && r.hold < 1),
  gain_m_median: q(rows.map((r) => r.gain), .5), backwardOrSideways: pct((r) => r.gain < 2),
  passDist_m_median: q(rows.map((r) => r.dist), .5) }, null, 1));
const byPhase: any = {}; for (const r of rows) byPhase[r.phase] = (byPhase[r.phase] || 0) + 1;
console.log('phases', byPhase, 'restart-linked', rows.filter((r) => r.snapPass).length);
