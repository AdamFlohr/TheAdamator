#pragma once
#include "human.hpp"
// Adapt the seated poses to the same head, clothing and limb kit as the standing actors.
namespace cast {
using namespace human;
void face(bool passenger,F a,F tilt,V p,F wind){
 Scope local;
 obj=obj*yaw(p,a)*roll(O,tilt)*yaw(O,pi)*scale(1.36);
 Body b;b.complexion=0xf1ae85;b.hair=passenger?0xe7a854:0xbd7137;
 F blink=passenger?bell((t-2.62)/.05)+bell((t-6.28)/.05):bell((t-1.15)/.055);
 portrait(b,wind,blink,passenger?1:2);
}
void seated(V hip,V chest){
 Scope local;
 Body b;b.jacket=0xbd5929;
 obj=obj*yaw(hip,pi)*roll(O,(chest.x-hip.x)*1.95)*scale(1.17)*pitch(O,.045);
 jacket(b);
 shell({{.411,.113,.102},{.447,.125,.118},{.484,.114,.098},
        {.506,.078,.081}},0xf2bd6a,20);
}
void upper(V h,V w,V b,V a,V c,V face){
 sweep({{h,.169},{mix(h,w,.65),.143},{w,.131},{mix(w,b,.56),.157},{b,.14}},suit,18);
 sweep({{a,.07},{mix(a,c,.37),.123},{mix(a,c,.69),.123},{c,.079}},suit,18);
 sweep({{b,.094},{mix(b,face,.58),.069},{face,.068}},skin,16);
 sweep({{b+Z*.023,.125},{mix(b,face,.41),.102},{mix(b,face,.53),.078}},0xf5ebd9,16);
}
void seatedArm(V a,V b,V c,int col){
 sleeve(a,b,mix(b,c,.83),col,1.1);
 V dir=(c-b).norm(),normal=abs(dir.dot(Z))<.95?Z:Y;
 V u=dir.cross(normal).norm(),v=dir.cross(u);
 Scope local;
 obj=obj*T{c,u,v,dir};
 oval({0,0,-.013},{.042,.039,.061},skin,14,8);
 for(int j=0;j<4;j++){
  F x=(j-1.5)*.019;
  sweep({{{x,-.020,-.002},.0105},{{x,-.028,.027},.0105},
         {{x,-.008,.046},.010},{{x,.017,.043},.008}},skin,8);
 }
 sweep({{{-.026,.016,-.027},.016},{{-.036,.028,.005},.013},{{-.017,.026,.024},.01}},skin,9);
}
}
