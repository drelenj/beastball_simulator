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
    if p=='r':
        line([(x,y),polar(x,y,gaze,sz+38)],gold,3)
        dot(*polar(x,y,gaze,sz+38),4,gold)
    if v>.3:
        end=polar(x,y,angle,sz+16+2.4*v)
        line([(x,y),end],c,4)
        line([polar(*end,angle+147,10),end,polar(*end,angle-147,10)],c,4)
    dot(x,y,sz+3,bg);dot(x,y,sz,c)
    line([polar(x,y,face-90,sz-1),polar(x,y,face+90,sz-1)],bg,4)
    dot(*polar(x,y,face,sz*.48),sz*.23,bg)
data={}
for row in csv.DictReader(open('results/traces.csv')):
    data.setdefault(row.pop('drill'),[]).append({k:float(v) for k,v in row.items()})
cases=[
 ('release','Sell left, break right','0:07.70 – 0:09.70',.40,1.00,[
  (0,'Show the left shoulder','The chest turns farther than the path.'),
  (.49,'Push across the defender','The defender moves left as the runner cuts right.'),
  (1.03,'Accelerate out','The runner straightens while the defender turns to chase.')]),
 ('return','Brake for the comeback','0:54.45 – 0:56.45',.76,1.37,[
  (0,'Approach at 7.6 m/s','The dashed line marks the planned 5 m break.'),
  (.26,'Brake before the line','Early braking leaves less speed to shed at the turn.'),
  (1.02,'Turn back into space','The runner reaches 5.40 m before reversing downfield motion.')]),
 ('bend','Link two cuts','1:01.30 – 1:04.63',.92,1.58,[
  (0,'Attack the near shoulder','The runner carries speed into the first bend.'),
  (.5,'Clear the first lane','The curve develops over several steps.'),
  (1.26,'Change the angle again','Speed bottoms at 6.59 m/s as the second bend develops.')]),
 ('glance','Look back in stride','2:22.45 – 2:24.45',1.20,1.57,[
  (0,'Hold the lane','The runner accelerates on a straight path.'),
  (.81,'Look back over the shoulder','The gold line turns 130° while travel stays straight.'),
  (1.63,'Bring the eyes forward','The runner finishes 15.14 m downfield with no lateral drift.')])]
def frame(idx,i,freeze=False):
    global d
    key,name,stamp,_,__,notes=cases[idx]; seq=data[key]; row=seq[i]
    sec=row['ms']/1000
    im=Image.new('RGB',(W,H),bg);d=ImageDraw.Draw(im)
    for j in range(4):
        x=32+j*166
        line([(x,25),(x+155,25)],mint if j<=idx else '#27434d',5)
    tx(32,59,'BEASTBALL    /    MOVEMENT LAB',20,mint,bold)
    tx(687,59,'0%d   /   04'%(idx+1),20,muted,mono,'rm')
    tx(30,117,name,64,ink,title)
    tx(32,177,'FILM  '+stamp,21,muted,mono)
    tx(688,177,('HOLD' if freeze else 'SIM')+'  %4.2f s'%sec,21,gold if freeze else ink,mono,'rm')
    top,bot=211,846
    d.rounded_rectangle((28,top,692,bot),18,fill=field)
    sc=[53,39,27,31][idx]
    center=[-.65,-.58,2.3,-.3][idx]
    origin=[783,761,789,783][idx]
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
    tx(53,top+27,'1 m grid',17,muted,mono)
    tx(667,top+27,'UPFIELD ↑',17,muted,mono,'rm')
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
    for x,c,t in [(33,mint,'Runner'),(205,coral,'Defender'),(409,gold,'Gaze')]:
        dot(x+7,883,7,c);tx(x+24,883,t,21,ink,bold)
    tx(687,883,'•  Step',19,muted,mono,'rm')
    line([(32,919),(688,919)],grid)
    for j,(label,val,c) in enumerate([('RUNNER',row['r_speed'],mint),('DEFENDER',row['d_speed'],coral),('GAP',row['gap'],ink)]):
        x=33+223*j
        tx(x,949,label,18,muted,bold)
        tx(x,995,'%.2f'%val,42,c,bold)
        tx(x+116,1000,'m/s' if j<2 else 'm',19,muted,mono)
    for p,c in [('d',coral),('r',mint)]:
        pts=[(34+650*j/(len(seq)-1),1102-z[p+'_speed']*6.7) for j,z in enumerate(seq[:i+1])]
        if len(pts)>1:line(pts,c,3)
        dot(*pts[-1],4,c)
    line([(32,1105),(688,1105)],grey,1)
    _,head,sub=[n for n in notes if sec>=n[0]][-1]
    tx(32,1152,head,34,ink,bold)
    tx(33,1199,sub,23,muted)
    tx(33,1251,'CX-H12   /   HUMAN PROFILE   /   SIMULATED PATHS',17,grey,mono)
    return im
if __name__=='__main__':
    if 'preview' in sys.argv:
        for i,c in enumerate(cases):
            frame(i,int(c[4]*100),True).save('../look%d.png'%i)
        sys.exit()
    out=sys.argv[1] if len(sys.argv)>1 else '../Beastball-Footwork.mp4'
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
