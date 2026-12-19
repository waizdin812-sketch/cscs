shader_type sky;
uniform sampler2D panorama : source_color, filter_linear_mipmap, repeat_enable;
uniform sampler2D forest:filter_linear_mipmap,repeat_enable;
uniform float woodland=0.;
void sky(){
 vec3 v=EYEDIR;
 float glow=max(dot(v,LIGHT0_DIRECTION),0.);
 vec2 st=vec2(atan(v.z,v.x)/TAU+.013,.5+asin(clamp(v.y,0.,1.))/PI);
 vec3 sky_tex=texture(panorama,vec2(st.x,1.-st.y)).rgb;
 sky_tex=mix(sky_tex,vec3(dot(sky_tex,vec3(.28,.58,.14))),.48);
 vec3 sky_col=mix(vec3(.72,.806,.86),sky_tex*vec3(.72,.75,.76)+vec3(.118,.15,.17),smoothstep(-.055,.56,v.y));
 vec3 coast=mix(vec3(.19,.233,.26),sky_col,smoothstep(-.25,.01,v.y))+
 vec3(1.,.887,.71)*(.36*pow(glow,17.)+.65*pow(glow,330.)+2.5*pow(glow,15000.));
 COLOR=coast;
 if(woodland>0.){
    vec3 sun=normalize(vec3(-.976,.40,-.219));
    float d=max(dot(sun,EYEDIR),0.);
    vec3 hdr=textureLod(forest,SKY_COORDS,0.).rgb;
    vec3 filtered=hdr/(1.+1.05*hdr);
    vec3 woods=filtered*(.66+.88*pow(d,5.))+vec3(.48,.61,.73)*(.13+.273*pow(d,7.))+vec3(1.,.93,.78)*.362*pow(d,24.);
    COLOR=mix(coast,woods,woodland);
 }
}
