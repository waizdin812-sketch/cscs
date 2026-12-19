shader_type spatial;
uniform sampler2D clay:source_color,repeat_enable,filter_linear_mipmap_anisotropic;
uniform sampler2D pores:hint_normal,repeat_enable,filter_linear_mipmap_anisotropic;
uniform sampler2D arm:repeat_enable,filter_linear_mipmap_anisotropic;
uniform sampler2D profile:repeat_enable,filter_linear_mipmap;
uniform sampler2D fines:repeat_enable,filter_linear_mipmap;
uniform sampler2D sky_access:repeat_disable,filter_linear_mipmap;
varying vec3 wall;
void vertex(){
 wall=VERTEX;
 TANGENT=vec3(1.,0.,0.);
 BINORMAL=vec3(0.,1.,0.);
}
// The mesh follows the broad displacement. Only trace the difference from
// the interpolated bed, limiting travel at grazing angles and across mip levels.
vec2 recess(vec2 uv,vec3 ray,float dist){
 float weight=1.-smoothstep(3.,10.,dist);
 if(weight<.01)return uv;
 float mip=clamp(log2(max(.75,dist*1.5)),0.,4.);
 float bed=textureLod(profile,uv,4.).r;
 vec2 travel=ray.xy/max(.34,abs(ray.z))*(.044/3.)*weight;
 float top=bed+.098;
 vec2 start=uv+travel*.098;
 vec2 step_uv=travel*.024;
 float a=textureLod(profile,start,mip).r-top;
 for(int k=0;k<15;k++){
   if(a>=0.)break;
   float old=a;
   start-=step_uv;
   top-=.024;
   a=textureLod(profile,start,mip).r-top;
   if(a>=0.)start+=step_uv*clamp(a/max(.0001,a-old),0.,1.);
 }
 return start;
}
void fragment(){
 float dist=length(VERTEX);
 vec3 ray=vec3(dot(VIEW,TANGENT),-dot(VIEW,BINORMAL),dot(VIEW,NORMAL));
 vec2 uv=recess(UV,ray,dist);
 vec2 dx=dFdx(UV),dy=dFdy(UV);
 vec3 c=textureGrad(clay,uv,dx,dy).rgb;
 vec3 n=textureGrad(pores,uv,dx,dy).rgb;
 vec2 ar=textureGrad(arm,uv,dx,dy).rg;
 float h=textureGrad(profile,uv,dx,dy).r;
 float sky=texture(sky_access,vec2(.5+wall.x/40.,1.-wall.y/16.)).r;
 // Deposits catch on upward facing brick lips and sheltered bed joints.
 float slope=smoothstep(.49,.84,n.g);
 float joint=1.-smoothstep(.713,.824,h);
 float shelter=1.-sky;
 float grain=smoothstep(.719,.831,texture(fines,wall.xy*.82).r);
 float patch=smoothstep(.724,.819,texture(fines,wall.xy*.126+vec2(.113,.61)).r);
 float crumbs=smoothstep(.719,.831,texture(fines,wall.xy*3.45).r);
 float footing=1.-smoothstep(.17,.59+grain*.45,wall.y);
 float dust=clamp((.034+.26*slope+.26*joint+.32*shelter+.34*footing)*(.08+.79*grain+.32*crumbs),0.,.63);
 float luma=dot(c,vec3(.27,.63,.10));
 vec3 fired=mix(c,vec3(luma),.18)*vec3(.69,.63,.6);
 vec3 powder=vec3(.39,.356,.31)*(.68+.39*crumbs);
 vec3 finish=mix(fired,powder,dust);
 finish*=mix(.79,1.04,patch)*mix(.73,1.,ar.x);
 ALBEDO=finish*(1.-.24*footing)*(1.-.27*shelter);
 AO=clamp(ar.x*(.26+.74*sky),.12,1.);
 ROUGHNESS=clamp(ar.y+.11*dust+.06*(grain-.5),.6,.98);
 SPECULAR=.125;
 NORMAL_MAP=n;
 NORMAL_MAP_DEPTH=mix(.88,.49,smoothstep(5.,21.,dist))*(1.-.3*dust);
}
