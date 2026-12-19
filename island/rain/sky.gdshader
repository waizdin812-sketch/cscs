shader_type sky;
uniform sampler2D forest:filter_linear_mipmap,repeat_enable;
void sky(){
 vec3 sun=normalize(vec3(-.976,.40,-.219));
 float d=max(dot(sun,EYEDIR),0.);
 vec3 hdr=textureLod(forest,SKY_COORDS,0.).rgb;
 vec3 air=vec3(.48,.61,.73);
 vec3 filtered=hdr/(1.+1.05*hdr);
 COLOR=filtered*(.66+.88*pow(d,5.)) + air*(.13+.273*pow(d,7.))+vec3(1.,.93,.78)*.362*pow(d,24.);
}
