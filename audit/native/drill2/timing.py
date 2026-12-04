"""GitHub job wall time, excluding queue time. Collection is measured through publication."""
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

root=Path(__file__).parent
minutes=defaultdict(float)
for line in (root/'jobs.tsv').read_text().splitlines():
    job,start,end=line.split('\t')
    if not start: continue
    finish=datetime.fromisoformat(end) if end else datetime.now(timezone.utc)
    minutes[job.split(' ')[0]]+=(finish-datetime.fromisoformat(start)).total_seconds()/60
with (root/'RESULTS.md').open('a') as f:
    print('\n## Runner minutes through collection\n',file=f)
    for name,value in sorted(minutes.items()): print(f'- {name} {value:.2f}',file=f)
    print(f'- Total {sum(minutes.values()):.2f}',file=f)
