#pragma once
#include <cmath>
#include <vector>
#include <cstdio>
#include <algorithm>
#include <cstdlib>
#include <string>
#include <cstdint>
using namespace std;
using F=double;
constexpr F pi=M_PI,Tau=2*pi;
struct V{
 F x,y,z;
 V operator+(V b)const{return{x+b.x,y+b.y,z+b.z};}
 V operator-(V b)const{return{x-b.x,y-b.y,z-b.z};}
 V operator*(F s)const{return{x*s,y*s,z*s};}
 V mul(V b)const{return{x*b.x,y*b.y,z*b.z};}
 F dot(V b)const{return x*b.x+y*b.y+z*b.z;}
 V cross(V b)const{return{y*b.z-z*b.y,z*b.x-x*b.z,x*b.y-y*b.x};}
 F len()const{return sqrt(dot(*this));}
 V norm()const{return *this*(1/max(1e-9,len()));}
};
V X{1,0,0},Y{0,1,0},Z{0,0,1},O{0,0,0};
V mix(V a,V b,F t){return a*(1-t)+b*t;}
F sat(F x){return clamp(x,0.,1.);}
V color(int c){return{F(c>>16&255),F(c>>8&255),F(c&255)};}
struct Tri{V a,b,c;int col;};
vector<Tri> faces;
struct T{
 V p=O,x=X,y=Y,z=Z;
 V dir(V a)const{return x*a.x+y*a.y+z*a.z;}
 V operator()(V a)const{return p+dir(a);}
 T operator*(T b)const{return{(*this)(b.p),dir(b.x),dir(b.y),dir(b.z)};}
};
T obj;
T yaw(V p,F a){return {p,{cos(a),sin(a),0},{-sin(a),cos(a),0},Z};}
T roll(V p,F a){return {p,{cos(a),0,sin(a)},Y,{-sin(a),0,cos(a)}};}
T pitch(V p,F a){return {p,X,{0,cos(a),sin(a)},{0,-sin(a),cos(a)}};}
void tri(V a,V b,V c,int col){faces.push_back({obj(a),obj(b),obj(c),col});}
void quad(V a,V b,V c,V d,int col){tri(a,b,c,col);tri(a,c,d,col);}
void box(V p,V size,int col){
 V a=p-size*.5,x=X*size.x,y=Y*size.y,z=Z*size.z;
 quad(a,a+x,a+x+y,a+y,col);quad(a+z,a+x+z,a+x+y+z,a+y+z,col);
 for(V b:{a,a+x})quad(b,b+y,b+y+z,b+z,col);
 for(V b:{a,a+y})quad(b,b+x,b+x+z,b+z,col);
}
pair<V,V> axis(V d){d=d.norm();V u=d.cross(abs(d.z)<.9?Z:Y).norm();return {u,d.cross(u)};}
void tube(V p,V q,F ra,F rb,int col,int n=10){
 auto [u,v]=axis(q-p);V last=u;
 for(int j=1;j<=n;j++){F a=Tau*j/n;V k=u*cos(a)+v*sin(a);quad(p+last*ra,p+k*ra,q+k*rb,q+last*rb,col);
 tri(p,p+k*ra,p+last*ra,col);tri(q,q+k*rb,q+last*rb,col);last=k;}
}
void rod(V p,V q,F r,int col,int n=8){tube(p,q,r,r,col,n);}
void oval(V p,V r,int c,int n=10,int m=6){
 for(int i=0;i<m;i++){F a=pi*i/m-pi/2,b=a+pi/m;V ca=p+Z*(r.z*sin(a)),cb=p+Z*(r.z*sin(b));V last=X*r.x;
 for(int j=1;j<=n;j++){F s=Tau*j/n;V k{cos(s)*r.x,sin(s)*r.y,0};quad(ca+last*cos(a),ca+k*cos(a),cb+k*cos(b),cb+last*cos(b),c);last=k;}}
}
void rim(V p,V d,F r,F w,int c,int n=24,int m=6){
 auto [u,v]=axis(d);d=d.norm();
 for(int i=0;i<n;i++){F a=Tau*i/n,b=a+Tau/n;V f=u*cos(a)+v*sin(a),g=u*cos(b)+v*sin(b);
 for(int j=0;j<m;j++){F k=Tau*j/m,l=k+Tau/m;V c1=p+d*(w*sin(k)),c2=p+d*(w*sin(l));F r1=r+w*cos(k),r2=r+w*cos(l);quad(c1+f*r1,c1+g*r1,c2+g*r2,c2+f*r2,c);}}
}
void strand(vector<V> pts,F w,int c){for(int i=1;i<(int)pts.size();i++)tube(pts[i-1],pts[i],w*(1.-.8*(i-1)/(pts.size()-1)),w*(1.-.8*i/(pts.size()-1)),c,6);}
const int chrome=0xb7bcc0+0x1000000,gold=0xc88837+0x1000000,dark=0x181923,black=0x10141a,blue=0x134cc5+0x1000000,edge=0x0c3184+0x1000000,light=0xffe9b9+0x2000000,leather=0x67392a,skin=0xf0ad81,blond=0xe5a955,hat=0x815033,suit=0x282936;
F t,shake,flash;V flarePos;int frame;
unsigned seed=85;F rand01(){seed=1664525u*seed+1013904223u;return F(seed>>8)/16777216.;}
int W,H;F foc;V cam,R,U,D;
// The rasterizer stores the closest reciprocal camera-space Z, zero for sky.
// Keep one mapping per shot so moving subjects never change exposure.
bool depthPass=false;
F depthNear=.5,depthFar=50.;
void depthRange(F nearZ,F farZ){
 if(!isfinite(nearZ)||!isfinite(farZ)||nearZ<.05||farZ<=nearZ){
  fprintf(stderr,"Expected 0.05 <= near < far in scene units\n");exit(2);
 }
 depthNear=nearZ;depthFar=farZ;
}
#ifdef ADAMATOR_RGB48
using Channel=uint16_t;
Channel channel(F x){return Channel(clamp(x,0.,255.)*257.+.5);}
#else
using Channel=uint8_t;
Channel channel(F x){return Channel(clamp(x,0.,255.));}
#endif
vector<float> depth; vector<Channel> rgb;
V tf(V p){p=p-cam;return {R.dot(p),U.dot(p),D.dot(p)};}
V project(V a){return {W*.5+foc*a.x/a.z,H*.5-foc*a.y/a.z,1./a.z};}
V sun=V{.7,.5,.94}.norm();
void raster(V p,V q,V r,V col){
 V A=project(p),B=project(q),C=project(r);
 int x0=max(0,int(min({A.x,B.x,C.x}))),x1=min(W-1,int(max({A.x,B.x,C.x}))+1);
 int y0=max(0,int(min({A.y,B.y,C.y}))),y1=min(H-1,int(max({A.y,B.y,C.y}))+1);
 if(x0>x1||y0>y1)return;
 V m=B-A,n=C-A;F det=m.x*n.y-m.y*n.x;if(abs(det)<.00001)return;
 F dx=n.y/det,ex=-m.y/det,dy=-n.x/det,ey=m.x/det;
 Channel c[]={channel(col.x),channel(col.y),channel(col.z)};
 for(int y=y0;y<=y1;y++){
  F v=(x0+.5-A.x)*dx+(y+.5-A.y)*dy,w=(x0+.5-A.x)*ex+(y+.5-A.y)*ey;
  int j=y*W+x0;
  for(int x=x0;x<=x1;x++,v+=dx,w+=ex,j++)if(v>=0&&w>=0&&v+w<=1){
   F z=A.z+v*m.z+w*n.z;
   if(z>depth[j]){depth[j]=z;if(!depthPass)for(int k=0;k<3;k++)rgb[3*j+k]=c[k];}
  }
 }
}
bool (*lightRegion)(V)=[](V){return true;};
// Optional imported mesh pass shares the original depth and color buffers.
void (*importedPass)()=nullptr;
void (*finishPass)()=nullptr;
void render(){
 R=D.cross(abs(D.z)>.999999?Y:Z).norm();U=R.cross(D).norm();
 depth.assign(W*H,0);rgb.resize(W*H*(depthPass?1:3));
 if(!depthPass)
 for(int y=0;y<H;y++){V sky=mix({123,186,221},{255,240,207},sat(y*1.7/H));for(int x=0;x<W;x++){int k=(y*W+x)*3;rgb[k]=channel(sky.x);rgb[k+1]=channel(sky.y);rgb[k+2]=channel(sky.z);}}
 for(auto &f:faces){
  V a=tf(f.a),b=tf(f.b),c=tf(f.c);
  if(max({a.z,b.z,c.z})<.05)continue;
  V col{};
  if(!depthPass){
  V h=(f.a+f.b+f.c)*(1./3),view=(cam-h).norm(),n=(f.b-f.a).cross(f.c-f.a).norm();
  if(n.dot(view)<0)n=n*-1.;
  col=color(f.col);
  if(!(f.col&0x2000000)){
   F diffuse=max(0.,n.dot(sun)),sh=.76+.07*n.z;
   col=col.mul({sh+.37*diffuse,sh+.34*diffuse,sh+.29*diffuse+.044})+V{4,3,5};
   if(f.col&0x1000000)col=col+V{1,1,1}*(95*pow(max(0.,n.dot((sun+view).norm())),24)+31*pow(1-abs(n.dot(view)),3));
   if(flash && lightRegion(h))col=col+V{46,19,2}*max(0.,1-(h-flarePos).len());
  }
  if(h.z>.11)col=mix(col,{227,209,185},.71*sat((h-cam).len()/49.-.07));
  }
  V verts[4];int count=0;V prev=c;
  for(V next:{a,b,c}){
   if((prev.z<.05)!=(next.z<.05))verts[count++]=mix(prev,next,(.05-prev.z)/(next.z-prev.z));
   if(next.z>=.05)verts[count++]=next;prev=next;
  }
  for(int i=2;i<count;i++)raster(verts[0],verts[i-1],verts[i],col);
 }
 if(importedPass)importedPass();
 if(!depthPass && finishPass)finishPass();
 if(depthPass){
  // Shift reciprocal depth to give mid-distance silhouettes more contrast.
  // For q=1/Z, map (q-1/far)/(1+shift*q) to [0,255] at far/near.
  const F shift=depthNear*.8,offset=1./depthFar;
  const F scale=255.*(depthNear+shift)/(1.-depthNear*offset);
  for(size_t k=0;k<depth.size();++k){
   F q=depth[k];
   rgb[k]=static_cast<unsigned char>(clamp((q-offset)*scale/(1.+shift*q),0.,255.)+.5);
  }
 }
}

// Define geometry and camera in separate functions in the shot file.
void stage();
void camera();
void look(V eye,V target,F lens){
 cam=eye;
 D=(target-eye).norm();
 foc=lens*W;
 if(D.len()<.99 || lens<=0){fprintf(stderr,"Invalid camera\n");exit(2);}
}
F ease(F lo,F hi){F a=sat((t-lo)/(hi-lo));return a*a*(3-2*a);}

int main(int argc,char**argv){
 if(argc!=4 && argc!=5 && argc!=7)return 2;
 if(argc>=5){
  string mode=argv[4];
  if(mode!="depth" && mode!="color")return 2;
  depthPass=(mode=="depth");
 }
 if(argc==7 && !depthPass)return 2;
 W=atoi(argv[1]);H=W*9/16;
 const int first=atoi(argv[2]),end=atoi(argv[3]);
 if(W<32||W>8192||W%32||first<0||end<=first)return 2;
 for(frame=first;frame<end;frame++){
  t=frame*1001./24000.;faces.clear();obj=T{};flash=shake=0;seed=85;
  depthRange(.5,50.);
  stage();camera();
  if(argc==7)depthRange(atof(argv[5]),atof(argv[6]));
  render();
  if(fwrite(rgb.data(),sizeof(Channel),rgb.size(),stdout)!=rgb.size())return 1;
 }
 return fflush(stdout)==0?0:1;
}
