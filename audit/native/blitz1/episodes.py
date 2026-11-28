"""Emit event-level expiry and extension witnesses from instrumented games."""
import argparse
import gzip
import json
from collections import Counter
from math import hypot
from statistics import mean,median
from native.geometry import goal_section,whole_ball_crossed
from .league import text_csv
from .run import HERE


def export():
    expiry=[]
    stretch=[]
    for path in sorted((HERE/'raw').glob('*.json.gz')):
        r=json.loads(gzip.decompress(path.read_bytes()))
        arm=r['arm']
        gid=r.get('id',r.get('game_id'))
        for e in r['blitz']['expiries']:
            speeds=[sp for _,_,sp in e['speeds'] if sp is not None]
            ball=e.get('ball_motion',[])
            drift=(max((hypot(x['ball'][0]-ball[0]['ball'][0],x['ball'][1]-ball[0]['ball'][1]) for x in ball),
                       default=0.) if ball else None)
            nearest=[x['nearest'] for x in ball if x['nearest'] is not None]
            expiry.append(dict(arm=arm,game=gid,live_ms=e['live_ms'],period=e['period'],tackle=e['tackle'],
                since_scrimmage_ms=e['since_scrimmage_ms'],x=e['ball'][0],y=e['ball'][1],z=e['ball'][2],
                carrier=e['carrier'],held_samples=len(speeds),total_samples=len(e['speeds']),
                mean_held_speed=mean(speeds) if speeds else None,brake=e.get('brake_last_5s'),turn=e.get('turn_last_5s'),
                ball_samples=len(ball),last_5s_ball_displacement_m=drift,
                final_mode=ball[-1]['mode'] if ball else None,closest_eligible_m=min((x['gap'] for x in nearest),default=None),
                final_nearest_intent=nearest[-1]['intent'] if nearest else None))
        for s in r['blitz']['stretches']:
            has_geometry='direction' in s
            goal=100 if s.get('direction',0)>0 else 0
            ball=s.get('ball') or (None,None,None)
            crossed=(whole_ball_crossed(ball[0],.1075,goal) and goal_section(ball[1],ball[2],.1075)) if has_geometry else None
            stretch.append(dict(arm=arm,game=gid,live_ms=s['live_ms'],carrier=s['player'],distance=s['distance'],
                speed=s['speed'],defender=s['defender'],goal_x=goal if has_geometry else None,ball_x=ball[0],
                already_wholly_beyond_in_chord=crossed,edge=s['edge_active'],clamped=s['motor_aim_clamped'],
                clamps_during=len(s['clamps_during']) if 'clamps_during' in s else None,outcome=s['outcome'],
                next_intent=s.get('end_intent'),end_holder=s.get('end_holder')))
    files={}
    for name,data in [('expiry-observations',expiry),('stretch-observations',stretch)]:
        if data:
            files[name+'.csv']=text_csv(list(data[0]),data)
    return files


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--check',action='store_true')
    args=p.parse_args()
    for name,text in export().items():
        path=HERE/name
        if args.check:
            assert path.read_text()==text,path
        else:
            path.write_text(text)

