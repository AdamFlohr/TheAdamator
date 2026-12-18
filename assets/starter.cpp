#include "human.hpp"

// A simple two-person mark rehearsal. Coordinates are in meters, Z is up.
// Neutral figures face -Y. Rotate around Z to turn them.
void actor(V mark, F turn, int coat, F step, F wave){
 if(human::medium()){
  human::Body body;
  body.jacket=coat;
  body.longHair=coat==0xd45a23;
  body.hair=body.longHair?0x6d371f:0x33201b;
  human::Pose pose;
  pose.stride=step;pose.wave=wave;
  human::figure(body,mark,turn,pose);
  return;
 }
 T save=obj;
 obj=save*yaw(mark,turn);
 V hip={0,0,.93+.025*abs(step)};
 tube(hip,hip+Z*.48,.155,.205,coat);
 rod(hip+Z*.46,hip+Z*.61,.07,skin);
 oval(hip+Z*.72,{.127,.137,.158},skin);
 oval(hip+V{0,0,.81},{.137,.15,.094},dark);
 oval(hip+V{0,-.134,.70},{.029,.038,.034},skin);
 for(int side:{-1,1}){
  V start=hip+X*(side*.094),ankle={side*.11,side*step*.235,.08};
  V knee=mix(start,ankle,.50)-Y*.055;
  rod(start,knee,.083,dark);rod(knee,ankle,.07,dark);
  oval(ankle-Y*.055,{.079,.15,.08},black);
  V shoulder=hip+V{side*.21,0,.42};
  F lift=side>0?wave:0;
  V elbow=shoulder+V{side*(.055+.22*lift),-.06-side*.10*step,-.30+.24*lift};
  F a=lift*2.75+.2;
  V hand=elbow+V{side*.045,-.285*sin(a),-.285*cos(a)};
  rod(shoulder,elbow,.078,coat);rod(elbow,hand,.064,coat);
  oval(hand,{.065,.064,.083},skin);
 }
 obj=save;
}
void stage(){
 box({0,0,-.05},{24,24,.1},0xa8b6b8);
 box({0,4,2},{18,.1,4},0x55717b);
 F approach=ease(0,3.5);
 actor({-3+2.15*approach,0,0},1.2,0x1463cd,
       sin(t*8)*sin(approach*pi),0);
 actor({.85,0,0},-1.2,0xd45a23,0,ease(4.15,4.85)-ease(6.4,7.3));
}
void camera(){
 depthRange(t<4 ? 4.5 : 1.5,20.);
 if(t<4) look({0,-6.8,1.6},{-.65,0,1.05},1.10);
 else look({-1.52,-.71,1.66},{.78,0,1.49},1.20+.08*ease(4,8));
}
