"""Validate strong-team interventions before attributing any score difference to them."""
import json
import sys
from pathlib import Path
from native.nbl_roster import load_nbl_workbook
from .parity import intervene
from .run import HERE


def check(book):
    out=[]
    for game in json.loads((HERE/'schedule.json').read_text()):
        if game['split']!='dev' or game['band']!='wide':
            continue
        teams=game['teams']
        base=load_nbl_workbook(book,teams,technical='explicit')
        side=game['stronger']
        other='B' if side=='A' else 'A'
        for group in ('G1','G2','G3','G4','G5','GA'):
            edited=load_nbl_workbook(intervene(book,teams['AB'.index(side)],group),teams,technical='explicit')
            assert base[other].digest==edited[other].digest,(game['id'],group,'weak roster drift')
            changed=0
            for a,b in zip(base[side].athletes,edited[side].athletes,strict=True):
                assert (a.source_id,a.role)==(b.source_id,b.role),'selection drift'
                old=dict(a.values)
                new=dict(b.values)
                for k in ('height_m','mass_kg','reach_m','standing_reach_m'):
                    assert old[k]==new[k],(game['id'],group,a.source_id,k)
                changed+=old!=new
            out.append(dict(game=game['id'],group=group,stronger=side,players_changed=changed,
                unchanged_opponent_digest=base[other].digest,original=base[side].digest,intervention=edited[side].digest))
    return out


if __name__=='__main__':
    text=json.dumps(check(Path(sys.argv[1])),indent=2)+'\n'
    dest=HERE/'parity-inputs.json'
    if '--check' in sys.argv:
        assert dest.read_text()==text
    else:
        dest.write_text(text)

