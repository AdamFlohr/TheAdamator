#include "previs.hpp"
#include <array>

constexpr F panelY=0.09, baseline=1.31, heightPerRate=.00515;
constexpr F firstX=-5.12, stepX=.35;
constexpr array<F,30> rate={
 636.6,611.0,567.6,523.0,506.5,504.5,494.4,475.8,463.2,469.0,
 479.3,471.8,458.6,431.9,404.5,387.1,387.8,369.1,361.6,373.7,
 397.5,394.9,383.4,380.8,398.5,387.0,388.7,379.5,362.9,327.6
};

F gaussian(F x, F y, F sx, F sy) {
 return exp(-.5*(x*x/(sx*sx)+y*y/(sy*sy)));
}

V backdrop(F x, F y) {
 const F sweep=gaussian(x-.28-.54*(1.-y),y-.41,.125,.52);
 const F spill=gaussian(x-.27,y-.47,.45,.48);
 const F pool=gaussian(x-.58,y-.81,.37,.105);
 const F shadow=gaussian(x-.50,y-.795,.27,.041);
 const F edge=gaussian(x-.49,y-.47,.56,.70);
 return V{8,11,15}+V{13,15,18}*edge+V{21,26,34}*spill+
        V{30,34,41}*sweep+V{18,13,7}*pool-V{11,11,12}*shadow;
}

V gradeSurface(const Tri& face, V center, V normal, V view) {
 const V key=V{-.58,-.70,.55}.norm();
 const V rimLight=V{.71,-.28,.64}.norm();
 const F keyAmount=max(0.,normal.dot(key));
 const F edgeAmount=max(0.,normal.dot(rimLight));
 const F wash=face.col==0x242b30 ? .54 :
     gaussian(center.x+2.4+.58*(center.z-3.2),center.z-3.4,4.8,3.6);
 const V base=color(face.col);
 if(face.col&0x2000000) return base;
 const F reflection=pow(max(0.,normal.dot((key+view).norm())),18);
 return base.mul({.54+.53*keyAmount+.12*wash,
                  .56+.48*keyAmount+.15*wash,
                  .62+.40*keyAmount+.18*wash})+
        V{5,6,8}*wash+V{6,7,9}*edgeAmount+V{5,4,3}*reflection;
}

void stage() {
 box({0,.24,3.12},{11.98,.29,4.88},0x242b30);
 // Fine bevels along the edges of the shallow panel.
 box({0,.075,5.559},{11.98,.06,.022},0x586264);
 box({-5.979,.075,3.12},{.022,.06,4.88},0x505760);
 box({0,.073,.684},{11.98,.045,.021},0x363a3d);

 for(int level=0;level<=700;level+=100) {
  const F z=baseline+level*heightPerRate;
  const int gray=level==0?0x748081:0x3d484e;
  box({.0,panelY-.007,z},{10.66,.018,level==0?.018:.01},gray);
 }
 for(size_t i=0;i<rate.size();++i) {
  const F h=rate[i]*heightPerRate;
  const F x=firstX+stepX*i;
  const bool endpoint=i==0||i==rate.size()-1;
  const int copper=endpoint?0xd89e63:0xa87650;
  box({x,-.065,baseline+h*.5},{.233,.31,h},copper);
  box({x,-.107,baseline+h-.014},{.235,.233,.021},endpoint?0xfbd1a1:0xc29367);
 }
}

void camera() {
 const F progress=ease(.27,5.85);
 look(mix({-3.46,-18.6,5.22},{.08,-17.85,4.28},progress),
      {0,0,3.73},.955);
 depthRange(15,26);
}
