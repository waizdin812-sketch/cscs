shader_type spatial;
uniform sampler2D base:source_color,filter_linear_mipmap;
uniform sampler2D relief:hint_normal,filter_linear_mipmap;
uniform sampler2D grain:filter_linear_mipmap;
varying float up;
void vertex(){up=(MODEL_NORMAL_MATRIX*NORMAL).y;}
void fragment(){
 vec3 c=texture(base,UV).rgb;
 float wet=smoothstep(.18,.89,up);
 float r=texture(grain,UV).g;
 ALBEDO=(pow(c,vec3(.69))/(1.+c*2.3)+vec3(.069,.061,.054))*(.63+.32*wet);
 ROUGHNESS=mix(.84,.29+.21*r,wet);
 SPECULAR=.30;
 NORMAL_MAP=texture(relief,UV).rgb;
 float broad=smoothstep(.002,.015,length(fwidth(UV)));
 NORMAL_MAP_DEPTH=mix(.59,.28,broad);
 ROUGHNESS+=.12*broad*wet;
}
