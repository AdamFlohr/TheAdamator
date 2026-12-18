#pragma once
#include "previs.hpp"

// Actor figures in local meters, Z up, facing -Y. Local transforms nest.
namespace human {
inline bool medium(){
 const char* choice=getenv("ADAMATOR_DETAIL");
 if(!choice) choice=getenv("PREVIS_DETAIL");
 return !choice || string(choice)!="low";
}
struct Scope {T prior=obj; ~Scope(){obj=prior;}};
T size(F x,F y,F z){return {O,X*x,Y*y,Z*z};}
T scale(F k){return size(k,k,k);}
int tone(int c,F k){
 V p=color(c)*k;
 auto ch=[](F x){return int(clamp(x,0.,255.));};
 return (ch(p.x)<<16)+(ch(p.y)<<8)+ch(p.z);
}
struct Body {
 F height=1.73, shoulders=1, waist=1, hips=1, build=1;
 int jacket=0x20638a,pants=0x27354b,hair=0x633b28,complexion=0xe8a17a;
 bool longHair=true;
};
struct Ring {F z,w,d,y=0;};
// Connect elliptical cross sections. End faces are capped for high and low angles.
void shell(initializer_list<Ring> rings,int col,int n=16){
 Ring a=*rings.begin();
 auto at=[](Ring v,F angle)->V{return {v.w*sin(angle),v.y-v.d*cos(angle),v.z};};
 for(auto it=rings.begin()+1;it!=rings.end();++it){
  Ring b=*it;
  for(int k=0;k<n;k++){
   F r=Tau*k/n,s=Tau*(k+1)/n;
   quad(at(a,r),at(a,s),at(b,s),at(b,r),col);
   if(it==rings.begin()+1)tri({0,a.y,a.z},at(a,s),at(a,r),col);
   if(it+1==rings.end())tri({0,b.y,b.z},at(b,r),at(b,s),col);
  }
  a=b;
 }
}
// A continuous tapered curve with parallel-transported cross sections.
struct Node { V p; F r; };
void sweep(initializer_list<Node> nodes,int col,int n=9,F flatten=1){
 n=clamp(n,3,32);
 V prev[32],now[32],u=X;
 for(auto it=nodes.begin();it!=nodes.end();++it){
  V p=it->p;
  V d=((it+1==nodes.end()?p:it[1].p)-(it==nodes.begin()?p:it[-1].p)).norm();
  if(abs(u.dot(d))>.998)u=axis(d).first;
  u=(u-d*d.dot(u)).norm();V v=d.cross(u);
  for(int i=0;i<n;i++){
   F a=Tau*i/n; now[i]=p+(u*cos(a)+v*(sin(a)*flatten))*it->r;
  }
  for(int i=0;i<n;i++){
   int j=(i+1)%n;
   if(it==nodes.begin())tri(p,now[j],now[i],col);
   else quad(prev[i],prev[j],now[j],now[i],col);
   if(it+1==nodes.end())tri(p,now[i],now[j],col);
  }
  copy(now,now+n,prev);
 }
}
F bell(F x){return exp(-x*x);}
void portrait(const Body& b,F wind=0,F blink=0,int cap=0){
 int skinC=b.complexion,h=b.hair;
 // Jaw, midface, brow and cranium. Front depth includes recessed sockets and a nose.
 struct Row {F z,w,y,r,bridge;};
 static const Row rows[]={
 {-.107,.016,-.069,.019,0},{-.101,.034,-.056,.038,0},
 {-.092,.049,-.035,.061,0},{-.08,.06,-.019,.076,0},
 {-.064,.066,-.01,.089,0},{-.05,.07,-.006,.104,.001},
 {-.038,.074,-.003,.103,.004},{-.031,.077,-.001,.101,.018},
 {-.024,.078,0,.101,.026},{-.015,.079,.001,.101,.024},
 {.001,.079,.003,.102,.016},{.013,.079,.004,.102,.011},
 {.026,.08,.004,.105,.005},{.041,.081,.005,.105,.001},
 {.059,.079,.006,.101,0},{.078,.072,.007,.09,0},
 {.097,.059,.01,.071,0},{.112,.038,.012,.045,0},{.12,.009,.014,.012,0}};
 auto vertex=[](Row l,F a)->V{
  F x=l.w*sin(a),y=l.y-l.r*cos(a),z=l.z;
  if(cos(a)>0){
   F side=abs(x);
   y+=.009*bell((side-.033)/.019)*bell((z-.005)/.013);
   y-=.007*bell((side-.044)/.019)*bell((z+.019)/.019);
   y-=l.bridge*bell(x/(z<-.014?.012:.010));
   y-=.003*bell(x/.024)*bell((z+.055)/.015);
  }
  return {x,y,z};
 };
 constexpr int count=40;V previous[count],row[count];bool first=true;
 for(Row r:rows){
  for(int i=0;i<count;i++){
   F a=Tau*(i-count/2)/count;
   row[i]=vertex(r,a-.42*sin(a));
  }
  if(!first)for(int i=0;i<count;i++){
   int j=(i+1)%count;quad(previous[i],previous[j],row[j],row[i],skinC);
  }
  copy(row,row+count,previous);first=false;
 }
 for(int s:{-1,1}){
  oval({s*.078,.003,-.016},{.012,.019,.032},skinC,10,6);
  oval({s*.082,-.006,-.011},{.009,.011,.016},tone(skinC,.81),8,5);
  oval({s*.010,-.104,-.027},{.007,.009,.0055},skinC,10,5);
  oval({s*.008,-.110,-.031},{.0034,.003,.0016},0x8c5040,8,4);
  // Almond-shaped lids with a timed blink.
  Scope eye;obj=obj*yaw({s*.032,-.088,.005},s*.45);
  F open=1-sat(blink);
  if(open>.12){
   oval(O,{.016,.006,.0058*open},0xffecdc,14,6);
   oval({0,-.005,.0008*open},{.0058,.002,.0052*open},0x402c26,12,5);
   oval({0,-.0068,0},{.0038,.0009,.004*open},0x19181e,10,5);
   oval({-.0017,-.0076,.0019*open},{.0013,.0006,.0013*open},0xfff9ec,6,4);
  }
  sweep({{{s*-.016,-.001,-.001},.0007},{{s*-.005,-.005,.005*open},.0014},
         {{s*.006,-.005,.005*open},.0018},{{s*.016,0,.001},.0006}},0x392324,6);
  sweep({{{s*-.019,-.011,.018},.002},{{s*-.008,-.012,.020},.0032},
         {{s*.008,-.012,.022},.0028},{{s*.022,-.008,.017},.0007}},0x643824,7);
 }
 for(int s:{-1,1}){
  sweep({{{0,-.108,-.055},.0027},{{s*.007,-.107,-.054},.0036},
         {{s*.017,-.105,-.055},.0023},{{s*.025,-.101,-.053},.0007}},0x993f40,7);
 }
 oval({0,-.105,-.060},{.019,.004,.004},0xc05e54,14,5);
 // Sweep the crown toward a lower hairline at the temples and nape.
 auto crown=[](F a,F f)->V{
  F ph=f*(1.91-.64*cos(a)-.26*pow(max(0.,cos(a)),3));
  return {.092*sin(ph)*sin(a),.010-.119*sin(ph)*cos(a),.011+.126*cos(ph)};
 };
 for(int i=0;i<32;i++)for(int j=0;j<9;j++){
  F a=Tau*i/32,beta=Tau*(i+1)/32,r=j/9.,q=(j+1)/9.;
  quad(crown(a,r),crown(beta,r),crown(beta,q),crown(a,q),tone(h,1.+.038*sin(i*7.)));
 }
 for(int s:{-1,1}){
  F w=wind*s;
  sweep({{{-.019,-.062,.108},.013},{{s*.045,-.082,.084},.024},
         {{s*.078,-.062,.051},.018},{{s*.082,-.026,.005},.009},
         {{s*.081,-.020,-.022},.001}},tone(h,1.12),11,.74);
  if(!b.longHair)continue;
  if(cap) sweep({{{s*.082,-.021,.024},.014},{{s*.087,-.018,-.036},.022},
     {{s*.101,-.052,-.094},.022},{{s*.09,-.064+wind,-.137},.019},
     {{s*.11+w,-.052+wind,-.166},.018},{{s*.134+w,-.073+wind,-.211},.010},
     {{s*.131+w*1.5,-.083+wind,-.237},.001}},tone(h,1.13),9);
  for(int j=0;j<5;j++){
   F x=s*(.092-.018*j),y=.006+.021*j,sw=.011*sin(7*t+j)*wind/.025;
   sweep({{{x*.55,y,.089},.022},{{x*.89,y,.039},.035},
     {{x,y,-.043},.033},{{x+s*(.010+.004*j),y+.006+wind,-.101},.030},
     {{x+s*.035+w,y-.002+wind+sw,-.161},.029},
     {{x+s*.021+w,y-.016+sw+wind,-.217},.022},
     {{x+s*.046+w*1.6,y-.046+wind,-.289+.014*j},.002}},tone(h,.87+.055*j),10);
  }
  sweep({{{s*.066,-.052,.057},.014},{{s*.082,-.044,.009},.016},
     {{s*.089,-.037,-.045},.014},{{s*.082,-.048,-.078},.012},
     {{s*.094,-.044,-.105},.009},{{s*.098+w,-.026,-.134},.001}},tone(h,1.13),9);
 }
 if(cap==1){
  shell({{.063,.156,.181},{.071,.157,.182},{.076,.103,.123},
         {.144,.095,.113},{.164,.084,.101},{.168,.068,.08},{.15,.04,.048}},0x855032,32);
  shell({{.073,.105,.126},{.100,.103,.124}},0x392322,32);
 }else if(cap==2){
  Scope beret;obj=obj*roll({.003,.003,.065},.105);
  shell({{-.007,.094,.113},{.006,.101,.119},{.029,.129,.134,.006},
         {.045,.127,.130,.009},{.071,.099,.102,.018},{.089,.038,.048,.02}},0xc17a40,24);
  oval({0,.02,.09},{.011,.011,.01},0x865133);
 }
}
// Fingers bend in the palm's local plane. Supplied forward runs wrist to fingertips.
void hand(V wrist,V forward,V normal,int side,int c,F curl,F spread){
 V f=forward.norm(),x=normal.cross(f).norm();
 if(x.len()<.9)x=axis(f).first;
 V y=f.cross(x);
 Scope local;obj=obj*T{wrist,x,y,f};
 shell({{-.012,.023,.016},{.018,.034,.019},{.057,.04,.015},{.085,.035,.012}},c,12);
 for(int j=0;j<4;j++){
  F length[]={.073,.082,.077,.060};
  F u=side*(j-1.5),l=length[j],r=.0092-j*.00045;
  V p={.018*u,0,.078-.005*abs(u)};
  auto phalanx=[&](F a,F ratio)->V{return V{u*spread*.175,sin(a),cos(a)}.norm()*(l*ratio);};
  V mid=p+phalanx(.07+curl*.95,.45),tip=mid+phalanx(.09+curl*1.92,.33);
  V end=tip+phalanx(.15+curl*2.73,.22);
  sweep({{p,r},{mid,r*.94},{tip,r*.83},{end,r*.69},{end+(end-tip).norm()*.005,.001}},c,8);
 }
 V base={-.022*side,0,.021},mid={-side*(.051-.012*curl),.018,.049};
 V thumb={-side*(.072-.05*curl),.022+.022*curl,.083};
 sweep({{base,.018},{mid,.013},{thumb,.008},{thumb+(thumb-mid).norm()*.006,.001}},c,9);
}
void sleeve(V shoulder,V elbow,V wrist,int col,F k=1){
 oval(shoulder,{.065*k,.067*k,.068*k},col,14,8);
 sweep({{shoulder,.065*k},{mix(shoulder,elbow,.29),.062*k},
        {mix(shoulder,elbow,.76),.047*k},{elbow,.045*k}},col,14);
 oval(elbow,{.044*k,.045*k,.044*k},col,12,7);
 sweep({{elbow,.045*k},{mix(elbow,wrist,.25),.046*k},
        {mix(elbow,wrist,.76),.032*k},{wrist,.028*k}},col,14);
 tube(mix(elbow,wrist,.87),wrist,.034*k,.032*k,tone(col,.77),14);
}
void jacket(const Body& b){
 F s=b.shoulders,w=b.waist,h=b.hips,g=b.build;
 int c=b.jacket;
 shell({{-.064,.167*h,.125*g},{.025,.173*h,.126*g},
        {.129,.134*w,.104*g},{.205,.138*w,.108*g,-.005},
        {.298,.161*s,.124*g,-.011},{.369,.171*s,.13*g,-.016},
        {.422,.184*s,.109*g,-.004},{.465,.178*s,.094*g},
        {.485,.14*s,.082*g},{.516,.072,.063}},c,22);
 shell({{.477,.069,.064},{.537,.05,.048},{.615,.052,.053,-.009}},b.complexion);
 shell({{.488,.082,.081},{.516,.076,.072},{.535,.066,.066}},tone(c,.77));
 shell({{-.06,.168*h,.126*g},{-.036,.171*h,.128*g}},tone(c,.81),24);
}
void leg(V hip,V knee,V foot,int pants,F k,F toe=0){
 sweep({{hip+Z*.04,.086*k},{hip,.096*k},{mix(hip,knee,.25),.092*k},
        {mix(hip,knee,.74),.062*k},{knee,.055*k}},pants,15);
 oval(knee,{.054*k,.055*k,.056*k},pants,12,7);
 sweep({{knee,.055*k},{mix(knee,foot,.16),.058*k},{mix(knee,foot,.33),.062*k},
        {mix(knee,foot,.64),.046*k},{mix(knee,foot,.91),.038*k},{foot,.038*k}},pants,14);
 Scope boot;obj=obj*pitch(foot,toe);
 shell({{-.073,.055,.137,-.072},{-.052,.056,.136,-.072}},0x161c29,18);
 shell({{-.053,.054,.135,-.072},{-.029,.055,.129,-.066},
        {-.004,.049,.081,-.022},{.029,.044,.055},{.047,.042,.052}},0x3d3334,18);
}
// With the end planted, solve the bend in the direction of pole.
V bend(V root,V end,V pole,F upper,F lower){
 V line=end-root; F length=max(.0001,line.len());V d=line*(1./length);
 F along=clamp((length*length+upper*upper-lower*lower)/(2*length),0.,upper);
 V across=(pole-d*pole.dot(d)).norm();
 return root+d*along+across*sqrt(max(0.,upper*upper-along*along));
}
struct Pose {
 F stride=0,lift=0,wave=0,headTurn=0,nod=0,lean=0,turn=0,blink=0;
 int wavingSide=1;
 // Optional ankle targets in local unscaled space, indexed by side (-X, +X).
 bool plant=false; V ankles[2]={};
 // Arm channels in radians. Add offsets to the walk/wave pose.
 F armSwing[2]={},armOut[2]={},elbowFlex[2]={},fingerCurl[2]={};
};
void figure(const Body& b,V mark,F heading,Pose p={}){
 Scope root;obj=obj*yaw(mark,heading)*scale(b.height/1.73);
 V pelvis={.019*p.lift,0,.922-.034*p.stride*p.stride};
 for(int s:{-1,1}){
  F lift=max(0.,p.lift*s);
  V hip=pelvis+X*(s*.086*b.hips),ankle={s*.102,-s*p.stride*.262,.073+.105*lift};
  if(p.plant)ankle=p.ankles[(s+1)/2];
  V knee=bend(hip,ankle,{s*.10,-1,0},.435,.427);
  leg(hip,knee,ankle,b.pants,b.build,.24*lift);
 }
 obj=obj*yaw(pelvis,p.turn)*pitch(O,p.lean);
 jacket(b);
 {
  Scope neck; obj=obj*yaw({0,-.022,.685},p.headTurn)*pitch(O,p.nod);
  portrait(b,.006*p.stride,p.blink);
 }
 for(int s:{-1,1}){
  int side=(s+1)/2;
  F lift=p.wavingSide==s?sat(p.wave):0;
  V shoulder={s*.182*b.shoulders,0,.413};
  F a=.095+lift*1.21+p.armOut[side];
  T swing=pitch(O,-p.armSwing[side]);
  V elbow=shoulder+swing.dir(V{s*sin(a),.38*p.stride*s-.43*lift,-cos(a)}.norm()*.304);
  F f=.24+2.76*lift-.34*p.stride*s+p.elbowFlex[side];
  V dir=swing.dir(V{s*(.074+lift*.19*sin(10*t)),-sin(f),-cos(f)}.norm());
  V wrist=elbow+dir*.258;
  sleeve(shoulder,elbow,wrist,b.jacket,b.build);
  hand(wrist,(dir+X*(.22*lift*sin(10*t+.55))).norm(),mix(X*(-s),Y*(-1),lift),-s,b.complexion,sat(.42*(1-lift)+p.fingerCurl[side]),lift*.97);
 }
}
} // namespace human
