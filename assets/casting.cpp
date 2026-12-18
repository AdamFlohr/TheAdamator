#include "actor.hpp"
void stage(){
 const char *file=getenv("ADAMATOR_ACTOR");
 if(!file)throw runtime_error("Set ADAMATOR_ACTOR to a local .act file");
 sun=V{-.72,-.73,.74}.norm();
 box({0,0,-.05},{16,16,.1},0x343945);
 box({0,3.4,2.7},{16,.1,6},0x2c3646);
 for(int s:{-1,1}){
  box({s*1.75,3.2,2.4},{.042,.018,5},0x2ffda99);
  box({s*1.68,3.2,2.4},{.014,.018,5},0x28aa0b5);
 }
 oval({0,0,.003},{.52,.33,.002},0x262b36,40);
 oval({0,0,.007},{.35,.21,.002},0x161c26,40);
 actor::place(file);
}
void camera(){
 F a=ease(0,4);
 look({1.56-2.9*a,-4.07,1.24},{0,0,.91},1.04);
 depthRange(2.,10.);
}
