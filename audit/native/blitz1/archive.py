"""Read immutable historical game objects without switching branches or checking out the soaks."""
import gzip
import json
import subprocess

REFS={'A6':'0675f4560d2ff2d1dea2bac9532d56bdbb2fe57b','E1':'672f2bc7e488290d52c903096b099f6664ac76ba'}


def games(arm):
    ref=REFS[arm]
    root=f'audit/native/{arm.lower()}soak/games'
    paths=subprocess.check_output(['git','ls-tree','-r','--name-only',ref,root],text=True).splitlines()
    for p in paths:
        if p.endswith('.json.gz'):
            row=json.loads(gzip.decompress(subprocess.check_output(['git','show',f'{ref}:{p}'])))
            if row['status']!='final' or row['invariants']!='passed' or row['restart_completion_ratio']!=1:
                raise ValueError((p,row['status'],row['invariants'],row['restart_completion_ratio']))
            yield row
