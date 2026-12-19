shader_type spatial;
render_mode cull_disabled,diffuse_burley,specular_schlick_ggx;
varying vec3 paint;
varying float height;
void vertex(){
 paint=COLOR.rgb;
 height=VERTEX.y;
}
void fragment(){
 if(!FRONT_FACING) NORMAL=-NORMAL;
 int trim=int(UV.x+.5);
 vec3 c=vec3(.028,.029,.031);
 float r=.53;
 float metal=.08;
 if(trim==0){c=vec3(.43,.44,.45);metal=.74;r=.27;}
 if(trim==1){c=vec3(.35,.006,.004);r=.18;}
 if(trim==2){c=vec3(.49,.13,.008);r=.24;}
 if(trim==3){c=mix(vec3(.032,.054,.068),vec3(.096,.134,.158),pow(1.-clamp(dot(NORMAL,VIEW),0.,1.),2.));metal=.12;r=.23;}
 if(trim==4){c=paint;r=.267;metal=.36;}
 if(trim==5){c=vec3(.54,.56,.53);metal=.29;r=.22;}
 if(trim==6){c=vec3(.017,.016,.015);r=.8;}
 if(trim==7){c=vec3(.006,.007,.008);r=.51;}
 if(trim==8){c=vec3(.031,.032,.031);r=.72;}
 float dry=smoothstep(.02,.45,height);
 ALBEDO=c*mix(.46,1.,dry);
 METALLIC=metal;
 ROUGHNESS=r+.12*(1.-dry);
 CLEARCOAT=trim==4?.69:0.;
 CLEARCOAT_ROUGHNESS=.21;
 SPECULAR=.34;
}
