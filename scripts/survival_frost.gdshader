shader_type canvas_item;
render_mode unshaded;
uniform float cold = 0.0;
float hash(vec2 p) { return fract(sin(dot(p,vec2(321.71,47.13)))*43758.545); }
float noise2(vec2 p) {
	vec2 i=floor(p);
	vec2 f=smoothstep(vec2(0.),vec2(1.),fract(p));
	return mix(mix(hash(i),hash(i+vec2(1.,0.)),f.x),mix(hash(i+vec2(0.,1.)),hash(i+vec2(1.)),f.x),f.y);
}
void fragment(){
	vec2 p=UV*2.-1.;
	float rim=max(abs(p.x),abs(p.y));
	float haze=0.;
	if(rim>.64){
		float crystal=.56*noise2(UV*24.)+.30*noise2(UV*96.)+.14*noise2(UV*480.);
		haze=smoothstep(1.0-.28*cold,1.05,rim+crystal*.074)*(.22+.46*crystal);
	}
	float phase=fract(TIME*.30);
	vec2 breath=(UV-vec2(.49+.08*phase,1.04-.38*phase))/(.12+phase*.27);
	float vapor=(1.-smoothstep(.08,1.,length(breath)))*sin(phase*3.14159);
	if(vapor>0.) haze+=vapor*(.11+.19*noise2(breath*3.-TIME*.32));
	COLOR=vec4(.73,.87,.95,haze*cold);
}
