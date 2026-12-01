shader_type canvas_item;
render_mode unshaded;
uniform sampler2D rendered_frame : hint_screen_texture, repeat_disable, filter_nearest;

void fragment() {
	// Original config.cfg uses gamma 3. Match the RGB response of the captured room.
	COLOR = vec4(pow(texture(rendered_frame, SCREEN_UV).rgb, vec3(0.76)), 1.0);
}
