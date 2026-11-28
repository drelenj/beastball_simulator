"""Close the bounded experiment from completed files. Does not launch simulations."""
import gzip
import json
import subprocess
from collections import Counter
from .archive import REFS
from .run import HERE
from .selection import results
from .gatecheck import verify
from .checkpoint import render


def read(path):
    return json.loads(gzip.decompress(path.read_bytes()) if path.suffix=='.gz' else path.read_text())


def close():
    data=[read(path) for path in sorted((HERE/'raw').glob('*.json.gz'))]
    for r in data:
        assert r['invariants']=='passed' and r['status']=='final' and r['restart_completion_ratio']==1.
    nr=Counter(r['arm'] for r in data)
    kept, decisions=results()
    d4=next(d for d in decisions if d['candidate']=='C4')
    suites=verify()['gates']
    meta=read(HERE/'checkpoint-notes.json')
    evidence=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
    meta['evidence']=evidence
    meta['briefing']=[
        f"The branch contains {len(data)} complete match records with named boxes. The Archer rebuild and five opt-in candidates are implemented. {d4['completed']} of the 12 E1/C4 DEV pairs finished.",
        "The new Archer hierarchy and budget ran through regulation. A fixed-state recovery replay resolved a real clock stall in 526 ms. The stretch replay identified repeated extensions after the ball had already crossed wide.",
        f"The current selection is {', '.join(kept) or 'Archer changes only'}. The protected DEV and HOLDOUT results, including empty cells, appear below. No league-wide improvement is established.",
        "Work stopped at the owner’s revised ten-minute deadline. REMAINING.md lists the outstanding trials and historical full-game gates.",
        "Keep the defaults off. Use the recorded decision rule and fixed remaining games before adopting a match-level change."
    ]
    meta['status'][0][2]=f"B4/R3 diagnostic games completed: {nr['B4']}/{nr['R3']}. The archival A6 and E1 analyses use 78 and 77 games respectively."
    for row in meta['status']:
        prefix=row[0].split()[0]
        d=next((d for d in decisions if d['candidate']==prefix),None)
        if d:
            row[2]=f"{d['completed']}/12 full pairs against {d['reference']}. Decision {d['decision']}. Isolated mechanics are tested separately."
            if d['completed']==12:
                row[1]='IMPLEMENTED, TESTED'
        if row[0]=='Phase 3':
            row[1]='TESTED in part' if nr['FINAL'] else 'NOT RUN on fixed sets'
            row[2]=f"{nr['FINAL']} explicitly labeled FINAL records. First-DEV determinism {suites['determinism']['status']}. See the separate Garvian–Ala gate."
    # Summarize the exact common-game ladder just rendered by reduce.
    table=(HERE/'TABLES.md').read_text()
    d1=table.split('## D1 matched Keeper ladder',1)[1].split('Included game IDs',1)[0]
    counts={}
    for line in d1.splitlines():
        cells=[c.strip() for c in line.strip('|').split('|')]
        if cells[0] in ('A6','B4','R3','E1'):
            counts[cells[0]]=(int(cells[1]),float(cells[3]),float(cells[5]))
    if len(counts)==4:
        levels=' → '.join(f'{k} {v[1]:.2f}%' for k,v in counts.items())
        rates=' → '.join(f'{v[2]:.2f}%' for v in counts.values())
        meta['diagnoses'][0]=f"Across the same {counts['E1'][0]} games, box saves per release were {levels}. Event saves per release were {rates}. The paired contrasts and shot-distance decomposition below distinguish changes by build from the overall archive difference."
    meta['diagnoses']=[s for s in meta['diagnoses'] if not s.startswith('The complete C4 pairs')]
    if d4['completed']==12 and 'stretch_conversion' in d4.get('evidence',{}):
        ev=d4['evidence']['stretch_conversion']
        meta['diagnoses'].append(f"The complete C4 pairs changed goals per stretch start by {ev['improvement']:+.2f} ± {ev['se']:.2f} percentage points. Decision {d4['decision']}. The component gate calculations appear below.")
    (HERE/'checkpoint-notes.json').write_text(json.dumps(meta,indent=2,ensure_ascii=False)+'\n')
    log=HERE/'LOG.md'
    section='\n## Timebox closeout\n'
    content=log.read_text().partition(section)[0].rstrip()+'\n'+section+'\n'
    for d in decisions:
        content+=f"- {d['candidate']} against {d['reference']}: {d['completed']}/12 complete pairs, {d['decision']}. "
        if d['decision']=='NOT RUN':
            content+="The complete comparison required by the decision rule was unavailable. The switch stays off."
        elif d['decision']=='KEEP':
            content+="The primary improvement exceeded two paired SE and no protected measure regressed by two SE."
        else:
            failing=[k for k,row in d.get('evidence',{}).items() if row['regressed']]
            content+=("Protected regressions beyond two SE: "+', '.join(failing) if failing else 'The primary improvement did not clear two paired SE.')
        content+='\n'
    content+='- C6: NOT RUN. The rating-group match matrix could not establish which source amplified margin.\n'
    log.write_text(content)
    (HERE.parent/'HP-002_BLITZ1_CHECKPOINT.md').write_text(render())


if __name__=='__main__':
    close()
