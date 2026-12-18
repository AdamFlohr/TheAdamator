#include "human.hpp"
#include "lens.hpp"
using human::Scope; using human::size; using human::shell; using human::sweep;
double sq(double a){return a*a;}
double pulse(double a){return 1/(1+a*a);}
const int ebony=0x171f27, dye=0x223044, tac=0x273747, velcro=0x11161c, ivory=0xffeed2, sand=0xb19976, web=0x574936, ember=0xb7502e, denim=0x314352, knit=0x2d292a, flesh=0xdca47b, clay=0xbc8464, metal=0x1a0b5bc, brass=0x1ecb355;
const int RED=0x3000000,ICE=0x4000000,LAMP=0x5000000,ROAD=0x6000000,HEAD=0x7000000;
void cord(vector<V> p,F r,int col){for(int j=1;j<p.size();j++)rod(p[j-1],p[j],r,col,6);}
T along(V a,V b,V ref=X){
 V n=(b-a).norm();if(abs(n.dot(ref))>.94)ref=Y;
 V y=n.cross(ref).norm();return {a,y.cross(n),y,n};
}
V hinge(V a,V b,V guide,double len1,double len2){
 V d=b-a;F h=d.len();d=d.norm();V n=(guide-d*d.dot(guide)).norm();
 F x=(h*h+len1*len1-len2*len2)/(2*h);
 return a+d*x+n*sqrt(max(.00018,len1*len1-x*x));
}
void letter(V pos,F sz,int c){
 Scope scope; obj=obj*T{pos}*size(sz,sz,sz);
 // Five-column block lettering
 const int text[6][7]={{30,17,17,30,16,16,16},{14,17,17,17,17,17,14},{16,16,16,16,16,16,31},{31,4,4,4,4,4,31},{15,16,16,16,16,16,15},{31,16,16,30,16,16,31}};
 for(int k=0;k<6;k++)for(int i=0;i<7;i++)for(int j=0;j<5;j++)if(text[k][i]&(16>>j)){
  V p{(k*6.+j-17)*.83,0.,3.-i};V a=X*.46,b=Z*.54;
  quad(p-a-b,p+a-b,p+a+b,p-a+b,c);
 }
}
void head(bool cop){
 int c=cop?flesh:clay;
 if(cop){
  human::Body b;b.complexion=flesh;human::portrait(b);return;
 }
 // Soft planar brow, cheek and jaw. No photographic texture.
 shell({{-.111,.026,.029,-.064},{-.102,.045,.055,-.043},{-.082,.063,.076,-.024},{-.050,.074,.092,-.011},{-.027,.081,.103,-.003},{-.014,.082,.104,0},{.004,.083,.099,.004},{.022,.084,.107,.003},{.051,.082,.106,.004},{.074,.077,.098,.007},{.095,.064,.083,.010},{.111,.048,.059,.012},{.12,.032,.037,.013},{.125,.012,.015,.014}},c,28);
 for(int s:{-1,1}){
  oval({s*.081,.003,-.013},{.014,.021,.032},c,12,8);
  oval({s*.092,.002,-.012},{.004,.013,.019},human::tone(c,.77),9);
 }
 if(!cop){
  shell({{.010,.092,.114},{.068,.097,.122},{.11,.082,.1,.013},{.139,.054,.067,.02},{.149,.02,.026,.028}},knit,22);
  shell({{-.003,.092,.114},{.006,.098,.122},{.048,.099,.126},{.055,.095,.121}},0x40383a,28);
  for(int j=0;j<56;j++){F a=j*Tau/56;rod({.098*cos(a),.122*sin(a),.005},{.098*cos(a),.125*sin(a),.048},.0018,knit,5);}
 }
}
void fold(V a,V b,F r,int c,int n=4){
 Scope sc;obj=along(a,b);F l=(b-a).len();
 for(int j=0;j<n;j++){
  double z=l*(j+1)/(n+1);Scope s;obj=obj*pitch({0,0,z},.095*sin(j*4+1))*roll(O,.075*cos(j*5));
  double rad=r*(.95+.044*sin(j*2));
  shell({{-.021,rad*.94,rad*.93},{-.005,rad*1.04,rad*1.03},{.007,rad*1.02,rad},{.019,rad*.91,rad*.90}},c,14);
 }
}
void shoe(V ankle,F s,bool officer){
 Scope ss;obj=yaw(ankle,-s*(officer?.22:.65))*pitch(O,officer?-1.17:-1.38);
 int c=officer?ebony:0x353a3e;
 oval({0,-.052,-.038},{.059,.142,.054},c,16);
 oval({0,-.065,-.075},{.062,.15,.022},officer?velcro:0xb6a78b,16);
 oval({0,-.138,-.045},{.059,.066,.038},c,14);
 for(int i=0;i<7;i++)box({0,-.182+.036*i,-.092},{.092,.017,.009},officer?0x22252b:0x605e58);
 for(int i=0;i<5;i++)rod({-.035,-.116+.017*i,-.006+.005*i},{.035,-.11+.017*i,-.006+.005*i},.004,officer?0x575656:0xb0a08b);
}
void trousers(V hip,V knee,V ankle,int s,bool cop){
 int c=cop?sand:denim, seam=cop?0x8b785b:0x283643;
 V q=mix(hip,knee,.76);
 sweep({{hip,.101},{mix(hip,knee,.31),.11},{q,.085},{knee,.079}},c,16);
 oval(knee,{.084,.083,.083},c,16);
 sweep({{knee,.079},{mix(knee,ankle,.32),.084},{mix(knee,ankle,.68),.067},{mix(knee,ankle,.84),.071},{mix(knee,ankle,.92),.064},{ankle,.052}},c,16);
 fold(mix(knee,hip,.28),knee,.089,c,3);fold(mix(knee,ankle,.73),mix(knee,ankle,.95),.071,c,3);
 if(cop){
  Scope x;obj=along(hip,knee);F l=(knee-hip).len();
  box({s*.096,0,l*.49},{.026,.138,.15},seam);
  box({s*.111,0,l*.49},{.016,.13,.14},c);
  box({s*.12,0,l*.37},{.01,.144,.042},seam);
  for(int i:{-1,1})oval({s*.127,i*.044,l*.37},{.005,.008,.008},web);
 }
 shoe(ankle,s,cop);
}
V skull,grip[2],chest;
void vest(){
 shell({{-.052,.17,.122},{.01,.19,.132},{.16,.174,.13},{.31,.21,.15},{.429,.235,.144},{.49,.217,.108},{.55,.099,.084}},dye,18);
 shell({{.089,.192,.142},{.12,.201,.149},{.34,.222,.166},{.427,.211,.153},{.476,.184,.129}},tac,18);
 box({0,-.145,.297},{.316,.056,.288},ebony);
 box({0,-.178,.373},{.315,.015,.094},velcro);
 letter({0,-.187,.372},.00935,ivory);
 for(int j=0;j<3;j++)for(int i=-3;i<=3;i++)box({i*.044,-.178,.19+j*.045},{.04,.011,.026},tac);
 for(int s:{-1,1}){
  box({s*.134,-.069,.47},{.067,.18,.085},ebony);
  box({s*.134,-.16,.475},{.062,.013,.039},velcro);
  box({s*.134,-.17,.47},{.048,.006,.012},tac);
  box({s*.117,-.172,.139},{.074,.043,.117},velcro);
  box({s*.117,-.199,.17},{.075,.01,.044},dye);
 }
 // Duty belt, fasteners, radio and coiled lead
 shell({{-.014,.189,.15},{.001,.199,.155},{.064,.199,.155},{.07,.19,.145}},velcro,26);
 box({0,-.156,.033},{.081,.016,.056},0x655b51);
 for(int s:{-1,1})for(int j=0;j<4;j++){
  Scope q;obj=obj*yaw(O,s*(.68+.48*j));box({0,-.181,.028},{.079,.065,.124},ebony);
  box({0,-.218,.056},{.08,.012,.058},velcro);oval({0,-.227,.04},{.007,.005,.007},metal);
 }
 box({.2,.064,.08},{.086,.076,.165},velcro);
 rod({.22,.05,.15},{.25,.072,.292},.006,velcro);
 box({.138,-.166,.464},{.069,.041,.083},velcro);
 for(int i=0;i<5;i++)box({.138,-.19,.449+i*.008},{.049,.007,.003},0x515862);
 cord({{.15,-.17,.496},{.17,-.135,.543},{.174,-.048,.565},{.17,.1,.511},{.185,.144,.39},{.224,.09,.151}},.007,velcro);
 oval({-.124,-.176,.462},{.037,.01,.045},brass,8);
 rim({-.124,-.186,.462},Y,.022,.004,brass);oval({-.124,-.189,.462},{.016,.004,.016},0x303539);
}
void manacle(V p,int s,double close){
 Scope sc;obj=T{p}*yaw(O,-s*.23);
 for(int i=0;i<2;i++){
  Scope k;
  if(i) obj=obj*T{{0,0,-.041}}*roll(O,s*1.6*(1-close))*T{{0,0,.041}};
  for(int j=0;j<19;j++){
   F a=pi*j/19,b=pi*(j+1)/19;
   auto arc=[&](F u,F r,F y){return V{(i?s:-s)*sin(u)*r,y,-cos(u)*r};};
   for(int d:{-1,1}){
    F y=d*(i?.004:.008);
    quad(arc(a,.035,y),arc(a,.044,y),arc(b,.044,y),arc(b,.035,y),metal);
    F r=d==1?.044:.035;
    quad(arc(a,r,y),arc(b,r,y),arc(b,r,-y),arc(a,r,-y),metal);
   }
  }
 }
 box({0,0,.041},{.044,.024,.028},metal);
 box({0,0,.055},{.03,.019,.003},chrome);
 rod({0,-.014,.043},{0,.014,.043},.004,velcro);
 for(int k:{-1,1})rod({k*.016,-.013,.041},{k*.016,.013,.041},.0025,chrome);
 rim({-s*.024,0,.047},Y,.009,.0036,chrome,16);
}
void figures(){
 F settle=ease(0,1.39),lean=.50+.29*ease(.12,1.25)-.33*ease(1.42,2.35)+.38*ease(2.44,3.54)-.19*ease(3.6,4.4)+.15*ease(4.42,5.22)-.42*ease(5.57,7.38)+.014*sin(4*t);
 F exhale=sin(t*3.4)*.004;
 lean+=.18*(1-settle)-.20*ease(2.62,3.19)*(1-ease(5.62,6.3));
 V pelvis={.105*(1-settle)+.019*sin(2.55*t),.135+.027*(1-settle)+.012*cos(t*2),.341+.109*(1-settle)+exhale+.024*sq(sin(pi*settle))};
 T spine=yaw(pelvis,.08*sin(t*2.4)-.09*(1-settle))*pitch(O,lean);
 chest=spine({0,-.12,.39});
 // Prone subject
 oval({0,.026,.135},{.191,.218,.119},denim,18,10);
 for(int s:{-1,1}){
   V knee{s*(.176+.045*s),.527,.09};
   V ankle{s*(.27+.053*s+.055*(1-ease(.2,2.1))),.948,.086};
   trousers({.094*s,.075,.12},knee,ankle,s,false);
 }
 {
  Scope body; obj=pitch({0,-.011,.119+exhale*.36},pi*.5);
  shell({{-.045,.159,.089},{.001,.18,.115},{.05,.19,.115},{.1,.17,.115},{.19,.18,.124},{.34,.21,.134},{.45,.219,.132},{.5,.179,.115},{.536,.089,.081}},ember,20);
  shell({{.014,.187,.12},{.059,.187,.12}},0x81331e);
  for(int i=0;i<4;i++)oval({0,.044,.084+.037*i},{.179,.078,.036},ember,16);
 }
 oval({0,-.532,.142},{.163,.107,.123},0x893b24,18);
 oval({0,-.491,.212},{.148,.11,.068},ember,18);
 for(int j=0;j<4;j++)cord({{-.135,-.488,.179+j*.013},{-.084,-.434,.25+j*.008},{0,-.418,.262+j*.006},{.089,-.432,.246+j*.008},{.135,-.502,.18+j*.013}},.008,0x9f452b);
 {Scope h;obj=pitch({.009,-.664,.105},pi/2)*yaw(O,1.23+.09*ease(1,2)-.076*ease(3,5));head(false);}
 for(int s:{-1,1}){
   V knee={s*.307,-.134,.079};
   if(s>0)knee=knee+V{.152*(1-settle),.1*(1-settle),.308*(1-settle)};
   V ankle={s*.368,.253,.086};
   if(s>0)ankle=ankle+V{.172*(1-settle),-.273*(1-settle),.062*sin(settle*pi)};
   trousers(pelvis+V{s*.102,0,-.035},knee,ankle,s,true);
 }
 oval(pelvis-Z*.021,{.184,.158,.124},sand,20);
 {Scope v;obj=spine;vest();}
 F alert=ease(6.27,7.52);skull=spine({0,-.043,.682});
 tube(spine({0,.004,.478}),skull,.097,.074,flesh,44);
 {Scope collar;obj=spine; shell({{.477,.14,.118},{.516,.132,.112},{.561,.112,.105}},ebony,28);
  for(int side:{1,-1})quad({side*.099,-.041,.577},{side*.039,-.113,.544},{side*.081,-.161,.462},{side*.141,-.108,.518},dye);
 }
 {Scope h;obj=T{skull}*yaw(O,-.09+.125*sin(2.6*t)+alert*1.22)*pitch(O,1.029+.11*sin(t*2.7)-.818*alert)*size(1.105,1.05,1.052);head(true);}
 for(int s:{-1,1}){
   F x=s==1?ease(1.52,3.04):ease(3.21,4.96);
   V shoulder={.178*s,-.434,.15+.047*x};
   V target={s*.069,-.258+.008*s,.327+exhale};
   V wrist=mix({s*.498,-.422-s*.065,.052},target,x)+V{.043*s*sin(x*pi),.055*sin(pi*x),.082*sin(pi*x)};
   grip[(s+1)/2]=wrist;
   V elbow=hinge(shoulder,wrist,{.82*s,1.6,-.46},.307,.286);
   elbow.z=max(.079,elbow.z);
   oval(shoulder,{.093,.095,.095},ember,16);
   sweep({{shoulder,.091},{mix(shoulder,elbow,.38),.087},{mix(shoulder,elbow,.85),.074},{elbow,.071}},ember,16);
   oval(elbow,{.074,.075,.075},ember,14);
   V end=mix(elbow,wrist,.78);
   sweep({{elbow,.069},{mix(elbow,end,.28),.077},{mix(elbow,end,.76),.061},{end,.055}},ember,16);
   fold(mix(shoulder,elbow,.75),elbow,.076,ember,3);
   fold(mix(elbow,end,.4),end,.064,ember,3);
   tube(mix(elbow,end,.91),end,.063,.052,0x83301c);
   V dir=mix({s*.76,-.64,0.},{-.22*s,-.97,-.17},x).norm();
   sweep({{end,.04},{mix(end,wrist,.56),.034},{wrist,.028},{wrist+dir*.022,.03}},clay,14);
   human::hand(wrist,dir,{-.13*s,0,-1},s,clay,.28+x*.24,.29);
 }
 // Match cut from the mount to the first cuff.
 F lock=ease(4.94,5.31);
 if(frame>=73){
   V a=grip[1],b=grip[0]+Z*(.092*(1-ease(4.36,5.04)));
   F r=ease(4.41,4.95);b=mix(a+V{-.114,-.042,-.024},b,r);
   manacle(a,1,1);manacle(b,-1,lock);
   V last=a+V{-.026,.004,.046};
   for(int i=1;i<=5;i++){
    F u=i*.2;V next=mix(a+V{-.026,.004,.046},b+V{.026,.004,.046},u)-Z*(sin(pi*u)*(.014+.021*(1-r)));
    V m=(last+next)*.5; F rad=(last-next).len()*.5+.003;
    Scope l;obj=along(m,m+next-last)*size(.009,.009,rad);rim(O,i%2?Y:X,1,.26,chrome,12,5);last=next;
   }
 }
 for(int s:{-1,1}){
   V a=spine({s*.222,.002,.448});
   F reach=s>0?ease(.92,1.72):ease(2.6,3.26);
   V hand=grip[(s+1)/2]+V{.057*s,.051,.057};
   if(s<0)hand=hand+Z*(.031*sin(ease(3.2,5.45)*pi));
   hand=mix({s*.17,-.406,.314},hand,reach);
   F pull=ease(5.35,6.47);
   hand=mix(hand,{s*.186,-.245,.255},pull)+Z*(.034*sin(pull*pi));
   V e=hinge(a,hand,{s*.64,.95,.03},.324,.293);
   V upper=mix(a,e,.64);
   oval(a,{.101,.103,.108},dye,16,10);
   sweep({{a,.1},{mix(a,e,.33),.104},{upper,.089}},dye,18);
   tube(mix(a,e,.58),upper,.096,.094,ebony,16);
   V start=mix(a,e,.46);
   sweep({{start,.078},{mix(a,e,.67),.078},{mix(a,e,.83),.066},{e,.054}},flesh,16);
   oval(e,{.054,.054,.055},flesh,16);
   sweep({{e,.053},{mix(e,hand,.237),.061},{mix(e,hand,.54),.049},{hand,.033}},flesh,16);
   {Scope arm;obj=along(a,e);F length=(e-a).len();
    oval({s*.096,0,.295*length},{.015,.057,.064},ebony,12);
    oval({s*.109,0,.295*length},{.006,.046,.052},brass,9);
    oval({s*.114,0,.295*length},{.004,.038,.044},dye,9);
    oval({s*.118,0,.295*length},{.004,.019,.024},brass,7);
   }
   tube(mix(e,hand,.81),hand,.049,.039,velcro,16);
   if(s>0)oval(mix(e,hand,.864)+X*.035,{.015,.026,.027},metal,12);
   V aim=mix({-.18*s,-.96,-.18},{-.639*s,-.54,-.49},reach*(1-pull));
   human::hand(hand,aim,{s*.15,.15,-1},s,ebony,.6,.13);
 }
}
void car(){
 int steel=0x16232d,glass=0x16242f;
 box({0,0,.57},{1.95,4.43,.48},steel);
 box({0,-1.53,.818},{1.92,1.37,.094},steel);
 box({0,-2.239,.411},{1.93,.113,.132},0x202830);
 box({0,-2.225,.65},{1.24,.068,.28},black);
 for(int i=-3;i<=3;i++)box({0,-2.26,.65+i*.036},{1.1,.018,.011},metal);
 box({0,.236,1.038},{1.747,2.29,.61},glass);
 box({0,.236,1.376},{1.83,2.35,.072},steel);
 for(int s:{-1,1}){
   box({.926*s,-.02,.614},{.124,2.24,.54},0xaaaaa4);
   box({.894*s,.135,1.091},{.064,.099,.56},steel);
   rod({.92*s,-1.256,.796},{.86*s,-.903,1.36},.042,steel);
   box({1.02*s,-.839,1.007},{.243,.158,.104},steel);
   for(int k:{-1,1}){
    V w={.89*s,1.45*k,.34};rod(w-X*.142,w+X*.142,.349,black,26);rod(w-X*.153,w+X*.153,.217,steel,16);
   }
   box({s*.759,-2.242,.708},{.389,.086,.133},glass);
   for(int j:{-1,1})rod({s*.759+j*.086,-2.274,.71},{s*.759+j*.086,-2.303,.71},.054,HEAD,14);
   box({s*.389,-2.303,.655},{.264,.025,.074},s==1?RED:ICE);
   box({s*.355,-.257,1.487},{.67,.247,.095},s==1?RED:ICE);
 }
 box({0,-.257,1.427},{1.54,.27,.025},black);
 box({0,-.257,1.541},{1.54,.27,.025},black);
}
void street(){
 seed=1987;
 {Scope q;obj=yaw({-3.84,2.27,0},1.02);car();}
 for(int i=0;i<28;i++){
  F x=-8.1-.23*rand01(),y=2.*i-18,h=3.5+4*rand01();
  box({x-1.5,y,h*.5},{3,1.998,h},0x2f393d);
  for(int k=1;k<=4;k++){int ct=rand01()<.28?LAMP:0x19292e;for(int j=-1;j<=1;j++)box({x+.06,y+j*.39,1.83*k},{.193,.31,.77},ct);}
  if(i%2==0){
   rod({-6.12,y,0},{-6.12,y,3.67},.045,black);rod({-6.12,y,3.67},{-5.66,y,3.67},.042,ebony);
   oval({-5.66,y,3.61},{.208,.18,.065},LAMP);
   box({-6.5,y,.38},{.11,.11,.74},0xc79656);
  }
  box({y,10.28,2.64},{2.,3,5.28},0x354454);
  box({y,8.72,1.92},{1.8,.12,3.8},0x152535);
  if(i%3==0)box({y,8.6,3.68},{1.05,.26,.085},LAMP);
  if(i%5==0)rod({y,5,0},{y,5,4.36},.122,ebony);
 }
 for(int j=0;j<18;j++){
  double r=rand01();
  V v={-8.6+r*12,8.07,1.34+1.35*rand01()};
  if(j%2)rod(v,v+Z*.22,.035,0x1e2c30);
  oval(v,{.052,.051,.06},j%4?LAMP:HEAD,9);
 }
 for(int i=0;i<36;i++){
  F a=Tau*rand01(),r=14+rand01()*8;
  oval({r*cos(a),r*sin(a),.9+rand01()*6},{.09,.09,.09},i%3?LAMP:HEAD);
 }
 for(int i=0;i<8;i++)box({-5.94,4.*i-13,.073},{.39,3.95,.146},0x656766);
 for(int i=0;i<100;i++){
  F x=rand01()*6-3,y=rand01()*5-2.5;
  if(x*x+y*y<.9)continue;
  oval({x,y,.002},{.006+rand01()*.015,.013,.003},i%3?0x464141:0x98734a,5,2);
 }
}
double focus,iris,red,ice;
void camera(){
 F dt=.006*sin(4.5*t)+.003*cos(7*t);
 V point;
 if(frame<73){
  F u=t/3.05;
  look({2.22-.53*u,-1.36-.47*u,.525+.34*u+dt},{0,-.145,.534-.036*ease(.04,1.64)},.835+.172*u);
  point=mix(skull,V{0,-.31,.29},ease(1.12,3.15)*.65);iris=.023;
 }else if(frame<115){
  F u=(t-3.04)/1.76;
  look({1.024-.42*u,-1.49-.09*u,1.31+.05*u},{.034-.091*u,-.23,.373},1.38+.24*u);
  point=grip[1];iris=.034;
 }else if(frame<150){
  F u=(t-4.795)/1.46;
  look({.219-.39*u,-.919,.664+u*.146+dt*.32},{0,-.271,.345},1.21+.095*u);
  point=grip[1]+Z*.032;iris=.021;
 }else{
  F u=(t-6.256)/1.75;
  look({.99-.41*u,-1.63+.18*u,.471+.185*u+dt},mix(chest,skull,.51+.12*u)+Z*.018,1.19+.17*u);
  point=mix(chest,skull,ease(6.2,6.89));iris=.048;
 }
 focus=(point-cam).dot(D);
 red=.12+.88*sq(.5+.5*cos(5.24*t+.41));ice=.17+.83*sq(.5-.5*cos(5.24*t+.41));
}
struct Surface{V c,n;int id;};
vector<Surface> mats;
vector<int> ids;
struct Shadow{
 int w=896;
 V L,A,B;
 vector<float> z;
 void init(V source){
  L=source.norm();A=L.cross(Z).norm()*(w/3.2);B=L.cross(A);
  z.assign(w*w,-1e3);
 }
 V coord(V p)const{return {p.dot(A)+w*.5,p.dot(B)+w*.5,p.dot(L)};}
 F lightAt(V p)const{
  V v=coord(p);int x=v.x,y=v.y;
  if(x<3||y<3||x>w-4||y>w-4)return 1;
  auto s=&z[y*w+x];float q=v.z+.012;
  return .2*((s[0]<q)+(s[2]<q)+(s[-2]<q)+(s[2*w]<q)+(s[-2*w]<q));
 }
} key,rimlight;
template<bool sh>void triangle(V a,V b,V c,int id,Shadow &map){
 int w=sh?map.w:W,h=sh?map.w:H;
 int left=max(0,int(min({a.x,b.x,c.x}))),right=min(w-1,int(max({a.x,b.x,c.x})));
 int top=max(0,int(min({a.y,b.y,c.y}))),bottom=min(h-1,int(max({a.y,b.y,c.y})));
 if(left>right||top>bottom)return;
 V m=b-a,n=c-a;F det=m.x*n.y-n.x*m.y;if(abs(det)<1e-7)return;
 F ux=n.y/det,uy=-n.x/det,vx=-m.y/det,vy=m.x/det;
 auto &z=sh?map.z:depth;
 for(int y=top;y<=bottom;y++){
  F u=(left+.5-a.x)*ux+(y+.5-a.y)*uy,v=(left+.5-a.x)*vx+(y+.5-a.y)*vy;
  for(int x=left,k=y*w+x;x<=right;x++,k++,u+=ux,v+=vx)if(u>=0&&v>=0&&u+v<=1){
   F iz=a.z+u*m.z+v*n.z;
   if(iz>z[k]){z[k]=iz;if(!sh)ids[k]=id;}
  }
 }
}
void draw(int actors){
 key.init({-.21,-.67,1});rimlight.init({-.72,.57,.34});
 depth.assign(W*H,0);ids.assign(W*H,0);mats.clear();mats.push_back({});
 for(int j=0;j<faces.size();j++){
  auto&f=faces[j];
  if(j<actors)for(auto *m:{&key,&rimlight})triangle<true>(m->coord(f.a),m->coord(f.b),m->coord(f.c),0,*m);
  V a=tf(f.a),b=tf(f.b),c=tf(f.c);
  if(min({a.z,b.z,c.z})<=.032)continue;
  V n=(f.b-f.a).cross(f.c-f.a).norm(); V view=(cam-(f.a+f.b+f.c)*(1./3)).norm();if(n.dot(view)<0)n=n*-1;
  int id=f.col; V al=color(id);
  V cp=(f.a+f.b+f.c)*(1./3);
  if(id==flesh&&(cp-skull).len()<.131){
    V nn=(cp-skull).norm();n=(nn*.56+n*.44).norm();
  }
  V col;
  if(id>=RED)col=id==RED?V{1191,33,7}*red:id==ICE?V{10,247,1203}*ice:id==LAMP?V{228,116,45}:V{620,596,462};
  else{
   double v=sat(n.dot(view)),sp=sq(1-v),k=sat(n.dot(key.L)),bri=sat(n.dot(rimlight.L));
   double soft=sat(n.dot(V{.42,-.78,.32}));
   V fill=V{.16,.23,.32}+V{.22,.245,.3}*soft;
   V redblue=V{1.,.084,.021}*red+V{.054,.44,1.18}*ice;
   V reflect=n*(2*v)-view;
   F hl=sq(sq(sat(reflect.dot(key.L)))),metallic=(id>>24)==1;
   V extra=V{.43,.56,.673}*(6+29*sp)+V{1,.83,.54}*hl*(metallic?202:(id==flesh?34:11));
   if(metallic)extra=extra+V{1.,.966,.84}*sq(sq(reflect.z)) *210+redblue*(55*sq(reflect.x));
   col=al.mul(fill)+extra;
   if(j<actors){
    V middle=(f.a+f.b+f.c)*(1./3);
    double ka=key.lightAt(middle),ra=rimlight.lightAt(middle);
    col=col+al.mul({.81,.584,.356})*(k*(.25+.75*ka))
       +redblue*((.4+.6*ra)*bri*(121+217*sp))+V{.26,.69,1.}*(sat(n.x*.72+n.y*.7+n.z*.31)*(12+105*sp))+redblue*sq(1-v)*(44+62*sat(n.z));
   }else col=col*.58;
  }
  mats.push_back({col,n,id});
  triangle<false>(project(a),project(b),project(c),mats.size()-1,key);
 }
}
inline float hash2(int x,int y){
 unsigned v=x*374761393u+y*668265263u;v=(v^(v>>13))*1274126177u;
 return (v^(v>>16))*(1.f/4294967296.f);
}
inline float noise(float x,float y){
 int i=floorf(x),j=floorf(y);x-=i;y-=j;
 return (hash2(i,j)*(1-x)+hash2(i+1,j)*x)*(1-y)+(hash2(i,j+1)*(1-x)+hash2(i+1,j+1)*x)*y;
}
V ground(V p,V ray){
 float x=p.x,y=p.y;
 float l=noise(4*x,6*y),m=noise(16*x,27*y),h=noise(197*x,251*y);
 float grain=(h-.5)*.66+(m-.5)*.41+(l-.5)*.32;
 float puddle=sat(4*(.56-l*.21-m*.15-noise(x*1.8,y*2.5)*.65));
 float wet=.36+puddle;
 F zone=pulse(x*2.15)*pulse((y+.04)*1.37);
 F lum=key.lightAt(p);
 F gloss=sq(sat(-ray.x*.82+ray.y*.57));
 F shine=pulse((x*.592+y*.806+.42+grain*.41)*2.59)*gloss;
 F strip=abs(x+.25*y+1.24+.032*grain);
 V al=strip<.052&&h+m*.6>.335?V{166,123,63}:V{53,61,64};
 V c=al*((.89+grain)*(.48+lum*.58)*(1-zone*.72));
 V lights=V{289,19,3}*red*pulse(2.7*(y*.806+x*.592+.47+grain*.61))+V{8,74,274}*ice*pulse(3*(y*.806+x*.592-.51+grain*.51));
 c=c+(V{98,82,48}*shine+lights*(.25+.75*gloss)+V{42,88,108}*(sq(m)*.52))*(wet*(.58+grain)*rimlight.lightAt(p)*(1-.96*zone));
 return c*(.77+.23*lum);
}
inline Pixel pixel(V p){return{(float)p.x,(float)p.y,(float)p.z};}
void develop(){
 Layer base(W,H);
 #pragma omp parallel for schedule(dynamic,16)
 for(int y=0;y<H;y++){
  V ray0=D+U*((H*.5-y-.5)/foc);
  for(int x=0;x<W;x++){
   int k=y*W+x;V ray=ray0+R*((x+.5-W*.5)/foc);
   V c;float q=depth[k],floorQ=-ray.z/cam.z;
   if(floorQ>q){
    q=floorQ;depth[k]=q;c=ground(cam+ray*(1./q),ray);
   }else if(q>0)c=mats[ids[k]].c;
   else c={11,19,28};
   float z=1/max(.00001f,q);
   if(q>0&&z<4){
    F occ=0;
    for(int i=0;i<12;i++){
     static constexpr int xy[][2]={{-1,0},{1,0},{0,1},{0,-1},{-2,-2},{2,2},{2,-2},{-2,2},{4,1},{1,-4},{-4,-1},{-1,4}};
     int r=max(1,int(q*foc*.009));
     int xx=x+r*xy[i][0],yy=y+r*xy[i][1];
     if(xx<0||xx>=W||yy<0||yy>=H)continue;
     float s=depth[yy*W+xx];float diff=(s-q)/(q*q);
     if(diff>(i<4?.004:i<8?.019:.029)&&diff<.22)occ+=(1-diff*4);
    }
    c=c*max(.39,1-.076*occ);
   }
   F fog=sat((z-1.1)*.046);V haze=V{15,28,36}+V{47,5,0}*red+V{0,16,74}*ice;
   c=mix(c,haze,fog*.73);
   if(q>0&&z<3.6&&floorQ<q){
    if(mats[ids[k]].id==flesh){
     V pt=cam+ray*z,delta=pt-skull;
     if(delta.len()<.133){
      V n=delta.norm(),v=(cam-pt).norm();
      double k=sat(n.dot(key.L)),spec=sq(sq(sq(sat(n.dot((key.L+v).norm())))));
      V skinLight=V{42,43,48}+V{145,93,49}*k+V{37,41,44}*sat(n.dot(V{.48,-.68,.12}))+V{53,66,66}*spec+(V{175,17,7}*red+V{7,66,189}*ice)*(sat(n.dot(rimlight.L))+.57*sq(1-n.dot(v)));
      c=mix(skinLight,c,.43);
     }
    }
    c=c*(.966+.068*hash2(x,y));
   }
   for(int side:{1,-1}){
     V loc=V{-3.84,2.27,1.49}+V{.524,.852,0}*(.43*side)+V{.852,-.524,0}*.25;
     V line=loc-cam;double z1=line.dot(D);
     double flare=sq(line.dot(R)/z1-ray.dot(R))+sq(line.dot(U)/z1-ray.dot(U));
     c=c+(side>0?V{170,4,2}*red:V{3,45,190}*ice)*(pulse(sqrt(flare)*13)*(.067+.92*sat((z-1.43)*.81)));
   }
   base.data[k]=pixel(c);
  }
 }
 Layer half=base.shrink(),soft=half.shrink(),out=soft.shrink(),bloom=out;
 for(auto&p:bloom.data){float lum=max({p.r,p.g,p.b});p=p*clamp((lum-135)*.011f,0.f,1.f);}
 Layer mist=bloom.shrink();
 mist.blur(max(1,W/505));bloom.blur(max(1,W/680));
 half.blur(max(1,W/3000));soft.blur(max(1,W/1080));out.blur(max(1,W/690));
 vector<uint16_t> raw(W*H*3);
 #pragma omp parallel for schedule(dynamic,16)
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){
   int k=y*W+x;
   float a=abs(1-focus*depth[k])*iris*1.8/.075;
   a=min(1.f,a);
   Pixel p=base.data[k];F u=x+.5,v=y+.5;
   auto blend=[&](Layer& layer,float s,float f){
     if(f>0){f=min(f,1.f);p=p*(1-f)+layer.sample(u/s-.5,v/s-.5)*f;}
   };
   blend(half,2,(a-.016)*8.3);blend(soft,4,(a-.105)*3.6);blend(out,8,(a-.32)*2.7);
   p=p+bloom.sample(u/8-.5,v/8-.5)*.28+mist.sample(u/16-.5,v/16-.5)*.32;
   float dist=sq(u/W-.5)+sq((v/H-.465)*.76);
   float g=(hash2(x+frame*13,y-frame*8)-.5)*2.25;
   auto gamma=[&](float c){c=max(0.f,(c-6)*(1.09f-1.05f*dist));if(c>186)c=255-4761/(c-117);return uint16_t(clamp(c+g+3.f,0.f,255.f)*257);};
   raw[k*3]=gamma(p.r);raw[k*3+1]=gamma(p.g);raw[k*3+2]=gamma(p.b);
 }
 fwrite(raw.data(),6,W*H,stdout);
}
int main(int argc,char **argv){
 W=atoi(argv[1]);H=W*9/16;int step=argc>4?atoi(argv[4]):1;
 for(frame=atoi(argv[2]);frame<atoi(argv[3]);frame+=step){
  t=frame*1001./24000;faces.clear();obj=T{};
  figures();int n=faces.size();street();camera();draw(n);develop();
  fprintf(stderr,"frame %d\n",frame);
 }
}
