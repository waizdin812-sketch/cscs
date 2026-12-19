shader_type spatial;
render_mode cull_disabled, unshaded, blend_mix;
uniform bool studio=false;
uniform sampler2D canopy : filter_linear_mipmap, repeat_enable;
uniform sampler2D dust : filter_linear_mipmap, repeat_enable;
void fragment(){
    vec3 n=normalize(NORMAL);
    vec3 reflected=normalize(mat3(INV_VIEW_MATRIX)*reflect(-VIEW,n));
    vec2 env=vec2(atan(reflected.x,reflected.z)/(2.*PI)+.5,acos(clamp(reflected.y,-1.,1.))/PI);
    float film=texture(dust,UV*vec2(.85,.2)).r;
    vec3 sky=textureLod(canopy,env,1.65).rgb;
    ALBEDO=sky/(sky+vec3(.46))*.86+vec3(.033,.058,.062);
    if(studio){ALBEDO=vec3(.41);}
    ALPHA=clamp(.084+.038*film+.61*pow(1.-abs(dot(n,VIEW)),2.45),.085,.69);
}
