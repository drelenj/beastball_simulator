"""Render the signed-off measurement snapshot from raw evidence and explicit scope notes."""
import argparse
import gzip
import json
from collections import Counter
from .run import HERE


def render():
    meta=json.loads((HERE/'checkpoint-notes.json').read_text())
    gates=json.loads((HERE/'gates/summary.json').read_text())['gates']
    labs=json.loads((HERE/'labs.json').read_text())
    decisions=json.loads((HERE/'kept.json').read_text())
    profiles=json.loads((HERE/'profiles.json').read_text())
    prof=profiles['+'.join(['ARCHERY',*decisions])]
    raw={}
    for path in sorted((HERE/'raw').glob('*.json.gz')):
        r=json.loads(gzip.decompress(path.read_bytes()))
        raw[(r['arm'],r.get('id',r.get('game_id')))]=r
    out=['# OWNER BRIEFING','']
    for i,line in enumerate(meta['briefing'],1):
        out.append(f'{i}. {line}')
    out+=['','# BLITZ-1 checkpoint','',f"Branch `codex/blitz-1`. Base `{meta['parent']}`. Engine `{meta['engine']}`. CPython 3.13.5.",
          '', '| Phase or candidate | Status | Match evidence and disposition |','|---|---|---|']
    out.extend('| '+' | '.join(row)+' |' for row in meta['status'])
    out+=['','## Diagnoses and owner questions','']
    out.extend('- '+s for s in meta['diagnoses'])
    out+=['']
    out.extend('- '+s for s in meta['questions'])
    out+=['','## Archer labs','',
          '| Decision owner | Rating | Symmetric carrier share of strikes | Symmetric strike share | Best-pick rate, separate unequal-value menu |',
          '|---|---:|---:|---:|---:|']
    for r in labs['symmetric']:
        out.append(f"| {r['owner']} | {r['rating']:.2f} | {100*r['carrier_share']:.2f}% | {100*r['shoot_share']:.2f}% | {100*r['best_pick']:.2f}% |")
    p=labs['period']
    out+=['',f"{p['n']} synthetic regulation periods, 25 opportunities each. The first two minutes used {p['first_2_min_share']:.2%} of available points. By period end the lab used {p['used_share']:.2%}.",
          '',(HERE/'LEAGUE.md').read_text().strip(),'',(HERE/'TABLES.md').read_text().strip(),
          '','## Replay gates','',
          '| Gate | Status | Result |','|---|---|---|']
    for name,v in gates.items():
        score=v.get('score')
        status=v.get('status','TESTED' if score else 'NOT RUN')
        result=(f"{score['A']}–{score['B']}, trace `{v['trace_hash']}`, state `{v['state_hash']}`, config `{v['config_digest']}`" if score else
                v.get('last_line',f"{v['rows']} rows identical" if 'rows' in v else '—'))
        out.append(f'| {name} | {status} | {result} |')
    out+=['', 'The E1 identity was replayed in this build before the C4 and C5 opt-in changes. The Archer-only Garvian–Ala game ran before C5. Both later candidates are off in that config. The full suite, its compatibility game and the six bounded legacy guards ran on the final engine source. A fresh post-C5 E1 full-game replay remains outstanding.']
    out+=['',(HERE/'REMAINING.md').read_text().strip(),'','## Completed runs','',
          '| Arm | Games | IDs | CPU seconds, total |','|---|---:|---|---:|']
    for arm in sorted({a for a,g in raw}):
        group=[(g,r) for (a,g),r in sorted(raw.items()) if a==arm]
        out.append(f"| {arm} | {len(group)} | "+', '.join(g for g,r in group)+f" | {sum(r['cpu_s'] for g,r in group):.1f} |")
    out+=['','Each completed game includes named player and team ledgers as JSON and CSV. The pinned historical inputs, fixed team draw, raw events, paired estimators and reproduction commands are under `audit/native/blitz1/`. Run `offline.sh` with the ratings 0.4 workbook to check the frozen outputs.',
          '',f"Evidence commit `{meta['evidence']}`.",f"FINAL config digest for Garvian–Ala `{prof['digest']}`.",
          'FINAL uses E1 with these additional switches: '+', '.join('`'+s+'`' for s in prof['config']['rb333'] if s.startswith('blitz_'))+'.',
          'Full rb333 switch order: '+', '.join(prof['config']['rb333'])+'.']
    return '\n'.join(out)+'\n'


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--check',action='store_true')
    args=p.parse_args()
    path=HERE.parent/'HP-002_BLITZ1_CHECKPOINT.md'
    report=render()
    if args.check:
        assert path.read_text()==report
    else:
        path.write_text(report)
