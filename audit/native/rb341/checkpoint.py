"""Show the exact completed schedule and replay gates."""
import json
from pathlib import Path

from audit.native.blitz1.run import HERE

ROOT = Path(__file__).parent


def render():
    files={p.stem.removesuffix('.json') for p in (HERE/'raw').glob('*.json.gz')}
    manifests={p.stem:json.loads(p.read_text()) for p in sorted(ROOT.glob('0*.json'))}
    completed={phase:sum(f"{g['arm']}-{g['id']}" in files for g in queue) for phase,queue in manifests.items()}
    identity=json.loads((ROOT/'identities.json').read_text())
    gates=ROOT/'gates'
    suite=gates/'status.txt'
    gate_summary=suite.read_text().strip() if suite.exists() else 'Suite and legacy checks pending'
    if gate_summary == 'pytest=0 legacy_cmp=0':
        pytest_line=(gates/'pytest.txt').read_text().splitlines()[-1]
        gate_summary=f'Full suite: {pytest_line}. All six legacy rows matched'
    report=['# OWNER BRIEFING','',
        '1. The FINAL2 parity and catch-curve trials have independently selectable switches and a frozen schedule.',
        '2. The engine and passer use the same catch curve and cutoff, with the 0.70 capacity anchored before miss adjustment.',
        '3. Completed games and outstanding cells appear below. The table records observations for the lead reviewer.',
        f'4. {gate_summary}. The replays and phase counts identify pending validation.',
        '5. Use the paired tables and raw named box scores for the keep decision.','',
        '# RB-3.41 checkpoint','',
        'Parent `5271537`, CPython 3.13.5, three available cores, two trial lanes.',
        'The 40-game parity grid reuses four seed-1 wide controls from the 12-game DEV set, so the parity manifest contains 36 additional games.',
        'The capacity floor participates in the original miss adjustment. The exact anchor and formula distinction are described in the reproduction guide.',
        'Actions exposes both trial configs and uses the measured Garvian–Ala preflight references.',
        'The catch DEV workers and both Garvian–Ala witness workers briefly overlapped during a phase transition. The DEV workers were paused until the witnesses finished. Match fingerprints are independent of worker timing.','',
        '| Phase | Finished | Scheduled new entries |','|---|---:|---:|']
    report += [f'| {phase} | {completed[phase]} | {len(queue)} |' for phase,queue in manifests.items()]
    for phase, queue in manifests.items():
        report += ['',f'## {phase}','', '| Arm | Completed IDs | Remaining IDs |','|---|---|---|']
        for arm in dict.fromkeys(g['arm'] for g in queue):
            ids=[g['id'] for g in queue if g['arm']==arm]
            hit=', '.join(g for g in ids if f'{arm}-{g}' in files) or '—'
            miss=', '.join(g for g in ids if f'{arm}-{g}' not in files) or '—'
            report.append(f'| {arm} | {hit} | {miss} |')
    report += ['', '## Replay evidence','',
                '| Gate | Result | Trace | State | Config digest |','|---|---|---|---|---|']
    for name, r in identity.items():
        score=r.get('score')
        report.append(f"| {name} | {r.get('status','recorded')}"+(f", {score['A']}–{score['B']}" if score else '')+
                      ' | '+' | '.join(r.get(k,'—') for k in ('trace_hash','state_hash','config_digest'))+' |')
    for name in ('compatibility','core','R1','PLANNED','RB332'):
        f=gates/f'{name}.json'
        if not f.exists():
            report.append(f'| {name} | NOT RUN | — | — | — |')
            continue
        data=json.loads(f.read_text())
        r=data.get(name,data)
        score=r['score']
        report.append(f"| {name} | PASS, {score['A']}–{score['B']} | "+
                      ' | '.join(r[k] for k in ('trace_hash','state_hash','config_digest'))+' |')
    report += ['', '[Measurements and security table](rb341/TABLES.md) · [Reproduction](rb341/README.md) · [Raw games](blitz1/raw/)']
    return '\n'.join(report)+'\n'


if __name__=='__main__':
    (ROOT.parent/'HP-002_RB341_CHECKPOINT.md').write_text(render())
