#include <array>
#include "raster.hpp"
#include "rates.hpp"
#include <thread>

// Dimensions in metres. One metre of height represents 100 offenses per 100,000.
double mark(int i){return (i-14.5)*.5;}
constexpr double halfBar=.179;
constexpr double halfDepth=.40;
void camera(){
    double u=ease(-1.25,6.92);
    double bend=1-(1-u)*(1-u);
    V eye{9.68-9.46*u,-2.3-18.65*u,4.48+2*u+1.72*sin(pi*u)};
    V target{5.6*(1-bend),0,3.90-1.10*u};
    look(eye,target,.76+.306*u);
    R=D.cross(Z).norm();U=R.cross(D).norm();
}
enum Materials{floorMat=1,wall,column,iron,pane,windowFrame,ceiling,lamp,amber,rail,barID=30};
void stage(){
    for(int i=0;i<30;i++){
        double h=rate[i]*.01;
        box({mark(i),0,h*.5},{2*halfBar,2*halfDepth,h},barID+i);
    }
    box({0,0,-.1},{65,60,.2},floorMat);
    box({0,12,7},{46,.5,14},wall);
    box({-18,0,7},{.6,32,14},wall);
    box({18,0,7},{.6,32,14},wall);
    box({0,0,13.4},{40,40,.6},ceiling);
    // Steel trusses, tall concrete bays and suspended tube fittings.
    for(double z:{2.36,2.51,2.58})rod({-18,11.6,z},{18,11.6,z},.033,iron);
    for(int i=-4;i<=4;i++){
        double x=i*4.5;
        box({x,11.22,6.5},{.84,1.58,13},column);
        box({x,11,1.05},{1.08,1.8,2.1},column);
        box({x,1,12.8},{.5,26,.91},iron);
        if(i%2==0){
            box({x,10.26,3.42},{.66,.32,.16},iron);
            box({x,10.20,3.35},{.56,.35,.065},amber);
        }
    }
    for(int j=-3;j<=2;j++){
        double y=4.4*j+1;
        box({-17.18,y,6.5},{1.15,.73,13},column);
        box({17.18,y,6.5},{1.15,.73,13},column);
        box({0,y,12.38},{36,.67,1},iron);
        for(int side:{-1,1}){
            double x=side*17.64;
            box({x,y+2.2,8.2},{.08,3.4,7.4},pane);
            for(int i=-2;i<=2;i++)
                box({x-side*.08,y+2.2+i*.85,8.2},{.14,.065,7.4},windowFrame);
            for(int i=-4;i<=4;i++)
                box({x-side*.08,y+2.2,8.2+i*.925},{.14,3.5,.06},windowFrame);
        }
    }
    for(int i:{-4,-3,2,3}){
        double x=i*4.5+2.25;
        box({x,11.67,8.75},{3.38,.08,6.25},pane);
        for(int j=-2;j<=2;j++)
            box({x+j*.84,11.55,8.75},{.07,.16,6.33},windowFrame);
        for(int j=-3;j<=3;j++)
            box({x,11.55,8.75+j*1.04},{3.45,.16,.08},windowFrame);
        box({x,11.50,5.52},{3.62,.44,.18},column);
    }
    for(int i=-2;i<=2;i++){
        double x=i*4.5;
        for(double dx:{-.97,.97})rod({x+dx,6,9.6},{x+dx,6,12.9},.022,iron);
        box({x,6,9.6},{2.36,.3,.14},iron);
        box({x,5.98,9.52},{2.27,.26,.06},lamp);
    }
}
inline F sq(F x){return x*x;}
inline F glow(F d){return 1/(1+d*d);}
inline F fract(F a){return a-floor(a);}
inline F seam(F x){return abs(fract(x+.5)-.5);}
inline F noiseHash(int x,int y){
    uint32_t v=uint32_t(x)*3266489917U+uint32_t(y)*2654435761U;
    v^=v>>16; v*=0x7feb352dU;v^=v>>15;v*=0x846ca68bU;v^=v>>16;
    return v*(1./4294967296.)-.5;
}
inline F noise(F x,F y){
    int i=floor(x),j=floor(y); F u=x-i,v=y-j;
    return (1-v)*((1-u)*noiseHash(i,j)+u*noiseHash(i+1,j))+v*((1-u)*noiseHash(i,j+1)+u*noiseHash(i+1,j+1));
}
inline F rubble(F x,F y){
    return 10*noise(2*x,2*y)+7*noise(8*x,8*y)+9*noise(34*x,34*y)+16*noise(89*x,89*y);
}
V room(V p,int id){
    F x=p.x,y=p.y,z=p.z, u=abs(x)>17.4?y:x;
    F wash=glow((x+z*1.4+2)/6)+.5*glow((x-13+z*.6)/3);
    F patch=rubble(u,z)+.6*rubble(u,z*.13);
    V c={17,24,28};
    if(id==pane){
        double strength=x<0?1.0:.52;
        c=V{162,212,236}*(strength*(.6+.45*glow((z-9)/3)+patch*.009));
    }else if(id==lamp)c={376,405,390};
    else if(id==amber)c={495,270,91};
    else if(id==wall||id==column){
        F light=.5+.61*wash+z*.03;
        if(id==column)light*=.42+(.5-seam(x/4.5))*.5+(seam(x/4.5)>.091?.8:0);
        if(seam(z/2.15)<.003||seam((u+.15)/1.48)<.004)light*=.43;
        if(id==wall)light*=.48+min(.54,seam(x/4.5)*1.8);
        c=(V{31,44,50}+V{1,1,1}*patch)*light;
        if(z<3.4)c=c+V{123,65,26}*(glow(seam(x/9)*12/(3.9-z))*glow((3.36-z)*1.6));
    }else c=V{8,14,18}*(1.1+patch*.02);
    return c;
}
V floorSurface(V p){
    F x=p.x,y=p.y;
    F rough=rubble(x,y),mottle=noise(x*.68,y*.68);
    F shift=x+.93*y;
    F pool=glow((shift+5)/3.1)+.67*glow((shift-5)/3);
    F slats=seam((shift+.31)/1.22);
    F sidelight=.32+.65*pool*(.7+.30*sat(slats*12));
    F panel=noiseHash(floor((x+.62)/2.6),floor((y+.32)/2.6));
    F joint=min(seam((x+.62)/2.6),seam((y+.32)/2.6))*2.6;
    V c=(V{50,68,76}+V{1,1,1}*(rough+11*mottle+panel*6))*sidelight;
    F stripes=glow((x+11.7)/2.6)+.45*glow((x-10.8)/2);
    c=c+V{49,71,87}*(stripes*(1+.023*rough+.27*mottle));
    // Cast shadows from a broad back-left source and local contact darkening.
    F q=max(0.,-y-.4), k=(x-q*.84+7.25)*2;
    F dist=abs(x)-7.42;
    if(y<-.4){
        F penumbra=.09+q*.27;
        F s=sat((k+.37)/penumbra+.5)*sat((29.37-k)/penumbra+.5);
        s*=sat((4.9-.071*k-q)*1.9)*(.69+.31*sat((.43-seam(k))/(.015+.45*q)));
        c=c*(1-.58*s);
        F rx=x+(cam.x-x)*(-.4-y)/(cam.y-y)+.0028*rough*(q+.15);
        F fade=glow(q*.94)*sat((7.57-abs(rx))/(.05+.18*q));
        F image=sat((.385-seam((rx+7.25)*2))/(.024+.28*q))+.1*q;
        c=c+V{89,40,17}*(fade*(.35+.60*image)*(.86+.37*mottle+.021*rough));
        if(dist<.6&&q<.66){
            F mm=seam((x+7.25)*2);
            if(q>.17&&q<.194)c=mix(c,{172,143,102},.7);
            if(mm<.016&&q>.20&&q<.33&&dist<0)c={171,150,116};
        }
    }
    if(joint<.014)c=c*(.44+.3*joint/.014);
    else if(joint<.022)c=c*1.25;
    F dx=max({0.,dist,seam((x+7.25)*2)*.5-halfBar});
    F dy=max(0.,abs(y)-.4);
    return c*(1-.75/(1+sq(dx/.108)+sq(dy/.07))-.16/(1+sq(dx/.44)+sq(dy/.50)));
}
V copper(V p,int i){
    F a=p.x-mark(i),z=p.z, h=rate[i]*.01;
    F x=p.x,y=p.y;
    F edgeDist=halfBar-abs(a),topDist=h-z,frontDist=halfDepth-abs(y);
    F key=glow((x+z*.84+3)/4.3)+.71*glow((x+z*.58-8)/2.6);
    F tex=4.5*noise(80*x,20*z)+6*noise(42*x,3*z)+7*noise(x*13,z*2)+3*noiseHash(i,2);
    F brush=3*noise(x*2,130*z)+4*noise(160*x,150*z);
    bool end=i==0||i==29;
    V c;
    if(topDist<.000012){
        c=mix({164,91,49},{304,222,143},.55*key+.37*(y+.4)+.17);
        c=c+V{1,.94,.85}*(brush+tex+6*noise(x*80,y*37));
        c=mix(c,{350,255,171},sat(1-min(edgeDist,frontDist)/.016));
    }else if(frontDist<.000012){
        F spec=glow((x-.45*cam.x+3.6+z*.38)/.76);
        F gain= .52+.48*key+.15*noiseHash(i,9)+.25*z/h+.13*a+.08*noise(x*4,z);
        gain*=.59+.41*sat(z*.77);
        c=V{145,72,41}*gain+V{41,39,34}*spec+V{1,.84,.69}*(tex+brush);
        if(end)c=c*1.12+V{32,19,5};
        c=c+V{125,91,58}*(glow(topDist/.14)*(.64+.55*key));
        if(edgeDist<.020)c=mix(c,a<0?V{246,170,95}*(.6+.38*key):c*.60,sat(1-edgeDist/.020));
        if(topDist<.034)c=mix(c,{328,233,145},sat((.034-topDist)/.026));
    }else{
        F g=sat((frontDist)/.29);
        c=V{82,41,28}*(1-.61*g+.20*key)+V{1,.85,.63}*(tex*.44+brush*.44);
        if(i==29||z>rate[min(i+1,29)]*.01)c=c+V{42,24,15}*(1+.43*y);
        c=mix(c,{210,113,64},sat(1-min(frontDist/.015,topDist/.019)));
    }
    return c;
}
struct Pixel{
    float r,g,b;
    Pixel operator+(Pixel p)const{return{r+p.r,g+p.g,b+p.b};}
    Pixel operator-(Pixel p)const{return{r-p.r,g-p.g,b-p.b};}
    Pixel operator*(float x)const{return{r*x,g*x,b*x};}
};
struct Layer{
    int w,h;
    vector<Pixel> data;
    Layer(int x,int y):w(x),h(y),data(x*y){}
    Pixel &at(int x,int y){return data[y*w+x];}
    Pixel sample(float x,float y){
        x=clamp(x,0.f,w-1.01f);y=clamp(y,0.f,h-1.01f);
        int i=x,j=y;
        float a=x-i,b=y-j;
        Pixel *p=&at(i,j);
        return (p[0]*(1-a)+p[1]*a)*(1-b)+(p[w]*(1-a)+p[w+1]*a)*b;
    }
    Layer shrink(){
        Layer out(w/2,h/2);
        for(int y=0;y<out.h;y++)for(int x=0;x<out.w;x++){
            Pixel *p=&at(x*2,y*2);
            out.at(x,y)=(p[0]+p[1]+p[w]+p[w+1])*.25f;
        }
        return out;
    }
    void blur(int radius){
        vector<Pixel> mid(w*h);
        for(int pass=0;pass<3;pass++){
            float factor=1.f/(radius*2+1);
            for(int y=0;y<h;y++){
                Pixel acc=at(0,y)*(radius+1);
                for(int x=1;x<=radius;x++)acc=acc+at(x,y);
                for(int x=0;x<w;x++){
                    mid[y*w+x]=acc*factor;
                    acc=acc+at(min(w-1,x+radius+1),y)-at(max(x-radius,0),y);
                }
            }
            vector<Pixel> sums(w);
            for(int y=-radius;y<=radius;y++)for(int x=0;x<w;x++)
                sums[x]=sums[x]+mid[max(0,y)*w+x];
            for(int y=0;y<h;y++)for(int x=0;x<w;x++){
                at(x,y)=sums[x]*factor;
                sums[x]=sums[x]+mid[min(h-1,y+radius+1)*w+x]-mid[max(y-radius,0)*w+x];
            }
        }
    }
};
// Every worker owns complete rows. Preserve draw order and pixel arithmetic.
template<class Draw>
void parallelRows(Draw draw){
    static const int workers = []{
        const int available = max(1u, thread::hardware_concurrency());
        const char *limit = getenv("ADAMATOR_THREADS");
        return clamp(limit ? atoi(limit) : 6, 1, min(available, 32));
    }();
    vector<thread> pool;
    for(int i=1; i<workers; ++i)
        pool.emplace_back(draw, H*i/workers, H*(i+1)/workers);
    draw(0, H/workers);
    for(auto &worker : pool) worker.join();
}

void geometry(int rowStart, int rowEnd){
    for(auto &face:faces){
        V a=tf(face.a),b=tf(face.b),c=tf(face.c);
        if(max({a.z,b.z,c.z})<.05)continue;
        // Clip at the frustum before scan conversion, including the floor behind the lens.
        V verts[12]={a,b,c}, clipped[12];
        int count=3;
        for(V plane : {V{foc,0,W*.5}, V{-foc,0,W*.5}, V{0,foc,H*.5}, V{0,-foc,H*.5}}){
            int n=0;
            V prev=verts[count-1];
            F left=plane.dot(prev);
            for(int j=0;j<count;j++){
                V next=verts[j];
                F right=plane.dot(next);
                if((left<0)!=(right<0))clipped[n++]=mix(prev,next,left/(left-right));
                if(right>=0)clipped[n++]=next;
                prev=next;
                left=right;
            }
            count=n;
            if(count<3)break;
            copy(clipped,clipped+count,verts);
        }
        for(int i=2;i<count;i++)raster(verts[0],verts[i-1],verts[i],face.col,rowStart,rowEnd);
    }
}
void render(){
    depth.assign(W*H,0);
    rgb.assign(W*H,0);
    parallelRows(geometry);
    Layer frameRGB(W,H);
#ifdef ADAMATOR_RGB48
    using Channel=uint16_t;
    constexpr float scale=257.f;
#else
    using Channel=uint8_t;
    constexpr float scale=1.f;
#endif
    vector<Channel> out(W*H*3);
    const F focus=-(cam-V{6.3*(1-ease(.5,4.7)),0,3.4}).dot(D);
    const F iris=1-ease(0,4.7);
    parallelRows([&](int first, int last){
        for(int y=first;y<last;y++){
            V base=D+U*((H*.5-y-.5)/foc);
            for(int x=0;x<W;x++){
                int k=y*W+x,id=rgb[k];
                F d=1./max(0.0001f,depth[k]);
                V ray=base+R*((x+.5-W*.5)/foc);
                V p=cam+ray*d;
                V c=id>=barID?copper(p,id-barID):id==floorMat?floorSurface(p):room(p,id);
                // Light through the high windows, integrated to the first visible surface.
                F air=sat((d-3)*.018);
                F beam=0.;
                for(double plane:{1.,4.,7.,10.}){
                    double dist=(plane-cam.y)/ray.y;
                    if(dist<=0||dist>d)continue;
                    V loc=cam+ray*dist;
                    F q=loc.x+loc.z*1.37+plane*.55;
                    F swath=glow((q+1.2)*.4)+.48*glow((q-5)*.62);
                    beam+=swath*(.34+.66*glow(seam((q+1)*.78)*5.4))*sat((d-dist)*.42);
                }
                c=mix(c,{39,59,68},air*.68)+V{26,36,39}*beam;
                frameRGB.data[k]={float(c.x),float(c.y),float(c.z)};
            }
        }
    });
    // Sparse dust in the window light, anchored in the same world as the columns.
    for(int i=0;i<2300;i++){
        V mote={noiseHash(i,8)*28+.07*t,noiseHash(i,1)*16+1.,(noiseHash(i,4)+.5)*11-.029*t+.062*sin(i+t)};
        V point=tf(mote);
        if(point.z<2.)continue;
        V screen=project(point);
        double energy=glow((mote.x+1.37*mote.z+1.2)/5)*(.66+noiseHash(i,44));
        double radius=W*.00054*(1.28+noiseHash(i,6)+min(3.,abs(1-focus/point.z)*1.5));
        int bound=ceil(2*radius);
        for(int v=max(0,int(screen.y)-bound);v<=min(H-1,int(screen.y)+bound);v++)
            for(int u=max(0,int(screen.x)-bound);u<=min(W-1,int(screen.x)+bound);u++){
                if(depth[v*W+u]>screen.z)continue;
                double rr=sq((u+.5-screen.x)/radius)+sq((v+.5-screen.y)/radius);
                frameRGB.at(u,v)=frameRGB.at(u,v)+Pixel{95,97,91}*(energy*exp(-rr*1.5));
            }
    }
    // Float highlights drive two diffusion radii. Depth controls optical defocus.
    Layer small=frameRGB.shrink();
    Layer soft=small.shrink();
    Layer halo=soft;
    for(auto &p:halo.data)p=p*clamp((p.r*.41f+p.g*.48f+p.b*.11f-115.f)*.011f,0.f,1.f);
    Layer wide=halo.shrink();
    wide.blur(max(1,W/335));halo.blur(max(1,W/710));
    soft.blur(max(1,int(W*(.00078+.00095*iris))));
    small.blur(max(1,W/1580));
    const float falloff=ease(3.7,5.1);
    parallelRows([&](int first, int last){
        for(int y=first;y<last;y++)for(int x=0;x<W;x++){
            int k=y*W+x;
            float a=abs(1-focus*depth[k])*(.98+2.42*iris);
            if(rgb[k]>=barID)a*=iris+.36;
            if(rgb[k]!=floorMat&&rgb[k]<barID)a=max(a,.89f);
            Pixel p=frameRGB.data[k];
            float u=x+.5,v=y+.5;
            if(a>.028f){
                float f=min(1.f,a*2);
                p=p*(1-f)+small.sample(u*.5-.5,v*.5-.5)*f;
                float b=clamp((a-.34f)*1.41f,0.f,1.f);
                p=p*(1-b)+soft.sample(u*.25-.5,v*.25-.5)*b;
            }
            p=p+halo.sample(u*.25-.5,v*.25-.5)*.145+wide.sample(u*.125-.5,v*.125-.5)*.16;
            float r=sq((u/W-.5)*1.62)+sq((v/H-.47)*1.26);
            float shade=falloff*glow((u/W-.12)*8)*glow((v/H-.095)*7);
            p=p*((1.06-.43*r)*(1-.49*shade));
            float grain=noiseHash(x+y*3259,frame)*4;
            auto encode=[&](float channel){
                if(channel>202)channel=255-2809/(channel-149);
                return Channel(clamp((channel+grain)*scale+.5f,0.f,255.f*scale));
            };
            out[k*3]=encode(p.r);out[k*3+1]=encode(p.g);out[k*3+2]=encode(p.b);
        }
    });
    if(fwrite(out.data(),sizeof(Channel),out.size(),stdout)!=out.size())exit(2);
}
int main(int argc,char**argv){
    if(argc!=4)return 1;
    W=atoi(argv[1]);H=W*9/16;
    if(W<320||W>7680||W%32)return 1;
    stage();
    for(frame=atoi(argv[2]);frame<atoi(argv[3]);frame++){
        t=frame*1001./24000.;camera();
        for(int i=0;i<30;i++)for(F z:{0.,rate[i]*.01}){
            V point=project(tf({mark(i),-.40,z}));
            fprintf(stderr,"%.3f %.3f ",point.x,point.y);
        }
        for(int level=0;level<=6;level++){
            V point=project(tf({mark(0),-.40,F(level)}));
            fprintf(stderr,"%.3f %.3f ",point.x,point.y);
        }
        fprintf(stderr,"\n");fflush(stderr);
        render();
    }
}
