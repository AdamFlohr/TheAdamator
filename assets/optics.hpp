#pragma once
#include "previs.hpp"
namespace optics {
struct Pixel{
    float r,g,b;
    Pixel operator+(Pixel p)const{return{r+p.r,g+p.g,b+p.b};}
    Pixel operator-(Pixel p)const{return{r-p.r,g-p.g,b-p.b};}
    Pixel operator*(float x)const{return{r*x,g*x,b*x};}
};
struct Layer{
    int w,h;
    vector<Pixel> data;
    Layer(int x,int y):w(x),h(y),data(x*y){}
    Pixel &at(int x,int y){return data[y*w+x];}
    Pixel sample(float x,float y){
        x=clamp(x,0.f,w-1.01f);y=clamp(y,0.f,h-1.01f);
        int i=x,j=y;
        float a=x-i,b=y-j;
        Pixel *p=&at(i,j);
        return (p[0]*(1-a)+p[1]*a)*(1-b)+(p[w]*(1-a)+p[w+1]*a)*b;
    }
    Layer shrink(){
        Layer out(w/2,h/2);
        for(int y=0;y<out.h;y++)for(int x=0;x<out.w;x++){
            Pixel *p=&at(x*2,y*2);
            out.at(x,y)=(p[0]+p[1]+p[w]+p[w+1])*.25f;
        }
        return out;
    }
    void blur(int radius){
        vector<Pixel> mid(w*h);
        for(int pass=0;pass<3;pass++){
            float factor=1.f/(radius*2+1);
            for(int y=0;y<h;y++){
                Pixel acc=at(0,y)*(radius+1);
                for(int x=1;x<=radius;x++)acc=acc+at(x,y);
                for(int x=0;x<w;x++){
                    mid[y*w+x]=acc*factor;
                    acc=acc+at(min(w-1,x+radius+1),y)-at(max(x-radius,0),y);
                }
            }
            vector<Pixel> sums(w);
            for(int y=-radius;y<=radius;y++)for(int x=0;x<w;x++)
                sums[x]=sums[x]+mid[max(0,y)*w+x];
            for(int y=0;y<h;y++)for(int x=0;x<w;x++){
                at(x,y)=sums[x]*factor;
                sums[x]=sums[x]+mid[min(h-1,y+radius+1)*w+x]-mid[max(y-radius,0)*w+x];
            }
        }
    }
};
// Fast diffusion and depth-dependent background defocus for character portraits.
inline float focus=2,aperture=3.8f,bloom=.36f,grain=2.0f;
inline void develop(){
 if(W<32||H<32||focus<=0)return;
 constexpr float unit=sizeof(Channel)==2?1.f/257:1.f;
 auto source=[](int k)->Pixel{return {rgb[3*k]*unit,rgb[3*k+1]*unit,rgb[3*k+2]*unit};};
 Layer soft(W/4,H/4),light(W/4,H/4);
 for(int y=0;y<soft.h;y++)for(int x=0;x<soft.w;x++){
  Pixel sum{},high{};
  for(int j=0;j<4;j++)for(int i=0;i<4;i++){
   Pixel p=source((4*y+j)*W+4*x+i);
   sum=sum+p;high=high+p*clamp((max({p.r,p.g,p.b})-118.f)/99.f,0.f,1.f);
  }
  soft.at(x,y)=sum*(1.f/16);light.at(x,y)=high*(1.f/16);
 }
 soft.blur(max(1,W/410));light.blur(max(1,W/175));
 uint32_t state=uint32_t(frame)*27917u;
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){
  int k=y*W+x;
  float u=(x-1.5f)*.25f,v=(y-1.5f)*.25f;
  float a=clamp((abs(depth[k]-1.f/focus)-.035f)*aperture,0.f,1.f);
  Pixel p=source(k);
  if(a>0)p=p+(soft.sample(u,v)-p)*(a*a*(3-2*a));
  p=p+light.sample(u,v)*bloom;
  float dx=float(x)/W-.5f,dy=float(y)/H-.5f;
  float vignette=1.05f-.89f*dx*dx-.69f*dy*dy;
  state=1664525u*state+1013904223u;
  float noise=grain*(int(state>>16)-32768)/32768.f;
  p=p*vignette+Pixel{noise,noise+.5f,noise+1.6f};
  rgb[3*k]=channel(p.r);rgb[3*k+1]=channel(p.g);rgb[3*k+2]=channel(p.b);
 }
}
}
