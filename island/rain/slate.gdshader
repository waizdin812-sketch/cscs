shader_type spatial;
render_mode cull_disabled;
uniform sampler2D base:source_color,filter_linear_mipmap,repeat_enable;
uniform sampler2D relief:hint_normal,filter_linear_mipmap,repeat_enable;
uniform sampler2D grain:filter_linear_mipmap,repeat_enable;
uniform sampler2D moss:source_color,filter_linear_mipmap,repeat_enable;
varying vec3 p;
void vertex(){p=VERTEX;
 vec2 id=floor(UV);
 float edge=fract(UV.y);
 float dz=(fract(dot(id,vec2(.351,.715)))-.5)*.024*edge;
 VERTEX.z+=sign(VERTEX.z)*dz;
 VERTEX.y+=.016-.008*edge-.429*dz+.003*(fract(UV.x)-.5)*sin(id.x*4.);
 if(abs(NORMAL.y)<.3){VERTEX.y+=.003;}}
void fragment(){
 vec2 id=floor(UV);
 vec2 a=fract(UV);
 vec2 uv=fract(id*vec2(.1731,.289)) + a*vec2(.014,.024);
 vec2 dx=dFdx(UV)*vec2(.014,.024),dy=dFdy(UV)*vec2(.014,.024);
 float seed=fract(dot(id,vec2(.571,.319)));
 vec3 slate=textureGrad(base,uv,dx,dy).rgb;
 vec3 m=texture(moss,p.xz*.44).rgb;
 float g=textureGrad(grain,uv,dx,dy).r;
 float wet=smoothstep(.38,.83,.51*seed+.41*g+.09*a.y+.54*m.g);
 float fleck=texture(grain,p.xz*.08).r;
 float chip=smoothstep(.228,.337,a.y)*smoothstep(.0,.067,min(a.x,1.-a.x));
 float stain=smoothstep(.38,.61,m.g+.19*(1.-chip)+.12*seed)*smoothstep(.41,.79,seed);
 vec3 rock=vec3(.235,.269,.306)*(.49+.87*seed)*(.54+dot(slate,vec3(.32)));
 ALBEDO=mix(rock,m*vec3(.44,.54,.38),stain*.24)*(.78+.22*chip)*(1.-wet*.22);
 ROUGHNESS=mix(.84,.27,wet)+.11*stain+.14*(fleck-.54);
 SPECULAR=.34;
 NORMAL_MAP=textureGrad(relief,uv,dx,dy).rgb;
 NORMAL_MAP_DEPTH=.69;
}
