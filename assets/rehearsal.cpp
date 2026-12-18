#include "human.hpp"
using namespace human;
void stage(){
 sun=V{-.55,-.78,.87}.norm();
 box({0,0,-.061},{20,20,.12},0xb7c9d6);
 box({0,3.4,2},{22,.05,6},0x7e98ae);
 Body a,b;
 a.jacket=0xb94825;a.hair=0x6d371f;a.height=1.67;
 b.longHair=false;b.jacket=0x115080;b.hair=0x2c1a18;b.complexion=0xb8704e;
 b.shoulders=1.14;b.waist=1.10;b.build=1.085;b.height=1.82;
 F walk=5*sat((t-.1)/2.6);
 F turn=ease(2.8,3.82),wave=ease(4,4.69)-ease(6,6.85);
 V p={-.65,-.08,0},q={.66,0,0};
 Pose l,r;
 // Five alternating steps. Keep each supporting foot still in world space.
 F feet[2]={},lift[2]={};
 for(int i=0;i<5;i++){
  F u=sat(walk-i),d=(i==0||i==4)?.48:.96;
  feet[i%2]+=d*u*u*(3-2*u);
  lift[i%2]+=sin(pi*u)*sin(pi*u);
 }
 F center=(feet[0]+feet[1])*.5;
 q.y=1.92-center;
 r.stride=(feet[1]-feet[0])/.54;r.lift=lift[1]-lift[0];
 r.plant=true;
 for(int i=0;i<2;i++)r.ankles[i]={(2*i-1)*.102,(center-feet[i])/1.052,.073+.102*lift[i]};
 l.headTurn=.51*(1-turn)+.16*sin(t*2);l.nod=.052*cos(t*3.7);
 l.wave=wave;l.wavingSide=-1;l.turn=-.09*turn;l.blink=bell((t-4.95)/.055);
 r.headTurn=-.59*(1-turn)+.16*cos(t*1.4);r.turn=.11*r.stride-.34*(1-turn);r.nod=.12*sin(6*t)*wave;
 r.blink=bell((t-5.34)/.06);
 for(V mark:{p,q}){
  oval(mark+V{0,.06,0},{.41,.26,.001},0x879dac,36,4);
  oval(mark+V{0,0,.001},{.27,.18,.001},0x657e90,24,4);
 }
 figure(a,p,.74-.39*turn,l);
 figure(b,q,0,r);
}
void camera(){
 if(t<4){
  look({.3,-5.3,1.20},{0,.03,.95},1.29);
  depthRange(4.35,8.);
 }else{
  F s=ease(4,8);
  look({-1.+.94*s,-2.25,1.55},{-.74,0,1.42},1.46+.11*s);
  depthRange(1.74,5.1);
 }
}
