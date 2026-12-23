#version 450
layout(binding=0) uniform sampler2DArray atlas;
layout(location=2) in vec3 uv;
void main(){if(texture(atlas,uv).a<.29)discard;}
