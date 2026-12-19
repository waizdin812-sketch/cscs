shader_type spatial;
render_mode cull_disabled;
uniform sampler2D leaf : source_color, filter_linear_mipmap,repeat_enable;
uniform sampler2D nmap : hint_normal, filter_linear_mipmap,repeat_enable;
uniform sampler2D arm : filter_linear_mipmap,repeat_enable;
uniform vec3 tint;
varying float height;
void vertex(){height=VERTEX.y;
 float bend=smoothstep(.035,.28,height);
 float rim=sin(3.14159*UV.x);
 float tip=smoothstep(.1,.41,length(VERTEX.xz));
 float arc=.018*sin(12.*VERTEX.z+4.*VERTEX.x);
 VERTEX.xz+=bend*vec2(arc,.012*sin(19.*VERTEX.x));
 VERTEX.y+=tip*(.012*rim-.046)+bend*.016*cos(11.*VERTEX.z);
 NORMAL.xz+=tip*normalize(VERTEX.xz+vec2(.0001))*.19;
 float curl=sin(VERTEX.x*17.+VERTEX.z*6.);
 VERTEX.y+=bend*(.036*curl-.041);
 NORMAL.xz+=vec2(-.42*cos(VERTEX.x*17.+VERTEX.z*6.),-.1*curl)*bend;
 NORMAL=normalize(NORMAL);}
void fragment(){
    if(!FRONT_FACING){NORMAL=-NORMAL;}
    vec3 ms=texture(arm,UV).rgb;
    vec3 tissue=texture(leaf,UV).rgb;
    float live=smoothstep(.005,.16,height);
    ALBEDO=pow(mix(tissue,vec3(dot(tissue,vec3(.3,.5,.2))),.18),vec3(.731))*tint*vec3(1.29,1.17,1.11)*(.67+.43*live)*mix(.61,1.,ms.r);
    ROUGHNESS=clamp(ms.g-.19*live,.39,.92);
    SPECULAR=.28;
    ROUGHNESS*=1.-.24*smoothstep(.19,.34,height);
    NORMAL_MAP=texture(nmap,UV).rgb;
    float far_leaf=smoothstep(.003,.032,length(fwidth(UV)));
    NORMAL_MAP_DEPTH=mix(.5,.21,far_leaf);
    ROUGHNESS=mix(ROUGHNESS,max(ROUGHNESS,.68),far_leaf);
    BACKLIGHT=tissue*(.10+.24*(1.-abs(dot(VIEW,NORMAL))))*live;
}
