shader_type spatial;
uniform sampler2D velvet : source_color, filter_linear_mipmap, repeat_enable;
uniform sampler2D nap : hint_normal, filter_linear_mipmap, repeat_enable;
uniform sampler2D cavity : filter_linear_mipmap, repeat_enable;
void fragment(){
    float wear=texture(velvet,UV*2.).r;
    vec3 weave=texture(nap,UV*2.).rgb;
    float edge=pow(1.-abs(dot(VIEW,NORMAL)),3.);
    float seam=texture(cavity,UV2).r;
    ALBEDO=vec3(.337,.162,.135)*(.86+.21*wear+.15*edge)*mix(.88,1.,seam);
    NORMAL_MAP=weave;
    NORMAL_MAP_DEPTH=.19;
    ROUGHNESS=clamp(.91-.17*wear+.09*weave.g,.68,.96);
    SPECULAR=.24;
}
