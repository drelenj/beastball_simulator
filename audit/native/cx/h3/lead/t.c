// One defender against one carrier. Point masses with the human limits at rating 0.7-0.8.
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#define DT .01
#define LAT 27          // 0.27 s sense + reaction
#define CAD 30          // 0.30 s between carrier decisions
typedef struct{double x,y,vx,vy;}S;
static double top=8.5,a0=10.6,br=7.0,sd=7.9;
static double U(){return rand()/(RAND_MAX+1.);}
static double G(){return sqrt(-2*log(U()+1e-12))*cos(6.283185*U());}
static void step(S*s,double wx,double wy){ // approach wanted velocity inside the traction limits
  double w=hypot(wx,wy);if(w>top){wx*=top/w;wy*=top/w;}
  double v=hypot(s->vx,s->vy),ux=v>.05?s->vx/v:(w>0?wx/w:1),uy=v>.05?s->vy/v:(w>0?wy/w:0);
  double dx=(wx-s->vx)/DT,dy=(wy-s->vy)/DT,f=dx*ux+dy*uy,l=-dx*uy+dy*ux;
  double F=f>0?a0*(1-v/top):br;if(F<.3)F=.3;double q=hypot(f/F,l/sd);if(q>1){f/=q;l/=q;}
  s->vx+=(f*ux-l*uy)*DT;s->vy+=(f*uy+l*ux)*DT;s->x+=s->vx*DT;s->y+=s->vy*DT;}
static double heading(S a,S b,double reach){ // carrier: best of 13 headings over 1.4 s, defender continues to chase
  double best=-1e9,h=0;double ga=atan2(35-a.y,100-a.x);
  for(int i=-6;i<=6;i++){double th=ga+i*.2;S c=a,d=b;double m=1e9;
    for(int k=0;k<70;k++){step(&c,top*cos(th),top*sin(th));step(&c,top*cos(th),top*sin(th));
      double e=atan2(c.y-d.y,c.x-d.x);step(&d,top*cos(e),top*sin(e));step(&d,top*cos(e),top*sin(e));
      double r=hypot(c.x-d.x,c.y-d.y);if(r<m)m=r;}
    double go=hypot(100-a.x,35-a.y)-hypot(100-c.x,35-c.y);
    double v=go-14*(m<reach+.35?(reach+.35-m)/.35>1?1:(reach+.35-m)/.35:0)+.4*G();
    if(c.y<1||c.y>69)v-=10;if(v>best){best=v;h=th;}}
  return h;}
int main(int n,char**v){int pol=atoi(v[1]);double K=n>2?atof(v[2]):1.5,off=n>3?atof(v[3]):.6,noise=n>4?atof(v[4]):.1;double reach=.95;
  int out[4]={0};double gain=0,cl=0,fast=0;int N=4000;srand(7);
  for(int t=0;t<N;t++){S a={20,35,0,0},b={20+10+5*(t%7),35,0,0};S ha[4000],hb[4000];double th=0;int res=3,k;double mind=1e9;int touch=0;
    for(k=0;k<1500;k++){ha[k]=a;hb[k]=b;S pa=ha[k>LAT?k-LAT:0],pb=hb[k>LAT?k-LAT:0];
      if(k%CAD==0)th=heading(a,pb,reach);
      double tl=k>LAT?LAT*DT:0;double px=pa.x+pa.vx*tl+noise*0,py=pa.y+pa.vy*tl;
      if(pol!=9||1)step(&a,top*cos(th),top*sin(th));
      double gx=100-px,gy=35-py,g=hypot(gx,gy);gx/=g;gy/=g;double rx=px-b.x,ry=py-b.y,r=hypot(rx,ry);
      double wx,wy;
      if(pol==0){ // full-speed interception of the present course
        double T=0;for(int j=0;j<400;j++){T=j*.01;if(hypot(px+pa.vx*T-b.x,py+pa.vy*T-b.y)<=top*T+reach*.5)break;}
        wx=px+pa.vx*T-b.x;wy=py+pa.vy*T-b.y;double w=hypot(wx,wy)+1e-9;wx*=top/w;wy*=top/w;}
      else { // match his velocity, close the remaining gap at a rate that shrinks with it, from the goal side
        double cx=px+gx*off-b.x,cy=py+gy*off-b.y;wx=pa.vx+K*cx;wy=pa.vy+K*cy;
        if(pol==2&&r>6){double w=hypot(cx,cy);double T=r/(2*top);cx=px+pa.vx*T-b.x;cy=py+pa.vy*T-b.y;w=hypot(cx,cy);/* far: close, but keep room to match */double stop=(r-3.0);double vm=sqrt(2*br*.8*(stop>0?stop:0));double vv=vm<top?vm:top;double along=pa.vx*(-rx/r)+pa.vy*(-ry/r);vv-=along*.0;wx=cx/w*vv;wy=cy/w*vv;}
      }
      step(&b,wx,wy);double d=hypot(a.x-b.x,a.y-b.y);if(d<mind)mind=d;
      if(d<reach){double rv=hypot(a.vx-b.vx,a.vy-b.vy);/* grip gets harder with closing speed: reach window must last 60 ms */
        touch++;if(touch*DT>=.12||rv<3.5&&touch*DT>=.05){res=1;cl+=rv;break;}}else touch=0;
      if(a.y<0||a.y>70){res=2;break;}if(a.x>=100){res=0;break;}}
    out[res]++;if(res==1){gain+=a.x-20;}}
  printf("policy %d K %.1f offset %.1f: tackle %.1f%% end line/goal %.1f%% sideline %.1f%% other %.1f%% | gain when tackled %.1f m, closing speed %.1f\n",pol,K,off,100.*out[1]/N,100.*out[0]/N,100.*out[2]/N,100.*out[3]/N,out[1]?gain/out[1]:0,out[1]?cl/out[1]:0);}
