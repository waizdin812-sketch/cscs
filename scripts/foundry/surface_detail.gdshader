shader_type spatial;

uniform sampler2D color_map : source_color, hint_default_white, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D normal_map : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D rough_map : hint_default_white, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D aggregate : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D paving_color : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D paving_normal : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec2 uv_scale = vec2(1.0);
uniform vec4 tint : source_color = vec4(1.0);
uniform int surface_kind = 0; // 0 masonry, 1 timber, 2 asphalt, 3 tile, 4 imported pavement, 5 concrete, 6 painted steel
uniform float roughness_scale = 0.9;
varying vec3 position_world;
varying vec3 normal_world;
varying float local_height;

float field(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f *= f * (3.0 - 2.0 * f);
	vec4 n = fract(sin(vec4(dot(i, vec2(127.1,311.7)), dot(i+vec2(1,0),vec2(127.1,311.7)),
		dot(i+vec2(0,1),vec2(127.1,311.7)), dot(i+1.0,vec2(127.1,311.7)))) * 43758.5453);
	return mix(mix(n.x,n.y,f.x),mix(n.z,n.w,f.x),f.y);
}

// Warped, interrupted seams break up otherwise uniform surfaces.
float fissure(vec2 p) {
	vec2 skew = mat2(vec2(0.88, 0.47), vec2(-0.47, 0.88)) * p;
	vec2 cell_uv = skew + vec2(field(p * 2.24), field(p * 2.47 + 17.0)) * 0.29;
	vec2 edge = abs(fract(cell_uv) - 0.5);
	float seam = 0.5 - max(edge.x, edge.y);
	float aa = clamp(fwidth(seam), 0.002, 0.021);
	return (1.0 - smoothstep(0.003, 0.003 + aa, seam))
		* smoothstep(0.43, 0.69, field(p * 0.98 + 7.0));
}

void vertex() {
	position_world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	normal_world = normalize(MODEL_NORMAL_MATRIX * NORMAL);
	local_height = VERTEX.y;
}

void fragment() {
	vec2 uv = UV * uv_scale;
	vec3 base = texture(color_map, uv).rgb * tint.rgb;
	vec3 relief = texture(normal_map, uv).rgb;
	float rough = texture(rough_map, uv).r * roughness_scale;
	vec2 sheet = vec2(abs(normal_world.x) > 0.5 ? position_world.z : position_world.x, position_world.y);
	vec2 plane = abs(normal_world.y) > 0.65 ? position_world.xz : sheet;
	float sand = dot(texture(aggregate, plane * 1.1).rgb, vec3(0.299,0.587,0.114));
	float mottling = field(plane * 2.4);
	float grime = field(plane * 0.51 + 11.0) * 0.52 + mottling * 0.48;
	if (surface_kind == 0) {
		float damp_height = mix(0.25, 0.94, field(sheet * vec2(0.71, 0.18)));
		float splash = (1.0 - smoothstep(0.05, damp_height, local_height)) * smoothstep(0.24,0.79,grime);
		float repair = smoothstep(0.47, 0.63, field(sheet * 0.81 + 39.0) * 0.76 + mottling * 0.24);
		float salt = smoothstep(0.62, 0.84, field(sheet * vec2(1.05,6.3)) * 0.64 + sand * 0.36) * splash;
		float hairline = fissure(sheet * 1.82) * smoothstep(0.59, 0.82, field(sheet * 0.5)) * (1.0 - smoothstep(0.33, 0.69, sand));
		base = mix(base, base * vec3(0.78, 0.86, 0.79), repair * 0.50);
		base = mix(base, base * 0.39, hairline * 0.56);
		base = mix(base, base * 1.34, salt * 0.38);
		float streak = smoothstep(0.61,0.84, field(sheet * vec2(3.6, 0.28)) * 0.73 + mottling*0.27);
		float chips = smoothstep(0.43,0.67, sand) * smoothstep(0.50,0.87,mottling);
		base *= 0.84 + sand * 0.25 + grime * 0.18;
		base = mix(base, base * vec3(0.53,0.57,0.47), min(0.70,splash*0.78+streak*0.29));
		base = mix(base, base*0.55, chips*0.44);
		rough = mix(rough, 0.96, splash * 0.77);
	} else if (surface_kind == 1) {
		float handling = exp(-length(vec2((local_height-1.05)*4.0, (UV.x-0.44)*1.5)));
		float worn = smoothstep(0.54,0.76,grime + sand*0.16);
		base *= 0.84 + 0.24 * sand + 0.13*mottling;
		base = mix(base, base*vec3(1.26,1.21,1.12), worn*(0.42 + 0.36*handling));
		base *= mix(0.76,1.0,smoothstep(0.05,0.54,local_height));
		rough = mix(rough, 0.47, handling*worn*0.68);
	} else if (surface_kind == 2) {
		vec2 p = position_world.xz;
		float repaired = smoothstep(0.52,0.62,field(p * vec2(0.64,0.19))*0.7+field(p*1.35)*0.3);
		float lane = exp(-pow((abs(p.x-196.0)-2.55)*1.24,2.0));
		float speckle = texture(aggregate,p*2.1).r;
		base *= (0.53 + sand*0.60 + 0.27*mottling + speckle*0.22)*(1.0 - repaired*0.39-lane*0.18);
		base *= 1.0 - fissure(p*0.91)*0.42;
		rough = mix(0.94,0.63,repaired*0.65+lane*0.24);
	} else if (surface_kind == 4) {
		vec2 p = position_world.xz;
		float east = step(92.0,p.x)*step(39.0,p.y);
		if (east > 0.5 && normal_world.y > 0.84) {
			base = texture(paving_color,UV*1.04).rgb;
			relief = texture(paving_normal,UV*1.04).rgb;
			float damp = smoothstep(0.39,0.73,grime);
			base *= mix(vec3(1.1,1.06,1.0),vec3(0.63,0.66,0.53),damp);
			rough = mix(0.92,0.78,damp);
		}
		if (normal_world.y > 0.84) {
			float joint = fissure(p * 1.16);
			float growth = smoothstep(0.38, 0.76, field(p * vec2(0.47,1.05))) * joint;
			base = mix(base, base*0.46, joint * 0.45);
			base = mix(base, base * vec3(0.69,0.83,0.56), growth * 0.92);
		}
	} else if (surface_kind == 5) {
		float pooling = (1.0-smoothstep(0.03,1.2,position_world.y)) * smoothstep(0.25,0.81,grime);
		float runoff = smoothstep(0.50,0.88,field(sheet*vec2(3.4,0.23))*0.75 + sand*0.25);
		float small_pits = smoothstep(0.59,0.78,sand) * mottling;
		base *= 0.73+0.23*mottling+0.28*sand;
		base = mix(base,base*vec3(0.49,0.57,0.45),min(0.85,pooling*0.73+runoff*0.47));
		base *= 1.0 - fissure(plane * 1.85)*0.36 - small_pits*0.27;
		rough = mix(0.83,0.97,pooling);
	} else if (surface_kind == 6) {
		float toe = 1.0 - smoothstep(0.0,0.63,local_height);
		float speckling = texture(aggregate, plane * 7.6).r;
		float chipped_paint = field(plane*13.0)*0.52 + speckling*0.30 + mottling*0.18 + toe*0.16;
		float chips = smoothstep(0.54,0.64,chipped_paint);
		float corrosion = smoothstep(0.50,0.65,chipped_paint) - chips;
		float rust = smoothstep(0.36,0.78,grime+toe*0.2);
		float scraped = smoothstep(0.60,0.87,field(plane*vec2(21.0,1.3))) * chips;
		base *= 0.78+0.38*sand;
		vec3 exposed = mix(vec3(0.22,0.20,0.17),vec3(0.32,0.13,0.060),rust);
		base = mix(base, exposed, chips * 0.86 + corrosion * 0.21);
		base = mix(base,vec3(0.44,0.42,0.36),scraped*0.57);
		rough = mix(0.64,0.93,chips*0.82);
	} else {
		base *= 0.71 + sand*0.37 + 0.24*mottling;
	}
	ALBEDO = base;
	ROUGHNESS = clamp(rough, 0.24, 1.0);
	NORMAL_MAP = relief;
	NORMAL_MAP_DEPTH = 0.85;
}
