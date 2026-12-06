"""Bounded RB replay check; never starts a full match or overwrites evidence."""
import argparse,json,multiprocessing,tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from .run import run_match
from audit.native.soak.run import CONFIGS, DEFAULT_CONFIG, match_inputs

def window(plumbing=True, config_name=DEFAULT_CONFIG):
 config,rosters = (None,None) if config_name=='native-rb/2' else match_inputs(config_name)
 r,_=run_match(1,config,max_steps=100,plumbing=plumbing,rosters=rosters)
 return {k:r[k] for k in ('status','seed','live_ms','trace_hash','state_hash','config_digest')}

def default_output():return Path(tempfile.gettempdir())/'beastball-rb-short-replay.json'

def main(path=None, config_name=DEFAULT_CONFIG):
 serial=window(True,config_name)
 with ProcessPoolExecutor(2,mp_context=multiprocessing.get_context('spawn')) as pool:
  parallel=list(pool.map(window,[True,True],[config_name,config_name]))
 absent=window(False,config_name)
 assert serial==parallel[0]==parallel[1]==absent
 result=dict(status='passed',scope='100 physical steps only; not full-match V2',serial=serial,parallel=parallel,plumbing_absent=absent,full_matches=0)
 path=Path(path) if path else default_output()
 path.parent.mkdir(parents=True,exist_ok=True);path.write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
 print(json.dumps(result))
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('--out');ap.add_argument('--config',choices=(*CONFIGS,'native-rb/2'),default=DEFAULT_CONFIG);args=ap.parse_args();main(args.out,args.config)
