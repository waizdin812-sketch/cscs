shader_type spatial;
render_mode cull_disabled;
uniform sampler2D albedo_map:source_color,filter_linear_mipmap,repeat_enable;
uniform sampler2D relief:hint_normal,filter_linear_mipmap,repeat_enable;
uniform sampler2D grain:filter_linear_mipmap,repeat_enable;
#include "res://island/shaders/relief.gdshaderinc"
uniform vec3 radiance=vec3(0.);
uniform bool reclaimed_floor=false;
uniform bool upright=false;
uniform bool curtain=false;
varying float folds;
uniform bool kilim=false;
uniform sampler2D medallion:source_color,filter_linear_mipmap,repeat_disable;
varying vec2 carpet_uv;
uniform bool paved=false;
uniform sampler2D patio:filter_linear_mipmap,repeat_disable;
varying vec4 curb;
uniform bool masonry=false;
uniform sampler2D horizon:filter_linear_mipmap,repeat_disable;
varying float shelter;
uniform vec4 wall_spec=vec4(0.);
uniform sampler2D fines:filter_linear_mipmap,repeat_enable;
varying vec2 weather_uv;
varying float bed_offset;
uniform sampler2D heights:filter_linear_mipmap,repeat_enable;
uniform float amplitude=0.;
uniform sampler2D terrain_y:filter_linear,repeat_disable;
varying float rise;
varying float reveal;
uniform vec4 finish;
uniform vec3 dye:source_color;
uniform bool packed_arm;
uniform sampler2D contact:filter_linear_mipmap,repeat_disable;
uniform bool local_ao=false;
uniform vec4 origin;
uniform float span;
varying vec2 footprint;
varying vec2 st;
varying float value;
varying vec3 roof_tint;
uniform bool theatre=false;
uniform sampler2D visibility_map:filter_linear_mipmap,repeat_disable;
varying vec3 local_m;
void vertex(){
 local_m=VERTEX;

 folds=clamp(.44+VERTEX.z*4.6,.22,.99);
 carpet_uv=VERTEX.zx+.5;
 vec2 delta=(MODEL_MATRIX*vec4(VERTEX,1.)).xz-origin.xy;
 footprint=vec2(dot(delta,vec2(origin.z,-origin.w)),dot(delta,origin.wz))/max(.1,span)+.5;
 vec3 p=VERTEX*vec3(length(MODEL_MATRIX[0].xyz),length(MODEL_MATRIX[1].xyz),length(MODEL_MATRIX[2].xyz));
 vec3 axis=abs(NORMAL);
 vec3 T=axis.x>.7?vec3(0.,0.,1.):vec3(1.,0.,0.);
 TANGENT=normalize(T-dot(T,NORMAL)*NORMAL);
 BINORMAL=cross(NORMAL,TANGENT);
 vec3 o=MODEL_MATRIX[3].xyz;
 st=vec2(dot(p,TANGENT),-dot(p,BINORMAL))/finish.x;
 if(upright)st=st.yx;
 st+=vec2(fract(dot(o.xz,vec2(.173,.251))),0.);
 shelter=0.;
 bed_offset=0.;
 weather_uv=vec2(0.);
 if(wall_spec.x>0.){
   // Stable coordinates across bays, including scaled and rotated instances.
   vec3 wp=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
   vec2 outside=wp.xz+normalize(MODEL_NORMAL_MATRIX*NORMAL).xz*2.1;
   float grade=textureLod(terrain_y,(outside+1025.)/4098.,0.).r;
   shelter=textureLod(horizon,(outside+1025.)/4098.,0.).r*(1.-smoothstep(1.,15.,wp.y-grade));
   vec3 horizontal=normalize(mat3(MODEL_MATRIX)*TANGENT);
   weather_uv=vec2(dot(wp,horizontal),-wp.y);
   if(axis.y<.35){
     st=weather_uv/finish.x;
     st+=vec2(.0028*sin(wp.y*2.6+weather_uv.x*.77),.0018*sin(weather_uv.x*4.3+wp.z*.21))*wall_spec.z;
   }
   if(UV.x>0. && axis.y<.65){
     float close=1.-smoothstep(10.,15.,distance(wp,MAIN_CAM_INV_VIEW_MATRIX[3].xyz));
     float h=textureLod(heights,st,packed_arm?3.4:3.).r;
     float scar=smoothstep(.76,.836,textureLod(fines,weather_uv*.59,3.).r);
     bed_offset=clamp(h-wall_spec.y-.16*scar*wall_spec.z,-.43,.32)*UV.x*close;
     VERTEX+=NORMAL*wall_spec.x*bed_offset/max(length(mat3(MODEL_MATRIX)*NORMAL),.001);
   }
 }
 if(paved){
   float width=length(MODEL_MATRIX[0].xyz);
   curb=vec4(p.x,p.z,COLOR.g>.001?p.x+width*COLOR.g:100.,COLOR.b>.5?p.x-width*.28:100.);
 }
 rise=o.y+p.y-textureLod(terrain_y,(o.xz+1025.)/4098.,0.).r;
 reveal=clamp(1.+min(0.,p.z)*1.8,.49,1.);
 value=COLOR.r;
 roof_tint=paved?vec3(value):COLOR.rgb;
}
void fragment(){
 if(theatre){
   if(dot(NORMAL,VIEW)<0.){NORMAL=-NORMAL;BINORMAL=-BINORMAL;}
 }else if(!FRONT_FACING)NORMAL=-NORMAL;
 vec3 ray=vec3(dot(VIEW,TANGENT),-dot(VIEW,BINORMAL),dot(VIEW,NORMAL));
 float distance_m=length(VERTEX);
 vec2 start=st;
 if(wall_spec.x>0.){
   float fade=1.-smoothstep(5.,18.,distance_m);
   start+=ray.xy/max(abs(ray.z),.29)*amplitude*fade*(1.-wall_spec.y-bed_offset);
 }
 vec3 hit=relief_hit(heights,start,ray,amplitude,distance_m);
 vec3 c=texture(albedo_map,hit.xy).rgb*hit.z;
 if(reclaimed_floor){
  float luminance=dot(c,vec3(.2126,.7152,.0722));
  c=mix(vec3(luminance),c,.23);
 }
 if(masonry){
   float grime=texture(grain,st*.34).r;
   c*=mix(.44,.91,smoothstep(-.07,.76+grime,rise))*reveal;
   c*=mix(.81,1.09,smoothstep(.1,14.,rise));
 }
 vec3 r=texture(grain,hit.xy).rgb;
 ALBEDO=c*dye*roof_tint*(packed_arm?mix(.48,1.,r.r):1.);
 EMISSION=radiance*(.74+.36*c.r);
 if(paved){
   float foot=length(vec2(curb.z,curb.y-.11));
   ALBEDO*=.32+.68*smoothstep(.56,.96,foot);
   ALBEDO*=texture(patio,vec2(curb.w,curb.y-.04)/2.4+.5).r;
   ALBEDO*=.58+.42*smoothstep(-1.08,-.57,curb.y);
 }
 if(curtain){
  ALBEDO*=folds*vec3(.99,.85,.72);
 }
 if(kilim){
  vec3 wool=texture(medallion,carpet_uv).rgb;
  vec3 yarn=mix(vec3(dot(wool,vec3(.32,.54,.14)))*vec3(1.19,1.,.84),wool,.62);
  ALBEDO=(yarn*.8+vec3(.093,.068,.051))*(.55+.85*c.r)*value;
 }
 if(local_ao){float a=texture(contact,clamp(footprint,vec2(0.),vec2(1.))).r; AO=a; ALBEDO*=mix(.55,1.,a);}
 ROUGHNESS=clamp(finish.y+.36*((packed_arm?r.g:r.r)-.5),.15,1.);
 METALLIC=finish.z;
 SPECULAR=mix(.22,.43,finish.z);
 if(theatre){
   float sky=texture(visibility_map,vec2(.5+local_m.x/40.,1.-local_m.y/16.)).r;
   float edge=1.-smoothstep(.13,.48,local_m.z);
   float access=mix(1.,sky,edge);
   AO=.18+.82*access;
   ALBEDO*=mix(vec3(.54,.56,.61),vec3(1.),access);
   float base=1.-smoothstep(.12,.88+r.r*.31,local_m.y);
   ALBEDO*=1.-.26*base;
   ROUGHNESS=clamp(ROUGHNESS+.11*base,.16,1.);
 }
 NORMAL_MAP=texture(relief,hit.xy).rgb;
 NORMAL_MAP_DEPTH=finish.w;
 if(wall_spec.x>0.){
   if(!theatre && FRONT_FACING){
     // Sky visibility affects indirect light only. The inner face uses room lighting.
     AO=1.-.39*shelter;
   }
   float wear=wall_spec.z;
   float h=texture(heights,hit.xy).r;
   float trough=1.-smoothstep(wall_spec.y-.19,wall_spec.y+.045,h);
   float patch=texture(fines,weather_uv*.117).r;
   float fine=texture(fines,weather_uv*.59).r;
   float grit=texture(fines,weather_uv*3.4).r;
   float scar=smoothstep(.76,.836,fine)*smoothstep(.7,.82,patch);
   float dust=wear*(.31*trough+.23*smoothstep(.54,.8,NORMAL_MAP.g)+.48*scar)
              *smoothstep(.681,.823,grit);
   float luma=dot(ALBEDO,vec3(.3,.59,.11));
   ALBEDO=mix(ALBEDO,vec3(1.08,1.,.86)*(.105+luma*.78),dust);
   ALBEDO*=1.+wear*(.17*(smoothstep(.68,.82,patch)-.5)-.12*trough-.11*scar);
   ROUGHNESS=clamp(ROUGHNESS+.12*dust+.09*scar*wear,.17,.99);
   NORMAL_MAP_DEPTH=wall_spec.w*mix(1.,.53,smoothstep(5.,26.,distance_m));
 }
}
