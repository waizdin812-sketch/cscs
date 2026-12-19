shader_type spatial;
render_mode cull_disabled;
uniform sampler2D soil : source_color, filter_linear_mipmap, repeat_enable;
uniform sampler2D soil_n : hint_normal, filter_linear_mipmap, repeat_enable;
uniform sampler2D soil_r : filter_linear_mipmap, repeat_enable;
uniform sampler2D path_tex : source_color, filter_linear_mipmap, repeat_enable;
uniform sampler2D path_n : hint_normal, filter_linear_mipmap, repeat_enable;
uniform sampler2D path_r : filter_linear_mipmap, repeat_enable;
uniform sampler2D litter : source_color, filter_linear_mipmap, repeat_enable;
uniform sampler2D litter_n : hint_normal, filter_linear_mipmap, repeat_enable;
uniform sampler2D litter_r : filter_linear_mipmap, repeat_enable;
varying vec3 pos;
void vertex(){
    pos=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz-vec3(-60.,36.,386.);}
void fragment(){
    vec2 p=pos.xz;
    vec2 u=vec2(p.x,-p.y)/1.98;
    vec2 v=mat2(vec2(.88,.475),vec2(-.475,.88))*u*1.055;
    vec2 w=mat2(vec2(.675,-.738),vec2(.738,.675))*u*.703;
    float grit=texture(soil_r,u).r;
    float broken=texture(litter_r,w).r;
    float patch=texture(litter_r,u*.13).r;
    float dist=max(abs(p.x)-5.05,max(-p.y-3.42,p.y-5.23));
    float lane=abs(p.x-.28-.57*(p.y-5.3)-.27*sin(1.2*(p.y-5.3)));
    float tread=(1.-smoothstep(.18,.86,lane+(broken-.53)*.62))*smoothstep(4.89,5.61,p.y);
    float drip=1.-smoothstep(.04,.49,abs(dist-.17));
    float undisturbed=smoothstep(.12,1.42,dist);
    float mix_leaf=smoothstep(.27,.84,patch*.83+broken*.42+.32*drip+.065*undisturbed-.15-.66*tread);
    float worn=clamp(tread*.95+smoothstep(.54,.87,grit)*.19,0.,1.);
    float pool=(1.-smoothstep(-.205,-.115,pos.y))*smoothstep(.46,.83,grit);
    vec3 earth=mix(texture(soil,u).rgb,texture(path_tex,v).rgb,worn);
    vec3 duff=texture(litter,w).rgb;
    float margin=smoothstep(.08,1.82,dist)*smoothstep(3.4,5.4,max(abs(p.x),-p.y));
    mix_leaf=mix(mix_leaf,.48+.43*broken,margin);
    duff*=mix(vec3(1.),vec3(.97,.87,.82),margin);
    float cover=smoothstep(7.8,12.6,max(abs(p.x),abs(p.y))+.65*patch);
    float occlusion=(1.-.16*cover)*mix(.27,1.,smoothstep(-.16,.34,dist));
    vec3 col=mix(earth,duff,mix_leaf)*(1.-.23*tread);
    ALBEDO=mix(col,vec3(dot(col,vec3(.24,.65,.11))),.18)*occlusion*(1.-.31*pool)*(.51+.21*patch)*(1.-.08*cover);
    NORMAL_MAP=mix(mix(texture(soil_n,u).rgb,texture(path_n,v).rgb,worn),texture(litter_n,w).rgb,mix_leaf);
    NORMAL_MAP_DEPTH=mix(.77,.33,smoothstep(.003,.028,length(fwidth(pos.xz))));
    ROUGHNESS=clamp(mix(mix(grit,texture(path_r,v).r,worn),broken,mix_leaf)-.08*pool,.61,.96);
}
