import { runHeadless, defaultSettings, TEAMS } from '/home/claude/arcadecheck/sbbfix/src/engine/match';
import { summarize } from '/home/claude/arcadecheck/sbbfix/scripts/summary';
const names = TEAMS.map((t: any) => t.franchise); const N = Number(process.argv[3] || 8);
const acc: any = { pts: 0, poss: 0, passAtt: 0, passComp: 0, shots: 0, goals: 0, ints: 0, drops: 0, handoffs: 0, tackles: 0, carryPts: 0, thrownPts: 0, tov: {} as any, possSec: 0 };
for (let g = 0; g < N; g++) {
  const e: any = runHeadless(names[(2 * g) % 26], names[(2 * g + 7) % 26], defaultSettings(1000 + g));
  const s: any = summarize(e);
  for (let t = 0; t < 2; t++) {
    acc.pts += s.score[t]; acc.poss += s.possessions[t]; acc.possSec += s.possSeconds[t];
    const p = s.perTeam[t]; acc.passAtt += p.passAtt; acc.passComp += p.passComp; acc.shots += p.shots; acc.goals += p.goals; acc.ints += p.interceptions; acc.drops += p.drops; acc.tackles += p.tackles;
    acc.carryPts += s.breakdown[t].carry; acc.thrownPts += s.breakdown[t].thrown;
    for (const [k, v] of Object.entries(s.turnoverTypes[t])) acc.tov[k] = (acc.tov[k] || 0) + (v as number);
  }
  acc.handoffs += s.tally.handoffs;
}
const tg = 2 * N, f = (x: number) => +(x / tg).toFixed(1);
console.log(JSON.stringify({ teamGames: tg, points: f(acc.pts), possessions: f(acc.poss), secPerPoss: +(acc.possSec / acc.poss).toFixed(1), passAtt: f(acc.passAtt), passesPerPoss: +(acc.passAtt / acc.poss).toFixed(2), completion: +(acc.passComp / acc.passAtt).toFixed(3), handoffs: f(acc.handoffs), shots: f(acc.shots), carryPts: f(acc.carryPts), thrownPts: f(acc.thrownPts), tackles: f(acc.tackles), interceptions: f(acc.ints), drops: f(acc.drops), turnovers: Object.fromEntries(Object.entries(acc.tov).map(([k, v]: any) => [k, f(v)])) }));
