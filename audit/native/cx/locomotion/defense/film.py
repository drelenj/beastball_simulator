"""Render the four CX trace diagrams using Pillow and FFmpeg."""
import os,sys,csv,subprocess as sp,math as m
from functools import lru_cache
from PIL import Image,ImageDraw,ImageFont
os.chdir(os.path.dirname(os.path.abspath(__file__)))
W,H=720,1280
bg='#091620'; ink='#f5f5eb'; muted='#a7bec8'; field='#0e2930'; grid='#1a3a40'
mint='#4ce7bd'; coral='#ff886b'; gold='#fada75'; grey='#678690'
def fontpath(name,fallback):
    path='/usr/share/fonts/truetype/artifacts/'+name
    return path if os.path.exists(path) else fallback
reg=fontpath('inter/Inter_400Regular.ttf','DejaVuSans.ttf')
bold=fontpath('inter/Inter_700Bold.ttf','DejaVuSans-Bold.ttf')
title=fontpath('barlow-condensed/BarlowCondensed_700Bold.ttf','DejaVuSansCondensed-Bold.ttf')
mono='DejaVuSansMono.ttf'
@lru_cache(None)
def font(f,n):return ImageFont.truetype(f,n)
def tx(x,y,s,n,col=ink,f=reg,a='lm',limit=655):
    while d.textlength(s,font(f,n))>limit:n-=1
    d.text((x,y),s,font=font(f,n),anchor=a,fill=col)
def line(pts,c,w=2):d.line(pts,fill=c,width=w,joint='curve')
def dot(x,y,r,c):d.ellipse((x-r,y-r,x+r,y+r),fill=c)
def dashed(x,y,X,Y,c):
    for j in range(0,20,2):
        line([(x+(X-x)*i/20,y+(Y-y)*i/20) for i in (j,j+1)],c,2)
def polar(x,y,deg,r):
    a=m.radians(deg)
    return (x-r*m.sin(a),y-r*m.cos(a))
def marker(x,y,row,p,c,sz):
    angle=row[p+'_travel'];face=row[p+'_chest'];gaze=row[p+'_gaze'];v=row[p+'_speed']
    if p=='d':
        line([(x,y),polar(x,y,gaze,sz+38)],gold,3)
        dot(*polar(x,y,gaze,sz+38),4,gold)
    elif row['show_look']:
        line([(x,y),polar(x,y,gaze,sz+39)],ink,3)
        dot(*polar(x,y,gaze,sz+39),4,ink)
    if v>.3:
        end=polar(x,y,angle,sz+16+2.4*v)
        line([(x,y),end],c,4)
        line([polar(*end,angle+147,10),end,polar(*end,angle-147,10)],c,4)
    dot(x,y,sz+3,bg);dot(x,y,sz,c)
    line([polar(x,y,face-90,sz-1),polar(x,y,face+90,sz-1)],bg,4)
    dot(*polar(x,y,face,sz*.48),sz*.23,bg)
data={};old={}
for row in csv.DictReader(open('results/traces.csv')):
    old.setdefault(row['drill'],[]).append(float(row['gap']))
for row in csv.DictReader(open('results/defense_traces.csv')):
    k=row.pop('drill'); label=row.pop('label')
    item={k:float(v) for k,v in row.items()}
    item['label']=label
    item['show_look']=k=='glance' and abs(item['r_gaze'])>5
    item['old']=old[k][len(data.setdefault(k,[]))]
    data[k].append(item)
cases=[
 ('release','Stay square, then turn','0:02.7 – 0:05.3',.92,1.62,[
  (0,'Wait for the first step','The defender reads the path through the fake.'),
  (.46,'Give ground','The chest stays square while the feet move back.'),
  (1.01,'Push across the lane','The shift to the right takes another step.'),
  (1.57,'Turn and accelerate','The defender turns upfield while watching the runner.')]),
 ('return','Brake on the comeback','0:35.8 – 0:37.8',.84,1.90,[
  (0,'Run beside the receiver','The dashed line marks the planned 5 m break.'),
  (.73,'Read the slowdown','The brake order arrives while the defender is at 7.5 m/s.'),
  (1.38,'The runner turns first','The defender travels 4.30 m past the runner’s deepest point.'),
  (1.89,'Reverse and chase','The defender changes direction about half a second late.')]),
 ('bend','Recover across two cuts','1:19.8 – 1:22.2',.50,1.62,[
  (0,'Start with a cushion','The runner approaches at 7.8 m/s.'),
  (.16,'Open early','The runner is closing too fast to keep backing up.'),
  (.73,'Chase at an angle','The defender aims ahead using the last observed velocity.'),
  (1.57,'Adjust to the second cut','The gap narrows late, after a wide opening in the middle.')]),
 ('glance','Hold the outside shoulder','0:49.6 – 0:53.7',.98,1.68,[
  (0,'Start one step behind','The defender starts 1.10 m back and 1.05 m wide.'),
  (.81,'Ignore the look back','White shows the runner’s look. The defender stays wide.'),
  (1.63,'Keep the lane','The defender holds the outside line but loses ground.')])]
def frame(idx,i,freeze=False):
    global d
    key,name,stamp,_,__,notes=cases[idx]; seq=data[key]; row=seq[i]
    sec=row['ms']/1000
    im=Image.new('RGB',(W,H),bg);d=ImageDraw.Draw(im)
    for j in range(4):
        x=32+j*166
        line([(x,25),(x+155,25)],mint if j<=idx else '#27434d',5)
    tx(32,59,'BEASTBALL    /    DEFENSIVE FOOTWORK',20,mint,bold)
    tx(687,59,'0%d   /   04'%(idx+1),20,muted,mono,'rm')
    tx(30,117,name,64,ink,title)
    tx(32,177,'REF  '+stamp,21,muted,mono)
    tx(688,177,('HOLD' if freeze else 'SIM')+'  %4.2f s'%sec,21,gold if freeze else ink,mono,'rm')
    top,bot=211,846
    d.rounded_rectangle((28,top,692,bot),18,fill=field)
    sc=[55,46,26,31][idx]
    center=[-.65,-.58,2.3,-.3][idx]
    origin=[771,764,792,782][idx]
    def xy(x,y):return (360-(y-center)*sc,origin-x*sc)
    for j in range(-24,25):
        x,y=xy(j,j)
        color=grid if j%5 else '#2b4c50'
        if 55<x<670:line([(x,top+9),(x,bot-9)],color,1)
        if top+18<y<bot-18:
            line([(36,y),(684,y)],color,2 if j%5==0 else 1)
            if j%5==0 and y>top+62:tx(47,y-13,str(j),17,muted,mono)
    if idx==1:
        y=xy(5,0)[1];dashed(42,y,670,y,gold);tx(662,y-20,'BREAK',17,gold,mono,'rm')
    tx(53,top+27,'ORDER   '+row['label'].upper(),20,coral,mono)
    tx(667,top+27,'1 m grid   ↑',17,muted,mono,'rm')
    def pos(row,p):return xy(row[p+'_x'],row[p+'_y'])
    for p,c in [('d',coral),('r',mint)]:
        pts=[pos(z,p) for z in seq[:i+1]]
        if len(pts)>1:
            line(pts,'#226e63' if p=='r' else '#904f44',6)
            line(pts[-36:],c,4)
        dot(*pts[0],5,c)
        for j in range(1,i+1):
            z=seq[j]
            if z[p+'_step']!=seq[j-1][p+'_step'] and z[p+'_speed']>.5:
                x,y=pos(z,p)
                dot(x,y,6,bg);dot(x,y,3,c)
    for p,c in [('d',coral),('r',mint)]:
        marker(*pos(row,p),row,p,c,[15,14,11,12][idx])
    for x,c,t in [(33,mint,'Runner'),(205,coral,'Defender'),(392,gold,'Def. gaze')]:
        dot(x+7,883,7,c);tx(x+24,883,t,21,ink,bold)
    tx(687,883,'•  Step',19,muted,mono,'rm')
    line([(32,919),(688,919)],grid)
    for j,(label,val,c) in enumerate([('RUNNER',row['r_speed'],mint),('DEFENDER',row['d_speed'],coral),('GAP',row['gap'],ink)]):
        x=33+223*j
        tx(x,949,label,18,muted,bold)
        tx(x,995,'%.2f'%val,42,c,bold)
        tx(x+116,1000,'m/s' if j<2 else 'm',19,muted,mono)
    for j,(name,val,c) in enumerate([('Earlier gap',row['old'],muted),('New gap',row['gap'],coral)]):
        y=1050+j*40
        tx(33,y,name,20,c,bold)
        length=380*val/[5.,10.,6.,4.][idx]
        d.rounded_rectangle((185,y-6,565,y+6),5,fill=grid)
        d.rounded_rectangle((185,y-6,185+min(length,380),y+6),5,fill=c)
        tx(686,y,'%.2f m'%val,21,c,mono,'rm')
    line([(32,1119),(688,1119)],grid,1)
    _,head,sub=[n for n in notes if sec>=n[0]][-1]
    tx(32,1152,head,34,ink,bold)
    tx(33,1199,sub,23,muted)
    tx(33,1251,'CX-H12   /   SIMULATION  0.6×   /   NO CONTACT',17,grey,mono)
    return im
if __name__=='__main__':
    if 'preview' in sys.argv:
        for i,c in enumerate(cases):
            frame(i,int(c[4]*100),True).save('../dlook%d.png'%i)
        sys.exit()
    out=sys.argv[1] if len(sys.argv)>1 else '../Beastball-Defense.mp4'
    fps=30
    proc=sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','720x1280','-r',str(fps),'-i','-','-c:v','libx264','-threads','4','-preset','veryfast','-crf','17','-pix_fmt','yuv420p','-movflags','+faststart',out],stdin=sp.PIPE)
    for idx,(key,_,__,a,b,notes) in enumerate(cases):
        seq=data[key]
        for i in range(0,len(seq),2):
            n={0:19,round(a*100/2)*2:25,round(b*100/2)*2:30}.get(i,1)
            rgb=frame(idx,i,n>1).tobytes()
            for j in range(n):proc.stdin.write(rgb)
        rgb=frame(idx,len(seq)-1,True).tobytes()
        for j in range(29):proc.stdin.write(rgb)
    proc.stdin.close()
    sys.exit(proc.wait())
