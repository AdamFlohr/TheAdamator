#pragma once
#include "previs.hpp"
#include <fstream>
#include <stdexcept>
#include <memory>
#include <map>
#include <cstring>

namespace actor {
struct Texture {
 unsigned w,h;
 vector<unsigned char> pixels;
 V sample(F u,F v,F &alpha)const{
  u=(u-floor(u))*w-.5;v=(v-floor(v))*h-.5;
  int i=floor(u),j=floor(v);F a=u-i,b=v-j;
  int x=(i+w)%w,y=(j+h)%h;
  auto at=[&](int s,int t){return pixels.data()+4*(s+t*w);};
  auto p=at(x,y),q=at((x+1)%w,y),r=at(x,(y+1)%h),s=at((x+1)%w,(y+1)%h);
  auto c=[&](int k){return ((1-a)*p[k]+a*q[k])*(1-b)+((1-a)*r[k]+a*s[k])*b;};
  alpha=c(3);return {c(0),c(1),c(2)};
 }
};
struct Material {int32_t image;float r,g,b,rough,metal;uint32_t alpha;};
struct Vertex {float x,y,z,nx,ny,nz;};
struct UV {float u,v;};
struct Clip {
 ifstream in;streamoff start;uint32_t nv,nt,nm,ni,frames;
 vector<Texture> tex;vector<Material> m;
 vector<uint32_t> idx,material;vector<UV> uv;
 template<class P> void read(P *p,size_t n=1){in.read((char*)p,sizeof(P)*n);if(!in)throw runtime_error("Truncated actor cache");}
 template<class P> void get(vector<P>&v,size_t n){v.resize(n);read(v.data(),n);}
 Clip(string path):in(path,ios::binary){
  if(!in)throw runtime_error("Cannot open "+path);
  char name[8];read(name,8);
  if(memcmp(name,"ADACT001",8))throw runtime_error("Re-import this actor");
  read(&nv);read(&nt);read(&nm);read(&ni);read(&frames);
  if(!nv||!nt||!nm||!frames||nv>5000000||nt>8000000||nm>65536||ni>4096||frames>24000)throw runtime_error("Invalid actor counts");
  tex.resize(ni);
  for(auto &t:tex){
   read(&t.w);read(&t.h);
   if(!t.w||!t.h||uint64_t(t.w)*t.h>16777216)throw runtime_error("Texture dimensions");
   get(t.pixels,4*t.w*t.h);
  }
  get(m,nm);get(idx,nt*3);get(uv,nt*3);get(material,nt);
  for(auto &mat:m)if(mat.image < -1||mat.image>=int(ni))throw runtime_error("Invalid texture");
  if(*max_element(idx.begin(),idx.end())>=nv||*max_element(material.begin(),material.end())>=nm)
   throw runtime_error("Invalid mesh");
  start=in.tellg();in.seekg(0,ios::end);
  if(in.tellg()-start!=streamoff(frames)*sizeof(Vertex)*nv)throw runtime_error("Incomplete clip");
 }
};
struct Corner{V p,n;F u,v;};
struct Instance{Clip *clip;T world;int key;F scale;};
inline vector<Instance> actors;
inline map<string,unique_ptr<Clip>> clips;
inline V keyColor{1.0,.91,.80},fill{.35,.41,.52},rimColor{.26,.49,.84},back=V{-.6,.72,.44}.norm();
inline void shade(Corner a,Corner b,Corner c,const Clip& clip,const Material& m){
 V A=project(a.p),B=project(b.p),C=project(c.p);
 int x0=int(clamp(min({A.x,B.x,C.x}),0.,F(W))),x1=int(clamp(max({A.x,B.x,C.x}),-1.,F(W-1)));
 int y0=int(clamp(min({A.y,B.y,C.y}),0.,F(H))),y1=int(clamp(max({A.y,B.y,C.y}),-1.,F(H-1)));
 V s=B-A,d=C-A;F det=s.x*d.y-s.y*d.x;
 if(x1<x0||y1<y0||abs(det)<1.e-9)return;
 F dx=d.y/det,dy=-d.x/det,ex=-s.y/det,ey=s.x/det;
 V color{m.r,m.g,m.b};
 for(int y=y0;y<=y1;y++){
  F v=(x0+.5-A.x)*dx+(y+.5-A.y)*dy,w=(x0+.5-A.x)*ex+(y+.5-A.y)*ey;
  for(int x=x0,k=y*W+x0;x<=x1;x++,k++,v+=dx,w+=ex){
   if(v<0||w<0||v+w>1)continue;
   F z=A.z+v*s.z+w*d.z;if(z<=depth[k])continue;
   F i=(1-v-w)*A.z/z,j=v*B.z/z,l=w*C.z/z;
   V base=color*255;
   if(m.image>=0){
    F alpha;V tex=clip.tex[m.image].sample(a.u*i+b.u*j+c.u*l,a.v*i+b.v*j+c.v*l,alpha);
    if(m.alpha&&alpha<128)continue;
    base=color.mul(tex);
   }
   depth[k]=z;if(depthPass)continue;
   V n=(a.n*i+b.n*j+c.n*l).norm();
   V eye=(D+R*((x+.5-W*.5)/foc)+U*((H*.5-y-.5)/foc)).norm()*-1;
   if(n.dot(eye)<0)n=n*-1;
   F diffuse=sat(.13+.87*n.dot(sun)),edge=1-sat(n.dot(eye));
   F shine=pow(sat(n.dot((sun+eye).norm())),8+150*pow(1-m.rough,2));
   F rim=sat(n.dot(back));
   V col=base.mul(fill*(.9+.18*n.z)+keyColor*(diffuse*.81)+rimColor*(rim*.46))
         +keyColor*(shine*(14+95*m.metal)*(1.3-m.rough))+rimColor*(rim*(22+108*edge*edge));
   rgb[k*3]=channel(col.x);rgb[k*3+1]=channel(col.y);rgb[k*3+2]=channel(col.z);
  }
 }
}
inline void draw(){
 for(auto &ins:actors){
  auto &clip=*ins.clip;vector<Vertex> v(clip.nv);
  clip.in.seekg(clip.start+streamoff(ins.key)*sizeof(Vertex)*clip.nv);clip.read(v.data(),v.size());
  vector<Corner> cv(v.size());
  for(size_t i=0;i<v.size();i++){
   auto &p=v[i];cv[i].p=tf(ins.world(V{p.x,p.y,p.z}*ins.scale));
   cv[i].n=ins.world.dir({p.nx,p.ny,p.nz});
  }
  for(int k=0;k<int(clip.nt);k++){
   Corner in[3],out[4];int count=0;
   for(int j=0;j<3;j++){
    int h=k*3+j;in[j]=cv[clip.idx[h]];in[j].u=clip.uv[h].u;in[j].v=clip.uv[h].v;
   }
   Corner last=in[2];
   for(auto &cur:in){
    if((last.p.z<.05)!=(cur.p.z<.05)){
     F q=(.05-last.p.z)/(cur.p.z-last.p.z);
     out[count++]={mix(last.p,cur.p,q),mix(last.n,cur.n,q),last.u+(cur.u-last.u)*q,last.v+(cur.v-last.v)*q};
    }
    if(cur.p.z>=.05)out[count++]=cur;
    last=cur;
   }
   for(int j=2;j<count;j++)shade(out[0],out[j-1],out[j],clip,clip.m[clip.material[k]]);
  }
 }
 actors.clear();
}
inline void place(const string &file,V position=O,F heading=0,int key=-1,F scale=1,bool loop=false){
 auto &c=clips[file];if(!c)c=make_unique<Clip>(file);
 if(key<0)key=frame;
 actors.push_back({c.get(),obj*yaw(position,heading),loop?int(key%c->frames):min(key,int(c->frames)-1),scale});
 importedPass=draw;
}
}
