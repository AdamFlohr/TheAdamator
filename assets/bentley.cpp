#include "previs.hpp"
// Select the approved close-up by default. Set false for the earlier wide profile.
constexpr bool closeUp=true;
#include "bentley.hpp"

void stage(){
 lightRegion=[](V h){return abs(h.x-1.4)<1.4&&abs(h.y)<1.6;};
 int burst=frame%32;flash=(frame>29&&burst<19&&burst%4<=1)?1.:0.;
 shake=burst<17&&frame>29?.032*exp(-((burst+3)%4)):0;
 city();cruiser();
 obj=roll({0,0,.01*sin(t*9)},.01*sin(t*5));
 bentley();bre();toni();
}

void camera(){
 if(frame<96){
  depthRange(1.28,65.);
  look({.255,3.39,1.686},{.268,0,1.48},1.025);
 }else if(closeUp){
  depthRange(.91,48.);
  F move=(t-4)*.25;
  look({2.12-.05*move,-1.52+.045*move,1.885-.03*move},
       {1.288,.005,1.557+.012*move},1.052+.035*move);
 }else{
  depthRange(1.,36.);
  F move=(t-4)*.139;
  look({2.58-.21*move,.37-.085*move,1.655-.06*move},
       {1.05+.06*move,-.84+.075*move,1.431+.018*move},.476+.027*move);
 }
}
