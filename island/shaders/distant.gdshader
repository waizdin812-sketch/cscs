shader_type spatial;
render_mode unshaded,cull_disabled;
uniform sampler2D portrait:source_color,filter_linear_mipmap;
uniform sampler2D overhead:source_color,filter_linear_mipmap;
varying float bird;
varying float tone;
void vertex(){
 vec3 p=MODEL_MATRIX[3].xyz;
 vec3 dir=normalize(CAMERA_POSITION_WORLD-p);
 vec3 right=normalize(cross(vec3(0.,1.,0.),dir));
 vec3 up=normalize(cross(dir,right));
 bird=smoothstep(.56,.84,dir.y);
 tone=.57+.28*fract(sin(dot(p.xz,vec2(4.1,13.5)))*245.);
 vec3 pos=p+vec3(0.,mix(8.7,12.,bird)*length(MODEL_MATRIX[1].xyz),0.);
 pos+=right*VERTEX.x*length(MODEL_MATRIX[0].xyz)+up*VERTEX.y*length(MODEL_MATRIX[1].xyz);
 POSITION=PROJECTION_MATRIX*VIEW_MATRIX*vec4(pos,1.);
}
void fragment(){
 vec4 branch=mix(texture(portrait,UV),texture(overhead,UV),bird);
 ALPHA=branch.a;
 ALPHA_SCISSOR_THRESHOLD=.22;
 ALBEDO=branch.rgb*tone;
}
