shader_type spatial;
uniform sampler2D timber:source_color,filter_linear_mipmap,repeat_enable;
uniform sampler2D detail:hint_normal,filter_linear_mipmap,repeat_enable;
uniform sampler2D rough:filter_linear_mipmap,repeat_enable;
varying vec2 veneer;
void vertex(){
    // Cross-grain on the bent back shell, long grain on the uprights.
    vec3 p = VERTEX;
    veneer = p.y>.49 ? vec2(p.y,p.x+.26*p.x*p.x*p.x) : vec2(p.x+p.z*.81,p.y);
    veneer /= vec2(.39,.89);
}
void fragment(){
    vec3 c=texture(timber,veneer).rgb;
    ALBEDO=mix(c,vec3(dot(c,vec3(.32,.51,.17))),.30)*vec3(1.06,1.02,.96);
    NORMAL_MAP=texture(detail,veneer).rgb;
    NORMAL_MAP_DEPTH=.2;
    ROUGHNESS=.37+.32*texture(rough,veneer).r;
    SPECULAR=.27;
}
