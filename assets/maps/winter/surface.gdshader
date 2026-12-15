shader_type spatial;
render_mode cull_disabled;
uniform sampler2D tile : source_color, repeat_enable, filter_linear_mipmap;
uniform vec4 tint : source_color=vec4(1.);
uniform vec2 meters=vec2(2.);
uniform float rough=.87;
// Large terrain meshes can miss the compatibility renderer's per-object spot list.
uniform vec4 torch_axis = vec4(0.);
uniform vec4 torch_origin = vec4(0.);
uniform int ally_count=0;
uniform vec4 ally_origins[4];
uniform vec4 ally_axes[4];
uniform int kind=0;
uniform sampler2D mud_scan : source_color, repeat_enable, filter_linear_mipmap;
uniform sampler2D stone_diff : source_color, repeat_enable, filter_linear_mipmap;
uniform sampler2D stone_normal : hint_normal, repeat_enable, filter_linear_mipmap;
uniform sampler2D stone_arm : repeat_enable, filter_linear_mipmap;
uniform sampler2D footways : repeat_disable, filter_linear;
uniform sampler2D roads : repeat_disable, filter_linear;
varying vec3 wp;
varying vec3 wn;
varying float local_height;
uniform sampler2D exposed_brick : source_color, repeat_enable, filter_linear_mipmap;
void vertex(){wp=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;wn=normalize(MODEL_NORMAL_MATRIX*NORMAL);local_height=VERTEX.y;}
float hash(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+1.),f.x),f.y);}
void fragment(){vec3 w=abs(normalize(wn));vec2 uv=w.y>.55?wp.xz:(w.x>w.z?vec2(wp.z,-wp.y):vec2(wp.x,-wp.y));vec3 tex=texture(tile,uv/meters).rgb;
float patch=n(wp.xz*.46)*.48+n(wp.xz*1.7)*.25+n(wp.xz*5.3)*.17+n(wp.xz*16.)*.10;
vec3 col=tex*tint.rgb; float relief_scale=.021;
if(kind==2){float frost=smoothstep(.53,.79,patch+.095*n(wp.xz*.035));col=mix(col,vec3(.74,.78,.83),frost*.91);}
if(kind==3){float snow=smoothstep(.29,.53,patch+.19*n(wp.xz*.19));col=mix(col,vec3(.67,.69,.74),snow*.95);}
if(kind==4){float grime=n(vec2(uv.x*.9,uv.y*.22))*.17+n(uv*.17)*.13;col*=.79+grime;}
if(kind==4 || kind==5){
    float stain=n(uv*vec2(.55,1.1))*.56+n(uv*vec2(2.4,1.7))*.29+n(uv*11.)*.15;
    float damp=(1.-smoothstep(.1,1.75,local_height+.52*(stain-.5)));
    col*=1.-damp*(.23+.21*stain);
    if(kind==5){
        float chip=smoothstep(.59,.66,stain+.13*damp);
        col=mix(col,texture(exposed_brick,uv/1.86).rgb*.82,chip);
    }
}
// Salt blooms, joint erosion and washed plaster occupy different scales.
if(kind==4 || kind==5){
    vec2 wall=uv+vec2(.12*n(uv*2.9),.09*n(uv*4.2));
    float flake=.47*n(wall*.69)+.25*n(wall*2.7)+.17*n(wall*8.3)+.11*n(wall*29.);
    float base=1.-smoothstep(.2,2.1,local_height);
    float render=smoothstep(.50,.62,flake+base*.075);
    if(kind==5){
        col=mix(col,texture(exposed_brick,wall/1.86).rgb*.84,render);
    }else{
        col=mix(col,vec3(.39,.34,.30)*( .64+.53*n(wall*25.)),render*.46);
    }
    float run=n(vec2(wall.x*3.1,wall.y*.31))*.65+n(vec2(wall.x*13.,wall.y*.8))*.35;
    col*=1.-(.16+.26*base)*smoothstep(.49,.79,run);
}
if(kind==1){
    vec2 ground=wp.xz;
    vec2 warp=vec2(n(ground*.12),n(ground*.12+37.))-.5;
    vec2 map_uv=(ground+550.)/1100.;
    float road=texture(roads,map_uv+warp*.0024).r;
    float spur=texture(footways,map_uv+warp*.00054).r;
    vec2 drift=ground*.12+warp*.56;
    float crust=smoothstep(.34,.67,.65*n(drift)+.35*n(drift*2.8+19.));
    col=mix(vec3(.73,.77,.83),col,mix(.18,.78,crust));
    relief_scale=mix(.003,.025,crust); float wear=smoothstep(.02,.91,max(road,spur)+.34*(patch-.51));
    float churn=n(ground*.83)*.43+n(ground*2.9)*.30+n(ground*6.6)*.17+n(ground*21.)*.10;
    float mud=smoothstep(.33,.63,churn+wear*.15-.095)*wear;
    vec3 earth=texture(mud_scan,ground*.48).rgb*(.70+.37*churn);
    col=mix(col,mix(col*.83,earth,mud),wear);
    // Two staggered streams of boot marks, with independent stride and heading.
    float prints=0.;
    for(int layer=0;layer<2;layer++){
        float angle=float(layer)*1.71+.34;
        mat2 rot=mat2(vec2(cos(angle),sin(angle)),vec2(-sin(angle),cos(angle)));
        vec2 pos=rot*ground+float(layer)*12.6;
        pos.x+=.21*sin(pos.y*1.4)+.32*sin(pos.y*.47);
        vec2 cell=floor(pos/vec2(.84,.52));
        float seed=hash(cell+float(layer)*47.);
        vec2 q=mod(pos,vec2(.84,.52))-vec2(.42,.26);
        q.x-=.12*(mod(cell.y,2.)-.5)+(seed-.5)*.24;
        q.y-=(hash(cell+5.)-.5)*.15;
        float turn=(hash(cell+9.)-.5)*1.4;
        q=mat2(vec2(cos(turn),sin(turn)),vec2(-sin(turn),cos(turn)))*q;
        float sole=1.-smoothstep(.78,1.1,length((q-vec2(0,.037))/vec2(.053,.097)));
        float heel=1.-smoothstep(.76,1.1,length((q+vec2(0,.096))/vec2(.045,.042)));
        prints=max(prints,max(sole,heel)*smoothstep(.13,.51,seed));
    }
    col=mix(col,mix(earth,col*.55,.28),prints*wear*.78);
    float rock=smoothstep(.09,.44,1.-w.y)*smoothstep(9.,33.,wp.y);
    col=mix(col,vec3(.20,.18,.18)*(.55+patch),rock*.89);
}
float relief=dot(tex,vec3(.30,.59,.11))*relief_scale;
vec3 px=dFdx(VERTEX), py=dFdy(VERTEX);
vec3 a=cross(py,NORMAL), b=cross(NORMAL,px);
float det=dot(px,a);
NORMAL=normalize(abs(det)*NORMAL-sign(det)*(dFdx(relief)*a+dFdy(relief)*b)+1e-10*NORMAL);
ROUGHNESS=rough;
if(kind==1){
    vec2 delta=wp.xz-vec2(-2.,-55.);
    float side=abs(delta.x-.86*sin(delta.y*.23));
    float edge=max(side/3.05,abs(delta.y)/17.);
    vec2 square=abs(wp.xz-vec2(-285.,-104.))/vec2(4.3,9.);
    edge=min(edge,max(square.x,square.y));
    float cover=1.-smoothstep(.76,1.08,edge+(patch-.5)*.63);
    if(cover>.001){
        vec2 stone_uv=wp.xz*.29;
        vec3 photographed=texture(stone_diff,stone_uv).rgb;
        vec3 arm=texture(stone_arm,stone_uv).rgb;
        float dust=smoothstep(.49,.72,patch+.14*(1.-arm.r));
        vec3 grime=texture(mud_scan,wp.xz*.48).rgb;
        float dirt=smoothstep(.42,.70,patch+(1.-arm.r)*.30);
        vec3 dirty=mix(photographed*(.62+.38*arm.r),grime,dirt*.78);
        col=mix(col,mix(dirty,tex*tint.rgb,dust*.68),cover);
        vec3 nm=texture(stone_normal,stone_uv).rgb*2.-1.;
        vec3 sn=normalize(vec3(nm.x,nm.z,-nm.y));
        NORMAL=normalize(mix(NORMAL,(VIEW_MATRIX*vec4(sn,0.)).xyz,cover*.79));
        ROUGHNESS=mix(rough,arm.g,cover);
    }
}
if(kind==1 && abs(wn.y)>.6){
    vec3 up=normalize(mat3(VIEW_MATRIX)*vec3(0.,1.,0.));
    NORMAL=normalize(mix(dot(NORMAL,up)<0.?-NORMAL:NORMAL,up,.45));
}
if(kind==1 && torch_origin.w>0.){
    vec3 ray=wp-torch_origin.xyz;
    float dist=max(length(ray),.001);
    float beam=smoothstep(torch_axis.w,1.,dot(ray/dist,torch_axis.xyz));
    float falloff=1.-smoothstep(.0,torch_origin.w,dist);
    EMISSION=col*vec3(1.,.95,.87)*beam*falloff*.87;
}
if(kind==1){
    for(int i=0;i<ally_count;i++){
        vec3 diff=wp-ally_origins[i].xyz;
        float d=max(length(diff),.001);
        float factor=smoothstep(ally_axes[i].w,1.,dot(diff/d,ally_axes[i].xyz));
        EMISSION+=col*vec3(1.,.95,.87)*factor*(1.-smoothstep(0.,62.,d))*ally_origins[i].w*.29;
    }
}
ALBEDO=col;SPECULAR=kind==2?.35:.12;}
