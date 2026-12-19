shader_type spatial;
render_mode cull_disabled, blend_mix;
uniform bool opaque=false;
uniform sampler2D terrain_y:filter_linear,repeat_disable;
varying float storey;
varying float tint;
void vertex(){
 vec3 anchor=MODEL_MATRIX[3].xyz;
 storey=anchor.y-textureLod(terrain_y,(anchor.xz+1025.)/4098.,0.).r;
 tint=fract(dot(anchor,vec3(.137,.273,.121)));
}
void fragment(){
 if(!FRONT_FACING)NORMAL=-NORMAL;
 float f=pow(1.-abs(dot(normalize(NORMAL),VIEW)),4.);
 float high=smoothstep(1.8,3.0,storey);
 float outside=FRONT_FACING?1.:0.;
 ALBEDO=mix(vec3(.042,.059,.066),vec3(.068,.102,.117),tint);
 ROUGHNESS=.31+.074*tint;
 SPECULAR=mix(.022,.25,outside);
 ALPHA=opaque?1.:mix(.26,.84+.135*tint,high*outside)+.52*f*(1.-.88*high*outside);
}
