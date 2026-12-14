"""Run PC5 and the same seed without zone pursuit, with the 49e observer."""
import gzip
import json
from pathlib import Path
from hashlib import sha256
from audit.native.atlas49e import zones
from audit.native.soak import run

ROOT = Path(__file__).parent
PC5 = 'FINAL4_K10_PC5'


def main():
    zones.Atlas.advance = zones.observe
    run.CONFIGS['control'] = tuple(k for k in run.CONFIGS[PC5] if k!='zone_pursuit')
    for cfg,folder in ((PC5,'one'),('control','before')):
        base = ROOT/folder
        (base/'games').mkdir(parents=True,exist_ok=True)
        for seed in range(1,5):
            path = base/f'games/ga-s{seed:02}.json.gz'
            if path.exists():
                continue
            zones.samples,zones.done,zones.last = {},set(),{}
            row = run.play(cfg,seed=seed)
            assert row['status']=='final' and row['invariants']=='passed'
            row.update(game_id=f'ga-s{seed:02}', teams=run.DEFAULT_TEAMS, seed=seed, config=cfg,
                       workbook_sha256=sha256(run.BOOK.read_bytes()).hexdigest())
            (base/f'zone-{seed}.json').write_text(json.dumps(zones.samples,indent=1)+'\n')
            path.write_bytes(gzip.compress(json.dumps(row,ensure_ascii=False).encode(),mtime=0))
            print(cfg,seed,row['score'],row.get('cpu_s'),flush=True)


if __name__=='__main__':
    main()
