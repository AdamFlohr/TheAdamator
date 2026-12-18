#include "actor.hpp"
#include "optics.hpp"
// Portrait for a 1.84 m adult, feet at the origin, facing -Y.
void stage(){
 const char *file=getenv("ADAMATOR_ACTOR");
 if(!file)throw runtime_error("Set ADAMATOR_ACTOR to a local .act file");
 finishPass=optics::develop;
 sun=V{-.72,-.51,.56}.norm();
 actor::keyColor={1.20,.89,.65};actor::fill={.24,.31,.42};
 actor::back=V{.76,.45,.48}.norm();actor::rimColor={.25,.69,1.16};
 box({0,6,1.7},{22,.3,9},0x209101a);
 for(int i=-7;i<=7;i++){
  F x=i*1.1;
  box({x,5.6,1.6},{1.04,.13,4},i%3==0?0x2112534:0x20c1621);
  for(int j=0;j<5;j++)box({x,5.49,.46+.35*j},{1,.05,.02},0x2050c13);
  if(i%2==0){
   box({x,5.19,2.43},{.93,.06,.047},0x2acf4ff);
   for(int j=0;j<3;j++)oval({x+.16*j-.21,5.17,1.19},{.043,.041,.05},0x2ff853a,12);
  }
 }
 for(int i=-4;i<=4;i++){
  F x=i*2.25+1.05;
  box({x,3.67,1.7},{.42,.43,6},0x20a111a);
  box({x-.211,3.45,1.75},{.041,.03,4},0x22b4859);
  box({x+.16,3.4,1.82},{.057,.04,1.42},i%2?0x2ffb66b:0x275d4fa);
  box({x+.15,3.39,1.01},{.116,.06,.061},0x2ffe7cb);
 }
 actor::place(file);
}
void camera(){
 F a=ease(-.6,3.7);
 look({.53-1.05*a,-1.56+.18*a,1.48+.13*a},{-.055+.087*a,0,1.53+.06*a},1.17+.12*a);
 optics::aperture=2.8;optics::focus=(V{0,-.115,1.67}-cam).dot(D);
 depthRange(.7,8.);
}
