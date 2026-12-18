#include "actor.hpp"
// Four nearly orthographic elevations and two close-ups of the same rested mesh.
bool detail;
F heightM=1.84;
void backdrop(){
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){
  int i=y*W+x;
  if(depth[i])continue;
  F v=F(y)/H,u=(x-W*.5)/H;
  F glow=exp(-2.05*((v-.51)*(v-.51)+.38*u*u));
  F shade=0;
  if(!detail){
   F h=(v-.935)/.02;
   shade=exp(-h*h-85*u*u)*.82+.22*exp(-h*h*.2-30*u*u);
  }
  V color=(V{29,39,50}+V{38,43,47}*glow)*(1.-min(.7,shade));
  rgb[3*i]=channel(color.x);rgb[3*i+1]=channel(color.y);rgb[3*i+2]=channel(color.z);
 }
}
void stage(){
 const char *path=getenv("ADAMATOR_ACTOR");
 if(!path)throw runtime_error("Set ADAMATOR_ACTOR");
 if(getenv("ADAMATOR_HEIGHT"))heightM=atof(getenv("ADAMATOR_HEIGHT"));
 detail=frame>=4;
 finishPass=backdrop;
 F angle[]={0,-pi*.243,-pi*.5,pi,-pi*.5,-pi*.205,0,pi*.45};
 sun=V{-.59,-.78,.71}.norm();
 actor::keyColor={1.12,1.01,.92};actor::fill={.41,.45,.51};
 actor::back=V{.7,.39,.36}.norm();actor::rimColor={.47,.63,.85};
 actor::place(path,O,angle[frame],0);
}
void camera(){
 F span=heightM*(detail?.179:1.15);
 F h=heightM*(detail?.922:.5);
 F dist=span*(detail?7:25);
 look({0,-dist,h},{0,0,h},.5625*dist/span);
}
