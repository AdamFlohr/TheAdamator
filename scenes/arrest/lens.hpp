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
