shader_type spatial;
render_mode cull_disabled,alpha_to_coverage_and_one;
uniform sampler2D twig : source_color, filter_linear_mipmap, repeat_enable;
uniform sampler2D mask : filter_linear_mipmap, repeat_enable;
uniform sampler2D nmap : hint_normal, filter_linear_mipmap, repeat_enable;
uniform sampler2D rough : filter_linear_mipmap, repeat_enable;
void fragment(){
    float coverage=texture(mask,UV).r;
    // Resolve subpixel edges with the multisample mask. No animated dither.
    float width=clamp(fwidth(coverage)*.52,.07,.32);
    ALPHA=smoothstep(.39-width,.39+width,coverage);
    ALPHA_SCISSOR_THRESHOLD=.01;
    ALPHA_ANTIALIASING_EDGE=.005;
    ALPHA_TEXTURE_COORDINATE=UV*vec2(textureSize(mask,0));
    if(!FRONT_FACING){NORMAL=-NORMAL;}
    ALBEDO=texture(twig,UV).rgb*vec3(.75,.88,.79);
    NORMAL_MAP=texture(nmap,UV).rgb;
    NORMAL_MAP_DEPTH=.39;
    ROUGHNESS=.65+.32*texture(rough,UV).r;
    SPECULAR=.18;
    BACKLIGHT=ALBEDO*(.026+.16*(1.-smoothstep(.39,.77,coverage)));
}
