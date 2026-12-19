"""Save sufficient D10 evidence for re-fitting without rerunning the games."""
from pathlib import Path
import sys
from layers import rows, archive

def collect(root, out):
    for run in sorted(root.glob('r*')):
        batch = out / run.name
        batch.mkdir(exist_ok=True, parents=True)
        for key in ('shots','plays','commit','spells','leads','tracking'):
            data=rows(run,key)
            if key=='tracking':
                # One record per unique decision class for each intended player.
                fields=('seed','release','id','choice')
                data=[dict(zip(fields,r)) for r in sorted({tuple(row[field] for field in fields) for row in data})]
            archive(batch,key,data)

if __name__=='__main__':
    collect(*map(Path,sys.argv[1:]))
