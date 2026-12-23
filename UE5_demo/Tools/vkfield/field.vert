#version 450
layout(location=0) in vec3 position;
layout(location=1) in vec3 normal;
layout(location=2) in vec3 coords;
layout(location=3) in vec4 originYaw;
layout(location=4) in vec4 scalePitch;
layout(location=0) out vec3 world;
layout(location=1) out vec3 N;
layout(location=2) out vec3 uv;
layout(location=3) out vec3 lightCoord;
layout(push_constant) uniform Camera { vec4 eye; vec4 forward; vec4 sun; } cam;
void main(){
 float a=originYaw.w, b=scalePitch.w;
 mat3 R=mat3(cos(a),sin(a),0,-sin(a),cos(a),0,0,0,1)*
        mat3(cos(b),0,-sin(b),0,1,0,sin(b),0,cos(b));
 world=originYaw.xyz+R*(position*scalePitch.xyz);
 N=normalize(R*(normal/scalePitch.xyz));
 uv=vec3(coords.xy,2.*coords.z);
 vec3 L=normalize(cam.sun.xyz), S=normalize(cross(vec3(0,0,1),L));
 vec3 p=world-vec3(23,0,4);
 lightCoord=vec3(dot(p,S)/46.,dot(p,cross(S,L))/46.,.5-dot(p,L)/240.);
 if(cam.sun.w>0.5) gl_Position=vec4(lightCoord,1);
 else {
  vec3 f=normalize(cam.forward.xyz), r=normalize(cross(vec3(0,0,1),f)), u=cross(f,r);
  vec3 q=world-cam.eye.xyz;
  float z=dot(q,f);
  gl_Position=vec4(dot(q,r)*cam.forward.w,-dot(q,u)*cam.forward.w*1.7777778,z*1.0002-.12,z);
 }
}
