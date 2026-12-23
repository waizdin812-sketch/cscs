// Offline CPU review of the baked FBX. Coordinates are centimetres.
#include <cmath>
#include <algorithm>
#include <vector>
#include <cstring>
using namespace std;
struct V{
 float x,y,z;
 V operator+(V b)const{return {x+b.x,y+b.y,z+b.z};}
 V operator-(V b)const{return {x-b.x,y-b.y,z-b.z};}
 V operator*(float a)const{return {x*a,y*a,z*a};}
 float dot(V b)const{return x*b.x+y*b.y+z*b.z;}
 V cross(V b)const{return {y*b.z-z*b.y,z*b.x-x*b.z,x*b.y-y*b.x};}
 V unit()const{return *this*(1.f/sqrtf(dot(*this)+1e-10f));}
};
struct Tri{int idx[3];};
struct UV{float x,y;};
using B=unsigned char;
const int N=640;
static int w,h;
static float focal;
static V eye,dir,side,up;
static vector<float> zbuf;
static B shadow[N*N],*img;
static V light=V{.36f,-.49f,.82f}.unit();
inline B sat(float x){return (B)clamp(x,0.f,255.f);}
inline V project(V p){
 V d=p-eye;float z=d.dot(dir);
 return {w*.5f+focal*d.dot(side)/z,h*.5f-focal*d.dot(up)/z,z};
}
extern "C" void start(int width,int height,V* cam,B* pixels){
 w=width;h=height;img=pixels;eye=cam[0];dir=(cam[1]-eye).unit();
 side=V{-dir.y,dir.x,0}.unit();up=dir.cross(side);
 focal=w*.882f;
 zbuf.assign(w*h,1e7f);
 memset(shadow,0,sizeof(shadow));
}
extern "C" void draw(int nv,V* pos,int nt,Tri* tri,UV* uv,B* tex,int size,int mat){
 vector<V> pts(nv),norm(nv),sp(nv);
 for(int i=0;i<nv;++i){
   V p=pos[i];pts[i]=project(p);
   auto q=p-light*(p.z/light.z);
   sp[i]={q.x+N*.5f,q.y+N*.5f,p.z};
 }
 for(int j=0;j<nt;++j){
   auto f=tri[j].idx;
   V n=(pos[f[2]]-pos[f[0]]).cross(pos[f[1]]-pos[f[0]]);
   for(int k=0;k<3;++k)norm[f[k]]=norm[f[k]]+n;
 }
 for(int i=0;i<nv;++i)norm[i]=norm[i].unit();
 for(int pass=0;pass<=1;++pass){
   int W=pass?w:N,H=pass?h:N;
   auto& p=pass?pts:sp;
   for(int j=0;j<nt;++j){
     int* f=tri[j].idx;
     V a=p[f[0]],b=p[f[1]],c=p[f[2]];
     if(min({a.z,b.z,c.z})<0.02f && (!pass||min({a.z,b.z,c.z})<.001f))continue;
     if(pos[f[0]].z< -12)continue;
     float det=(b.x-a.x)*(c.y-a.y)-(c.x-a.x)*(b.y-a.y);
     if(abs(det)<.00001f)continue;
     int x0=max(0,int(ceilf(min({a.x,b.x,c.x})))),x1=min(W-1,int(floorf(max({a.x,b.x,c.x}))));
     int y0=max(0,int(ceilf(min({a.y,b.y,c.y})))),y1=min(H-1,int(floorf(max({a.y,b.y,c.y}))));
     if(x0>x1||y0>y1)continue;
     float l=(c.y-a.y)/det,m=(a.x-c.x)/det,s=(a.y-b.y)/det,t=(b.x-a.x)/det;
     for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){
       float u=(x-a.x)*l+(y-a.y)*m,v=(x-a.x)*s+(y-a.y)*t,r=1-u-v;
       if(u<-.0001f||v<-.0001f||r<-.0001f)continue;
       int k=y*W+x;
       if(!pass){shadow[k]=1;continue;}
       float z=a.z*r+b.z*u+c.z*v;
       if(z>zbuf[k])continue;
       zbuf[k]=z;
       V n=(norm[f[0]]*r+norm[f[1]]*u+norm[f[2]]*v).unit();
       if(n.dot(dir)>0)n=n*(-1);
       V albedo=mat==1?V{53,57,59}:mat==2?V{86,91,98}:V{87,92,82};
       if(size>0){
         UV* o=uv+3*j;
         int i=clamp(int((o[0].x*r+o[1].x*u+o[2].x*v)*size),0,size-1);
         int q=clamp(int((1-o[0].y*r-o[1].y*u-o[2].y*v)*size),0,size-1);
         B* px=tex+(q*size+i)*3;
         albedo={(float)px[0],(float)px[1],(float)px[2]};
       }
       float diff=.76f+.55f*max(n.dot(light),0.f)+.12f*n.z;
       float rim=powf(max(0.f,1+n.dot(dir)),3)*max(0.f,n.z+.35f)*44;
       V col=albedo*diff+V{rim*.76f,rim*.94f,rim};
       img[3*k]=sat(col.x);img[3*k+1]=sat(col.y);img[3*k+2]=sat(col.z);
     }
   }
 }
}
extern "C" void finish(float ox,float oy){
 vector<int> sums((N+1)*(N+1));
 for(int y=0;y<N;y++){int run=0;for(int x=0;x<N;x++){run+=shadow[y*N+x];sums[(y+1)*(N+1)+x+1]=sums[y*(N+1)+x+1]+run;}}
 for(int y=0;y<h;y++)for(int x=0;x<w;x++){
    int k=y*w+x;if(zbuf[k]<1e6f)continue;
    float a=(x-w*.5f)/focal,b=(h*.5f-y)/focal;
    V d=dir+side*a+up*b;
    float f=0,sh=0,grid=0;
    if(d.z<-.001f){
        float z=-eye.z/d.z;
        V p=eye+d*z;
        f=clamp(1.4f-z*.0014f,0.f,1.f);
        float m=min(abs(remainderf(p.x+ox,100)),abs(remainderf(p.y+oy,100)));
        grid=max(0.f,1.f-m/(z/focal*1.45f));
        int i=int(p.x+N*.5f),j=int(p.y+N*.5f);
        if(i>=0 && j>=0 && i<N && j<N){
          int r=clamp(int(2+(abs(p.x)+abs(p.y))*.045f),2,14);
          int x0=max(0,i-r),x1=min(N,i+r+1),y0=max(0,j-r)*(N+1),y1=min(N,j+r+1)*(N+1);
          sh=float(sums[y1+x1]+sums[y0+x0]-sums[y1+x0]-sums[y0+x1])/((x1-x0)*((y1-y0)/(N+1)));
        }
    }
    float l=1-.56f*(a*a+b*b);
    V col=(V{92,110,122} + V{1,1,1}*(23*b+f*(40+18*grid)))*(l*(1-.52f*sh));
    img[k*3]=sat(col.x);img[k*3+1]=sat(col.y);img[k*3+2]=sat(col.z);
 }
}
