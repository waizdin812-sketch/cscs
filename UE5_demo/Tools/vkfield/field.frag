#version 450
layout(binding=0) uniform sampler2DArray atlas;
layout(binding=1) uniform sampler2DShadow shadows;
layout(location=0) in vec3 world;
layout(location=1) in vec3 N;
layout(location=2) in vec3 uv;
layout(location=3) in vec3 lightCoord;
layout(location=0) out vec4 pixel;
layout(push_constant) uniform Camera { vec4 eye; vec4 forward; vec4 sun; } cam;
float visibility(float nl){
 vec3 sc=lightCoord;
 sc.xy=sc.xy*.5+.5;
 sc.z-=.000055+.00012*(1.-nl);
 float v=0.;
 for(int j=-1;j<=1;++j)for(int i=-1;i<=1;++i)
  v+=texture(shadows,sc+vec3(vec2(i,j)*1.15/4096.,0.));
 return mix(v/9.,1.,smoothstep(.91,1.,max(abs(lightCoord.x),abs(lightCoord.y))));
}
void main(){
 vec4 al=texture(atlas,uv);
 vec4 mat=texture(atlas,uv+vec3(0,0,1));
 vec3 view=cam.eye.xyz-world, V=normalize(view),L=normalize(cam.sun.xyz),H=normalize(V+L);
 vec3 n=normalize(N);
 if(dot(n,V)<0.)n=-n;
 vec3 dx=dFdx(world),dy=dFdy(world);
 vec2 tx=dFdx(uv.xy),ty=dFdy(uv.xy);
 vec3 a=cross(dy,n),b=cross(n,dx);
 vec3 T=a*tx.x+b*ty.x,B=a*tx.y+b*ty.y;
 float inv=inversesqrt(max(max(dot(T,T),dot(B,B)),1e-14));
 vec2 bump=mat.xy*2.-1.;
 n=normalize(n+.8*inv*(bump.x*T-bump.y*B));
 if(al.a<.27)discard;
 vec3 base=pow(al.rgb,vec3(2.2));
 float rough=clamp(mat.b,.18,.98),metal=mat.a;
 float nv=max(.02,dot(n,V)),nl=max(0.,dot(n,L)),nh=max(0.,dot(n,H));
 float a2=pow(rough,4.),k=pow(rough+1.,2.)/8.;
 float D=a2/(3.14159*pow(nh*nh*(a2-1.)+1.,2.));
 float G=.25/((nv*(1.-k)+k)*(nl*(1.-k)+k));
 vec3 F=mix(vec3(.038),base,metal);
 F+=(1.-F)*pow(1.-clamp(dot(V,H),0.,1.),5.);
 float vis=visibility(nl);
 bool foliage=uv.z>37. && uv.z<63.;
 vec3 direct=((1.-F)*base*(1.-metal)/3.14159+F*D*G)*nl;
 if(foliage)direct+=base*.09*(1.-nl);
 vec3 ambient=mix(vec3(.13,.11,.08),vec3(.39,.49,.64),clamp(n.z*.5+.5,0.,1.));
 vec3 c=base*ambient*(.72+.28*vis)+direct*vec3(6.5,5.42,3.96)*vis;
 if(abs(uv.z-26.)<.1||abs(uv.z-28.)<.1)c+=base*2.;
 float dist=length(view);
 vec3 air=mix(vec3(.60,.71,.82),vec3(1.18,.96,.65),pow(max(dot(-V,L),0.),3.));
 c=mix(c,air,1.-exp(-.0048*dist*exp(-.013*max(0.,world.z))));
 c*=1.25;
 c=clamp((c*(2.51*c+.03))/(c*(2.43*c+.59)+.14),0.,1.);
 pixel=vec4(pow(c,vec3(1./2.2)),1);
}
