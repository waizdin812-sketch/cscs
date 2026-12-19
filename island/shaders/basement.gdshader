shader_type spatial;
render_mode cull_disabled;
uniform sampler2D slab:source_color,filter_linear_mipmap,repeat_enable;
uniform sampler2D relief:hint_normal,filter_linear_mipmap,repeat_enable;
varying vec2 p;
void vertex(){
 p=(MODEL_MATRIX*vec4(VERTEX,1.)).xz-vec2(2082.,190.);
 TANGENT=vec3(1.,0.,0.);
 BINORMAL=vec3(0.,0.,1.);
}
void fragment(){
 if(!FRONT_FACING)NORMAL=-NORMAL;
 float bay=smoothstep(5.46,5.56,abs(p.x));
 float marks=texture(slab,p*.167).r;
 float patina=texture(slab,p*.049+.38).r;
 float tire=1.-smoothstep(.09,.35,abs(abs(p.x)-.88));
 float edge=min(12.-abs(p.x),min(38.-p.y,p.y));
 vec2 post=vec2(abs(p.x)-6.,mod(p.y+1.5,9.)-4.5);
 float occlusion=(.52+.48*smoothstep(0.,1.1,edge))*(.62+.38*smoothstep(.14,1.32,length(post)));
 vec3 resin=mix(vec3(.15,.17,.173),vec3(.053,.139,.137),bay);
 ALBEDO=resin*(.59+1.37*marks+.45*patina)*(1.-.17*tire)*occlusion;
 ROUGHNESS=.49+.2*patina+.12*marks;
 NORMAL_MAP=texture(relief,p*.24).rgb;
 NORMAL_MAP_DEPTH=.078;
 SPECULAR=.22;
}
