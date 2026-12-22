"""Create a throwaway H5 ablation source tree. Run from repository root."""
import subprocess,sys
from pathlib import Path
src=Path(sys.argv[1])
base='02cb6006b'
def get(name,rev=base):
    return subprocess.check_output(['git','show',rev+':engine/src/'+name+'.cpp'],text=True)
def write(name,s):
    (src/'src'/(name+'.cpp')).write_text('#include <cstdlib>\n'+s)
def off(i):return f'(std::getenv("H5_OFF") && *std::getenv("H5_OFF")==\'{i}\')'
def region(s,start,end):
    i=s.index(start)
    return s[i:s.index(end,i)]
def either(s,name,i,start,end):
    new=region(s,start,end)
    old=region(get(name,base+'^'),start,end)
    return s.replace(new,'if('+off(i)+'){\n'+old+'}else{\n'+new+'}\n')
s=get('specialists')
h=get('specialists',base+'^')
s=s.replace('speed>(k.brake+k.drive)*k.dt','speed>('+off(1)+'?0.:(k.brake+k.drive)*k.dt)').replace('if (!low) {\n    const double falls','if (!low && !'+off(6)+') {\n    const double falls').replace('if(tackle_step &&','if(!'+off(2)+' && tackle_step &&')
s=s.replace('// Square up,',region(h,'double matching_rate','} // namespace\nvoid Motor::track')+'// Square up,')
s=either(s,'specialists',2,'      bool close=norm(d)','      auto known=v.others.find')
write('specialists',s)
p=src/'include/cx/decision.hpp'
p.write_text(p.read_text().replace('double brake_capacity{}, wrap_radius','double brake_capacity{}, match_rate{}, wrap_radius'))
p=src/'rules/physical-v2.txt'
p.write_text(p.read_text()+'pursuit_s close_speed = 4 2.5 # H4 ablation only\n')
s=get('defence').replace('const double pace = std::min','const double pace = '+off(3)+'? limits.top : std::min')
s=s.replace('double tackle = strip ? 0', 'double tackle = '+off(3)+' ? (strip ? 0 : act==Act::Hit ? fall : table[act==Act::Contain||o.drag ? 1 : act==Act::Drive ? 2:0]*held) : strip ? 0')
write('defence',s)
write('engagement',get('engagement').replace('std::max(0., 1 - std::hypot(b.a.body.velocity[0],','('+off(4)+'?1.:std::max(0., 1 - std::hypot(b.a.body.velocity[0],').replace('b.a.body.velocity[1]) / top);','b.a.body.velocity[1]) / top));'))
write('contest',get('contest').replace('!cradled(b, reach, ball, m)','('+off(5)+' || !cradled(b, reach, ball, m))'))
write('delivery',get('delivery').replace('double response = hits.empty()', 'double response = !'+off(7)+' && hits.empty()').replace('total - bySight - hits.front().time','total - bySight - (hits.empty()?0:hits.front().time)'))
