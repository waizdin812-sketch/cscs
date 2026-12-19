shader_type spatial;
render_mode cull_disabled;
uniform sampler2D base:source_color,filter_linear_mipmap;
uniform sampler2D relief:hint_normal,filter_linear_mipmap;
uniform sampler2D grain:filter_linear_mipmap;
uniform int kind;
uniform bool forest_floor=false;
varying vec3 local;
varying vec4 variation;
varying float aged;
varying float roof;
void vertex(){
 variation=INSTANCE_CUSTOM;
 roof=forest_floor?0.:step(38.0,MODEL_MATRIX[3].y);
 aged=1.-smoothstep(.56,.81,variation.x);
 if(kind==0 && roof<.5){
    VERTEX.y=mix(VERTEX.y,VERTEX.y*.34-.005,aged);
    NORMAL.xz*=1.-.56*aged; NORMAL=normalize(NORMAL);
 }
 local=VERTEX;
}
void fragment(){
 if(!FRONT_FACING){NORMAL=-NORMAL;}
 float gloss=texture(grain,UV).g;
 vec3 c=texture(base,UV).rgb;
 float w=variation.y;
 float tip=smoothstep(.002,.024,local.y);
 if(kind==0){
   float vein=1.-smoothstep(.0002,.00145,abs(local.x-.006*sin((local.z+.056)*26.4)*((local.z+.056)*8.4)));
   vein*=1.-smoothstep(.001,.004,length(fwidth(local.xz)));
   c*=mix(vec3(.69,.79,.54),vec3(1.27,.96,.72),variation.x)*(.63+.56*tip+.17*vein);
   w=clamp(w*.62+tip*.58-.15*gloss,0.,1.);
   c*=mix(vec3(1.-.28*aged),vec3(.40,.49,.53),roof);
   w*=1.-max(.67*aged,.82*roof);
   BACKLIGHT=c*.087;
 }else{c*=.96;}
 ALBEDO=c*(.59+.63*variation.z);
 NORMAL_MAP=texture(relief,UV).rgb;
 float coarse=smoothstep(.003,.013,length(fwidth(local.xz)));
 NORMAL_MAP_DEPTH=mix(.52,.22,coarse);
 ROUGHNESS=mix(.72+.23*gloss,mix(.29,.5,coarse),w);
 SPECULAR=mix(.32,.12,roof);
}
