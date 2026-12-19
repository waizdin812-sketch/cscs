shader_type spatial;
render_mode cull_disabled;
uniform sampler2D base : source_color, filter_linear_mipmap, repeat_enable;
uniform sampler2D grain : filter_linear_mipmap, repeat_enable;
uniform sampler2D relief : hint_normal, filter_linear_mipmap, repeat_enable;
uniform vec3 tint = vec3(1.0);
uniform float metres = 1.0;
uniform int surface = 0;
uniform bool pot_present=true;
uniform float sheen = 1.0;
uniform sampler2D ground_pass : filter_linear, repeat_disable;
uniform sampler2D west_pass : filter_linear, repeat_disable;
uniform sampler2D north_pass : filter_linear, repeat_disable;
uniform bool sunlit=true;
varying vec3 world;
void vertex(){
    world=(MODEL_MATRIX*vec4(VERTEX,1.0)).xyz-vec3(-60.,36.,386.);
}
float edge(vec2 p, vec2 centre, vec2 radius, float spread){
    return smoothstep(0.,spread,length(max(abs(p-centre)-radius,vec2(0))));
}
void fragment(){
    if(!FRONT_FACING){NORMAL=-NORMAL;}
    vec2 uv=UV/metres;
    if(surface==5){uv=vec2(uv.y,uv.x*.46);}
    bool ceiling=surface==5 && abs(world.y+.429*abs(world.z)-4.25425)<.005;
    // Estimate how many texels fall under a pixel before divergent branches.
    vec2 footprint=fwidth(uv)*vec2(textureSize(relief,0));
    float fine=1.-smoothstep(1.6,12.,max(footprint.x,footprint.y));
    float across=fwidth(world.z/.175);
    vec3 albedo=texture(base,uv,.13).rgb*tint;
    float r=texture(grain,uv).r;
    float occ=1.0;
    vec3 indirect=vec3(0.0);
    if(surface==0){
        float timber=dot(albedo,vec3(.33,.55,.12));
        albedo=mix(vec3(1.04,.945,.82)*timber,albedo,.26);
    }
    vec2 p=world.xz;
    if(surface==7){
        float moss=smoothstep(.46,.78,texture(grain,uv*.38).r+.16*sin(uv.x*36.+uv.y*2.1)-.06*world.y);
        albedo*=mix(vec3(.92,.95,.99),vec3(.81,.91,.58),moss*.68);
        r=mix(.42+.38*r,.86,moss);
    }else if(surface==1){
        albedo=mix(albedo,vec3(.22,.133,.076),.28)*vec3(.79,.91,1.0); r=clamp(.465+.27*r,.49,.7);
        if(p.x<1.1){
            vec3 irradiance=texture(ground_pass,(p+vec2(4.8,3.25))/vec2(6.,6.5)).rgb;
            occ*=.13+.87*pow(irradiance.r,1.56);
            indirect=vec3(.067,.062,.051)*irradiance.g;
        }
        float wall=min(4.8-abs(p.x),3.25-abs(p.y));
        if(p.x>-.44 && p.x<.86 && p.y>2.5){wall=.5;}
        if(p.y<-.46 || p.y>.78){wall=min(wall,abs(p.x-1.08)-.08);}
        occ*=mix(.45,1.,smoothstep(.0,.32,wall));
        occ*=mix(.45,1.,edge(p,vec2(-4.21,1.32),vec2(.38,1.0),.42));
        occ*=mix(.50,1.,edge(p,vec2(2.97,-2.06),vec2(.74,1.),.39));
        occ*=mix(.56,1.,edge(p,vec2(-.76,-2.85),vec2(1.46,.31),.28));
        occ*=mix(.70,1.,edge(p,vec2(-2.92,1.32),vec2(.30,.6),.33));
        occ*=mix(.70,1.,edge(p,vec2(-3.12,-1.55),vec2(.66,.74),.45));
    }else if(surface==2){
        albedo=mix(albedo,vec3(.334,.297,.258),.52);
        if(p.x<1.1 && (p.x< -4.79 || p.y< -3.24)){
            vec3 bake=p.x< -4.79?texture(west_pass,vec2((world.z+3.25)/6.5,world.y/4.3)).rgb:texture(north_pass,vec2((world.x+4.8)/6.,world.y/3.)).rgb;
            occ*=.33+.67*bake.r;
            indirect=vec3(.12,.117,.11)*bake.g;
            if(sunlit){indirect+=vec3(.134,.10,.061)*bake.b;}
        }
        occ*=.65+.35*smoothstep(.0,.58,world.y);
        occ*=.64+.36*smoothstep(.0,.5,2.86-world.y);
        occ*=.75+.25*smoothstep(.0,.42,min(abs(4.8-abs(world.x)),abs(3.25-abs(world.z)))+.01);
    }else if(surface==4){
        float sun=smoothstep(3.75,5.32,world.z+.06*sin(world.x*11.));
        albedo*=vec3(.78,.80,.81);
        float grey=dot(albedo,vec3(.29,.54,.17));
        albedo=mix(albedo,vec3(grey*1.12,grey*1.09,grey*1.07),sun*.64);
        float film=sun*smoothstep(.21,.74,r+.09*sin(world.x*4.)); r=mix(r,.49+.15*r,film); albedo*=1.-.19*film;
        occ*=.72+.28*smoothstep(3.39,3.82,p.y);
        // Local falloff at measured post shoes and the foot ring of the clay pot.
        vec2 ends=vec2(min(abs(abs(p.x)-4.86),min(abs(p.x+.942),abs(p.x-1.383))),abs(p.y-4.995));
        occ*=mix(.42,1.,smoothstep(.0,.114,length(max(ends-vec2(.093),vec2(0)))));
        if(pot_present){occ*=mix(.44,1.,smoothstep(.132,.235,length(p-vec2(1.89,3.79))));}
        vec2 chair=mat2(vec2(.839,.545),vec2(-.545,.839))*(p-vec2(-3.726,4.09));
        float foot=min(length(vec2(abs(chair.x)-.333,chair.y-.205)),length(vec2(abs(chair.x)-.245,chair.y+.226)));
        vec2 stool=mat2(vec2(.990,-.139),vec2(.139,.990))*(p-vec2(-2.836,3.742));
        foot=min(foot,length(abs(stool)-vec2(.202,.21)));
        occ*=mix(.38,1.,smoothstep(.009,.079,foot));
        occ*=mix(.78,1.,smoothstep(.13,.55,length(chair)));
    }else if(surface==5){
        albedo*=1.11;
        float luma=dot(albedo,vec3(.36,.52,.12));
        albedo=mix(vec3(1.06,.97,.88)*luma,albedo,.49);
        r=max(r,.65);
        if(ceiling){
            // Preserve integrated seam width when the board joint becomes subpixel.
            float dist=abs(fract(world.z/.175)-.5);
            float span=clamp(across,.016,1.);
            float covered=max(0.,min(.008,dist+.5*span)-max(-.008,dist-.5*span));
            float joint=1.-mix(covered/span,.016,smoothstep(.42,1.,span));
            albedo=mix(albedo,vec3(.34,.269,.196),.56)*(.51+.49*joint);
        }
        float lower=1.-smoothstep(.0,.27,world.y);
        albedo*=1.-.29*lower;
        float trim=1.-smoothstep(.02,.45,abs(world.x-.2));
        if(world.y<.024 && world.z>3.26 && world.z<3.46){
            r*=1.-.28*trim;
            albedo*=1.+trim*.16;
        }
    }
    ALBEDO=albedo*occ;
    EMISSION=indirect*albedo*occ;
    SPECULAR=surface==4?.235:(surface==1?.139*occ:.32);
    ROUGHNESS=clamp(r*sheen+.072*(1.-fine),.26,.98);
    NORMAL_MAP=texture(relief,uv,.35).rgb;
    NORMAL_MAP_DEPTH=(surface==2?.24:(surface==1?.34:.49))*mix(.43,1.,fine);
}
