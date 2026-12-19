// Metre-scaled height intersection, faded before the relief becomes subpixel.
vec3 relief_hit(sampler2D heights, vec2 uv, vec3 ray, float amplitude, float distance_m) {
 float fade=1.-smoothstep(5.,18.,distance_m);
 if(fade<.005 || amplitude==0.)return vec3(uv,1.);
 vec2 step_uv=ray.xy*amplitude*fade/max(abs(ray.z),.29)/10.;
 float mip=clamp(log2(max(.0001,distance_m)*.68),0.,5.);
 vec2 q=uv;
 float above=textureLod(heights,q,mip).r-1.;
 float prior=above;
 for(int i=1;i<=10;i++){
  q-=step_uv;
  prior=above;
  above=textureLod(heights,q,mip).r+float(i)*.1-1.;
  if(above>=0.)break;
 }
 q+=step_uv*clamp(above/max(above-prior,.0001),0.,1.);
 return vec3(q,mix(1.,.59+.51*textureLod(heights,q,mip).r,fade));
}
