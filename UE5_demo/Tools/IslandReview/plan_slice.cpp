// Orthographic diagnostic only. Inputs are the decoded UE procedural mesh after each
// affine transform, in metres. The map or game is never altered by this exporter.
#include <algorithm>
#include <cmath>
#include <cstdint>
using std::min;
using std::max;
struct Point {float x,y,z;};
struct Pixel {float h; uint8_t r,g,b,geometry;};
static_assert(sizeof(Pixel)==8,"Pixel stride must match the NumPy buffer");
struct Ink {uint8_t r,g,b,type;};

extern "C" void plate(int size, Pixel* image, float ratio, int count, const Point* points,
                      const uint32_t* index, Ink fill) {
    const float limit=1.405f;
    const auto xy=[&](Point p){return Point{p.x*ratio+size/2,p.y*(-ratio)+size/2,p.z};};
    for(int n=0;n<count;++n,index+=3){
        Point a=xy(points[index[0]]), b=xy(points[index[1]]), c=xy(points[index[2]]);
        if(min({a.z,b.z,c.z})>limit || max({a.z,b.z,c.z})<-.058f)continue;
        const int lx=max(0,int(floor(min({a.x,b.x,c.x}))));
        const int ly=max(0,int(floor(min({a.y,b.y,c.y}))));
        const int hx=min(size-1,int(ceil(max({a.x,b.x,c.x}))));
        const int hy=min(size-1,int(ceil(max({a.y,b.y,c.y}))));
        if(lx>hx||ly>hy)continue;
        // Stroke edges cut by the section plane, even for vertical triangles that
        // cover zero area when projected. The interior of a hollow wall stays open.
        if(max({a.z,b.z,c.z})>limit){
            Point poly[]={a,b,c,a},q[3]{};
            int k=0;
            for(int i=0;i<3;i++){
                auto p=poly[i],v=poly[i+1];
                if((p.z>limit)==(v.z>limit))continue;
                float t=(limit-p.z)/(v.z-p.z);
                q[k++]={p.x+t*(v.x-p.x),p.y+t*(v.y-p.y),limit};
            }
            if(k==2){
                float dx=q[1].x-q[0].x,dy=q[1].y-q[0].y;
                int steps=1+int(max(std::abs(dx),std::abs(dy)));
                for(int j=0;j<=steps;++j){
                    int x=int(q[0].x+j*dx/steps),y=int(q[0].y+j*dy/steps);
                    if(x>=1&&x<size&&y>=1&&y<size){
                        auto ink=fill.type==2?Pixel{1.42f,58,145,166,2}:Pixel{1.42f,18,42,51,3};
                        image[x+y*size]=image[x-1+y*size]=image[x+(y-1)*size]=image[x-1+(y-1)*size]=ink;
                    }
                }
            }
        }
        float u=b.x-a.x,v=b.y-a.y,s=c.x-a.x,t=c.y-a.y,area=u*t-v*s;
        if(std::abs(area)<1.e-5f)continue;
        float scale=1/area;
        for(int y=ly;y<=hy;y++){
            float j=y+.5f-a.y;
            for(int x=lx;x<=hx;x++){
                float i=x+.5f-a.x;
                float e=(t*i-s*j)*scale, f=(u*j-v*i)*scale;
                if(e<-.00001f || f<-.00001f || e+f>1.00001f)continue;
                float z=a.z+e*(b.z-a.z)+f*(c.z-a.z);
                auto& p=image[x+y*size];
                if(z>limit||z<-.058f||z<=p.h)continue;
                if(z<.028f && fill.type==0)p={z,228,226,214,1};
                else p={z,fill.r,fill.g,fill.b,fill.type};
            }
        }
    }
}
