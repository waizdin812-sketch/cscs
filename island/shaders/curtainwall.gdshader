shader_type spatial;
render_mode cull_disabled;
varying float local_height;
varying float tint;
varying vec3 world_pos;
// Reflected sight line against the coarse mass of the neighbouring blocks.
// Attenuate skylight where a building hides it, never add emissive colour.
float screen_block(vec3 p,vec3 invdir,vec3 centre,vec3 halfsize){
 vec3 t=(centre-p)*invdir;
 vec3 d=abs(invdir)*halfsize;
 vec3 f=t-d,b=t+d;
 float entry=max(max(f.x,f.y),f.z);
 float leave=min(min(b.x,b.y),b.z);
 if(entry<.2 || leave<=entry)return 0.;
 vec3 q=p+entry/invdir-centre;
 float sill=smoothstep(.08,.16,abs(fract((q.y+halfsize.y)/3.7)-.5));
 return (.44+.26*sill)*smoothstep(0.,1.1,leave-entry);
}
void vertex(){
 local_height=VERTEX.y;
 vec3 p=MODEL_MATRIX[3].xyz;
 tint=fract(dot(p,vec3(.341,.211,.076)));
 world_pos=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
}
void fragment(){
 if(!FRONT_FACING)NORMAL=-NORMAL;
 vec3 d=(INV_VIEW_MATRIX*vec4(reflect(-VIEW,NORMAL),0.)).xyz;
 vec3 ray=1./(d+vec3(.00001));
 float occ=0.;
 occ=max(occ,screen_block(world_pos,ray,vec3(-16.80,16.03,65.00),vec3(7.50,10.53,6.25)));
 occ=max(occ,screen_block(world_pos,ray,vec3(-66.00,71.08,6.00),vec3(10.50,67.29,11.50)));
 occ=max(occ,screen_block(world_pos,ray,vec3(-66.00,71.12,55.00),vec3(10.50,65.85,12.50)));
 occ=max(occ,screen_block(world_pos,ray,vec3(26.00,75.69,6.00),vec3(12.50,71.90,13.00)));
 occ=max(occ,screen_block(world_pos,ray,vec3(70.00,41.29,9.00),vec3(10.00,37.40,9.50)));
 occ=max(occ,screen_block(world_pos,ray,vec3(73.00,59.66,55.00),vec3(8.00,54.40,11.50)));
 occ=max(occ,screen_block(world_pos,ray,vec3(-27.00,43.37,120.00),vec3(11.00,36.40,11.50)));
 occ=max(occ,screen_block(world_pos,ray,vec3(60.00,40.27,123.00),vec3(9.00,32.90,11.50)));
 occ=max(occ,screen_block(world_pos,ray,vec3(-121.00,23.19,5.00),vec3(8.50,19.40,7.00)));
 occ=max(occ,screen_block(world_pos,ray,vec3(-114.00,29.51,53.00),vec3(7.50,24.40,9.00)));
 occ=max(occ,screen_block(world_pos,ray,vec3(-208.86,14.99,29.55),vec3(6.49,9.75,6.13)));
 occ=max(occ,screen_block(world_pos,ray,vec3(-121.61,16.61,-52.22),vec3(5.34,9.75,4.63)));
 occ=max(occ,screen_block(world_pos,ray,vec3(-128.84,15.85,-36.72),vec3(5.98,9.75,3.78)));
 if(world_pos.x>1600.){
  occ=max(occ,screen_block(world_pos,ray,vec3(2016.00,78.01,96.00),vec3(16.10,69.60,16.10)));
  occ=max(occ,screen_block(world_pos,ray,vec3(2112.00,56.04,120.89),vec3(18.86,47.70,12.42)));
  occ=max(occ,screen_block(world_pos,ray,vec3(2183.11,65.34,135.11),vec3(12.88,57.00,12.88)));
  occ=max(occ,screen_block(world_pos,ray,vec3(2108.44,53.58,202.67),vec3(9.20,45.24,9.20)));
  occ=max(occ,screen_block(world_pos,ray,vec3(2204.44,88.94,192.00),vec3(18.86,80.60,14.72)));
  occ=max(occ,screen_block(world_pos,ray,vec3(2350.22,60.23,234.67),vec3(15.64,51.20,14.26)));
  occ=max(occ,screen_block(world_pos,ray,vec3(2414.22,42.54,248.89),vec3(18.40,32.60,16.10)));
  occ=max(occ,screen_block(world_pos,ray,vec3(2350.22,46.89,170.67),vec3(16.56,38.00,11.96)));
  occ=max(occ,screen_block(world_pos,ray,vec3(1982.00,64.60,43.00),vec3(15.64,55.00,14.72)));
  occ=max(occ,screen_block(world_pos,ray,vec3(1910.00,22.80,43.00),vec3(39.56,8.80,18.40)));
 }
 float backing=1.-smoothstep(.16,.23,fract(local_height/3.69));
 float rim=pow(1.-abs(dot(VIEW,NORMAL)),4.);
 AO=1.-occ;
 float unit=fract(tint+dot(floor(world_pos.xz*.49),vec2(.17,.29)));
 float skyline=smoothstep(-.26,.34,d.y);
 ALBEDO=mix(vec3(.017,.042,.064),vec3(.061,.129,.185),.65*skyline+.35*unit)*(1.-.61*backing)*(1.-.66*occ);
 ROUGHNESS=.157+.055*unit+.14*backing;
 METALLIC=.14;
 SPECULAR=(.29+rim*.16+.11*skyline)*(1.-.68*occ);
}
