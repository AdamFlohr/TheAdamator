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
vector<float> depth; vector<unsigned char> rgb;
V tf(V p){p=p-cam;return {R.dot(p),U.dot(p),D.dot(p)};}
V project(V a){return {W*.5+foc*a.x/a.z,H*.5-foc*a.y/a.z,1./a.z};}
void raster(V p, V q, V r, int material, int rowStart, int rowEnd){
 V A=project(p),B=project(q),C=project(r);
 int x0=max(0,int(min({A.x,B.x,C.x}))),x1=min(W-1,int(max({A.x,B.x,C.x}))+1);
 int y0=max(rowStart,int(min({A.y,B.y,C.y}))),y1=min(rowEnd-1,int(max({A.y,B.y,C.y}))+1);
 if(x0>x1||y0>y1)return;
 V m=B-A,n=C-A;F det=m.x*n.y-m.y*n.x;if(abs(det)<.00001)return;
 F dx=n.y/det,ex=-m.y/det,dy=-n.x/det,ey=m.x/det;

 for(int y=y0;y<=y1;y++){
  F v=(x0+.5-A.x)*dx+(y+.5-A.y)*dy,w=(x0+.5-A.x)*ex+(y+.5-A.y)*ey;
  int j=y*W+x0;
  for(int x=x0;x<=x1;x++,v+=dx,w+=ex,j++)if(v>=0&&w>=0&&v+w<=1){
   F z=A.z+v*m.z+w*n.z;
   if(z>depth[j]){depth[j]=z;rgb[j]=material;}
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
