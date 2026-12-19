shader_type spatial;
render_mode cull_disabled;
uniform bool lit = true;
varying float h;
void vertex(){h=VERTEX.y;}
void fragment(){
 float rim=pow(abs(dot(VIEW,NORMAL)),1.35);
 float core=rim*(1.0-smoothstep(.015,.21,abs(h-.353)));
 ALBEDO=vec3(.57,.56,.53)*(.65+.35*rim);
 ROUGHNESS=.44;
 SPECULAR=.19;
 EMISSION=lit?vec3(1.,.855,.616)*(.42+.35*core+.56*pow(core,12.)):vec3(0.);
}
