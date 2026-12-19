shader_type spatial;
render_mode blend_add, unshaded, cull_disabled, depth_draw_never, fog_disabled;
// Expand the centreline perpendicular to the projected tangent. Retain scene depth testing.
void vertex(){
    vec3 eye=(MODELVIEW_MATRIX*vec4(VERTEX,1.)).xyz;
    vec3 axis=mat3(MODELVIEW_MATRIX)*NORMAL;
    vec2 t=axis.xy*eye.z-eye.xy*axis.z;
    vec2 side=vec2(-t.y,t.x)/max(.001,length(t));
    eye.xy+=side*UV.x*UV2.x;
    eye-=normalize(eye)*.052;
    POSITION=PROJECTION_MATRIX*vec4(eye,1.);
}
void fragment(){
    float d=abs(UV.x);
    ALBEDO=mix(vec3(1.,.085,.012),vec3(1.,.52,.13),UV.y);
    ALPHA=UV2.y*(.45*exp(-320.*d*d)+.33*exp(-6.*d)+.1*exp(-2.*d))*(1.-smoothstep(.68,1.,d));
}
