"""Append to graph.py. Spatially confined fog, tarn water and rising steam."""
def enum(t,word):
    keys={k.replace('_','').upper():getattr(t,k) for k in dir(t) if k[0].isupper()}
    if word in keys:return keys[word]
    found=[v for k,v in keys.items() if k.endswith(word)]
    if len(found)!=1:raise ValueError((word,tuple(keys)))
    return found[0]
noise="""
struct FogFns160
{
    float n(float2 v)
    {
        float2 ip=floor(v),fp=frac(v);
        fp=fp*fp*(3.-2.*fp);
        float4 x=frac(float4(ip.x,ip.x+1.,ip.x,ip.x+1.)*.1031);
        float4 y=frac(float4(ip.y,ip.y,ip.y+1.,ip.y+1.)*.11369);
        float4 d=x*(y+19.19)+y*(x+47.4);
        float4 h=frac((x+d)*(y+d));
        return lerp(lerp(h.x,h.y,fp.x),lerp(h.z,h.w,fp.x),fp.y);
    }
    float fb(float2 p)
    {
        float a=.52*n(p);
        p=float2(.89*p.x-.46*p.y,.46*p.x+.89*p.y)*2.17+7.1;
        a+=.292*n(p);
        p=float2(.94*p.y-.31*p.x,.31*p.y+.94*p.x)*2.415+19.2;
        return a+.188*n(p);
    }
};
FogFns160 fogfn;
"""
def lowcloud():
    # A post-tonemap pass, enabled only for the listener in these two
    # valleys. Integrate an actual segment of the view ray inside the mist,
    # bounded by the scene depth including close tree trunks and the deck.
    start('Deadwood')
    props(mat,material_domain=enum(u.MaterialDomain,'MDPOSTPROCESS'),
          blendable_location=enum(u.BlendableLocation,'AFTERTONEMAPPING'))
    screen=node('SceneTexture',-3510,0,scene_texture_id=enum(u.SceneTextureId,'PPIPOSTPROCESSINPUT0'))
    wp=node('WorldPosition',-3510,321)
    cp=node('CameraPositionWS',-3510,574)
    clock=node('Time',-3510,820)
    dim=node('ScalarParameter',-3510,1070,parameter_name='Night',default_value=.18)
    out=custom(noise+"""
float3 eye=float3(EyePos)*.01;
float3 delta=(float3(HitPos)-float3(EyePos))*.01;
float dst=length(delta);
float3 ray=delta/max(.0001,dst);
float3 src=SceneRGB.rgb;
float3 result=src;
float mono=dot(src,float3(.252,.63,.118));
float2 local=eye.xy-float2(700.,838.);
float swamp=(1.-smoothstep(91.,134.,length(local)))*(1.-smoothstep(17.,52.,eye.z));
float2 grove=eye.xy-float2(488.,1848.);
float woodHeight=1.-smoothstep(57.,101.,eye.z);
float woodR=length(grove);
float hospital=(1.-smoothstep(107.,165.,woodR))*woodHeight;
// Outside the grove, distinguish the haze seen ahead from the clean air
// beside the road. Integrate the part of the sight line inside the hollow.
if (woodR>104. && woodR<256. && eye.z>24. && woodHeight>.001) {
    float3 p=float3(grove,3.4*(eye.z-32.));
    float3 d=float3(ray.xy,3.4*ray.z);
    float inv=1./max(.001,dot(d,d));
    float axis=-dot(p,d)*inv;
    float length2=(117.*117.-dot(p,p))*inv+axis*axis;
    float chord=sqrt(max(0.,length2));
    float through=max(0.,min(dst,axis+chord)-max(0.,axis-chord));
    float aerial=(1.-exp(-through*.073))*(1.-smoothstep(184.,256.,woodR))*woodHeight;
    float3 overcast=float3(.362,.423,.412)*(1.-Night*.682);
    result=lerp(result,overcast,aerial*.956);
}
float ruins=(1.-smoothstep(76.,123.,distance(eye.xy,float2(1710.,2664.))));
if(swamp>.001) {
    float3 gray=lerp(src,float3(.862,1.,.919)*mono,.47);
    float3 pigment=lerp(gray*float3(.633,.699,.667),float3(.28,.342,.317)*(1.-Night*.68),.73*(1.-exp(-dst*.019)));
    float safe=(ray.z>0.?1.:-1.)*max(.00001,abs(ray.z));
    float2 sect=(float2(10.342,10.91)-eye.z)/safe;
    float a=clamp(min(sect.x,sect.y),0.,min(dst,147.));
    float b=clamp(max(sect.x,sect.y),0.,min(dst,147.));
    float air=0.;
    float scatter=0.;
    [unroll]
    for(int i=0;i<5;++i) {
        float3 q=eye+ray*lerp(a,b,(i+.51)*.2);
        float2 p=q.xy-float2(700.,838.);
        float inside=1.-smoothstep(.817,1.065,length((p+float2(8.,.0))/float2(90.,110.)));
        float2 drift=float2(TimeS*.0461,-TimeS*.027);
        float w=fogfn.fb(p*.244+drift+q.z*.812+.27*fogfn.n(p*.8));
        float w2=fogfn.n(p*.59-drift*1.7+q.z);
        float upper=10.811+.143*(w-.5)+.076*(w2-.5);
        float veil=inside*(1.-smoothstep(upper-.132,upper+.031,q.z));
        float vapor=smoothstep(.216,.79,.81*w+.31*w2);
        float density=veil*(.043+vapor*.533);
        air+=density;
        scatter+=density*smoothstep(10.38,10.66,q.z);
    }
    float thickness=1.-exp(-.2*air*(b-a));
    float3 milk=float3(.634,.701,.668)*(.22+.781*scatter/max(.001,air))*(1.-.746*Night);
    milk=lerp(milk,float3(.314,.376,.34)*(1.-.739*Night),smoothstep(31.,108.,a)*.831);
    float3 wet=lerp(pigment,milk,thickness);
    float mask=1.-smoothstep(10.496,10.723,eye.z);
    wet=lerp(wet,float3(.0018,.003,.0027),mask*(1.-exp(-dst*3.7)));
    result=lerp(result,wet,swamp);
}
if(hospital>.001) {
    // A different extinction coefficient outdoors and in the tunnels.
    // Beyond nine metres less than 2% of scene contrast survives.
    float above=smoothstep(25.2,29.36,eye.z);
    float2 sampleAt=grove+ray.xy*min(6.5,dst);
    float humidity=fogfn.fb(.221*sampleAt+.044*TimeS+.114*eye.z);
    // The building walls shelter its interior from the fog. Integrate
    // just the length of the ray outside the roof, so the view through
    // a broken sash still loses detail in the first ten metres outside.
    float3 raySafe=lerp(-1.,1.,step(0.,ray))*max(.0001,abs(ray));
    float3 lo=(float3(460.86,1831.96,28.92)-eye)/raySafe;
    float3 hi=(float3(515.14,1866.,40.34)-eye)/raySafe;
    float3 u=min(lo,hi);
    float3 v=max(lo,hi);
    float enter=max(0.,max(u.x,max(u.y,u.z)));
    float leave=min(dst,min(v.x,min(v.y,v.z)));
    float inner=max(0.,leave-enter);
    float outdoors=max(0.,dst-inner);
    float wall=max(outdoors-1.21,0.)*(.154+.038*humidity);
    float scatter=1.-exp(-min(19.,wall*wall*wall+.029*outdoors+.0076*inner));
    float3 smoke=float3(.383,.437,.428)*(1.-Night*.641)*(.844+.267*humidity);
    float3 green=lerp(.669*src,mono*float3(.599,.718,.661),.51);
    smoke*=lerp(1.,.552,smoothstep(.7,5.3,inner)*(1.-smoothstep(.1,4.,outdoors)));
    float3 forest=lerp(lerp(green,.846*src,.566*smoothstep(.31,2.4,inner)),smoke,scatter);
    float3 passage=lerp(.881*src,mono*float3(.58,.76,.673),.21);
    passage=lerp(passage,float3(.023,.034,.031),.47*(1.-exp(-dst*.044)));
    result=lerp(result,lerp(passage,forest,above),hospital);
}
if(ruins>.001) {
    float dust=fogfn.fb(eye.xy*.042+.016*TimeS+ray.xy*1.1);
    float3 quiet=lerp(src,mono*float3(.941,.895,.76),.338);
    result=lerp(result,lerp(quiet,float3(.522,.494,.437)*(1.-Night*.82),(.13+.231*dust)*(1.-exp(-dst*.025))),ruins);
}
return saturate(result);""",dict(EyePos=cp,HitPos=wp,TimeS=clock,SceneRGB=screen,Night=dim),3,-550,0)
    send(out,'EMISSIVE_COLOR')
    save()

def tarn(pool):
    start('Thermal' if pool else 'Oxbow')
    time=node('Time',-3671,143)
    world=node('WorldPosition',-3671,466)
    uv=custom('return float2(At.xy)*.00157-float2(.0028,.0034)*Age;',dict(At=world,Age=time),2,-2243,118)
    ripple=tex('T_Estuary_N',uv,274)
    mix=tex('T_Estuary_M',uv,719)
    loops="""
float2 p=float2(At.xy)*.01;
float2 cell=floor(p*.561);
float2 key=frac(cell*float2(.15611,.17923));
float s=frac((key.x+.524)*(key.y+.132)*463.77);
float2 target=.15+.7*float2(s,frac(17.6*s));
float2 d=(frac(p*.561)-target)/.561;
float r=length(d);
float u=frac(.087*Age+s)*11.49;
float burst=smoothstep(.04,.417,u)*(1.-smoothstep(.51,.573,u));
float radius=.042*(.57+.48*s)*burst;
float amp=.83*burst*(1.-smoothstep(radius,radius+.002,r));
float t=saturate((u-.51)*.81);
float pulse=.371*t;
float wave=(1.-smoothstep(.0,.049,abs(r-pulse)))*(1.-t)*smoothstep(.0,.19,t);
"""
    level='.16' if pool else '.012'
    gradient=custom(loops+"""
float2 v=d/max(r,.0003);
return normalize(float3(float2(Nm.xy)*$LEVEL+
      v*(.69*amp+.137*wave*sin(149.*(r-pulse))),1.));""".replace('$LEVEL',level),
           dict(At=world,Nm=ripple,Age=time),3,-563,315)
    base='float3(.036,.179,.139)' if pool else 'float3(.0018,.0034,.0029)'
    # Channel and retention basin meshes share the ripple normal with
    # the baths. Their lower green component marks natural water, with
    # mud and wind lanes visible most clearly at a shallow angle.
    waterargs=dict(At=world,Waves=mix,Age=time)
    if pool:waterargs['BedTone']=node('VertexColor',-1518,-633)
    cellar="""
if(BedTone.g<.31) {
    float band=sin(.49*p.x+.21*p.y+.093*Age+Waves.r*2.3)+.49*sin(.17*p.y-.23*p.x+.02*Age);
    float q=saturate(.22+.167*band+.311*Waves.g+.229*Waves.b);
    float3 earth=BedTone.rgb*float3(.52,.322,.273);
    float3 water=lerp(earth*float3(1.08,.839,.576),earth*float3(.571,.937,1.17),q);
    return float4(water*(.674+.37*Waves.g)+.013*wave,.098+.081*Waves.g+.109*wave);
}
""" if pool else """
if(distance(p,float2(488.,1848.))<79.) {
    float q=saturate(Waves.r*.64+Waves.g*.32+Waves.b*.22);
    return float4(lerp(float3(.029,.032,.021),float3(.109,.127,.098),q),.105+.292*q);
}
"""
    tint=custom(loops+cellar+"""
float3 base=$BASE*(.722+.651*Waves.g);
float rim=wave*smoothstep(.0,.991,cos(138.*(r-pulse)));
float boil=amp*smoothstep(.5,1.,r/max(.00001,radius));
return float4(base+float3(.13,.187,.169)*(.31*rim+boil),.067+.034*Waves.g+.094*wave);""".replace('$BASE',base),
           waterargs,4,-612,-193)
    send(node('Constant',-572,765,r=.56 if pool else .777),'SPECULAR')
    emit(tint,gradient)

def vapor():
    # Soft rising plumes, generated from crossed sections, fading out at the
    # foot and the upper edge. Green vertex colour carries the time scale.
    start('Vapor')
    props(mat,two_sided=True,blend_mode=u.BlendMode.BLEND_TRANSLUCENT,
          shading_model=enum(u.MaterialShadingModel,'MSMUNLIT'))
    uv=node('TextureCoordinate',-3481,0,coordinate_index=0)
    wp=node('WorldPosition',-3481,241)
    clock=node('Time',-3481,500)
    vc=node('VertexColor',-3481,765)
    dim=node('ScalarParameter',-3481,1017,parameter_name='Night',default_value=.33)
    a=custom(noise+"""
float2 p=float2(TC.xy);
if(tint.b>.64) {
    // Foam advects away from the back of the wheel. The splash
    // sections trace the rise and fall of water thrown off the blades.
    float timer=Age*tint.g;
    float2 pos=float2(At.xy)*.0045;
    float phase=dot(pos,float2(.413,1.571));
    if(tint.b<.89) {
        float2 q=(p-float2(.5,.37))*float2(2.1,1.61);
        float r=length(q);
        float n=fogfn.fb(p*float2(6.,9.)+pos+float2(sin(timer)*.27,-timer*1.27));
        float h=fogfn.fb(6.*p+float2(2.*n,-timer)+pos);
        float s=fogfn.n(p*float2(69.,93.)+float2(n+.47,-timer*8.));
        float lip=smoothstep(.64,.92,.5+.5*sin(34.*r-7.*timer+4.*h));
        float mask=1.-smoothstep(.312,.894,r+.39*(n-.5));
        float froth=smoothstep(.391,.744,n*.66+h*.341+.321*(s-.4));
        float cut=smoothstep(.0,.144,p.y)*(1.-smoothstep(.811,.987,p.y));
        return saturate(tint.r*cut*((.129+1.33*froth)*mask+.321*lip*mask));
    }
    float2 q=float2(p.x,p.y-timer*3.02);
    float puffs=fogfn.fb(q*float2(6.391,3.19)+pos);
    float grit=fogfn.n(q*float2(86.,51.)+pos);
    float width=length(p.x-.5)*2.;
    float spread=1.-smoothstep(.36,1.,width);
    float blade=.49+.48*cos(6.283*q.y*2.+phase);
    float droplets=smoothstep(.478,.895,.41*grit+.62*puffs+.257*blade);
    return saturate(tint.r*spread*droplets*(1.-smoothstep(.69,1.,p.y)));
}
float2 drift=float2(.036,-.19)*Age*tint.g;
float edge=saturate(.5-abs(p.x-.5))*2.;
float z=clamp(p.y,0.,1.);
float2 coord=p*float2(2.09,3.317)+float2(.008,.002)*float2(At.xy)+drift;
float q=fogfn.fb(coord+.37*fogfn.n(coord*1.46+drift));
float cloud=smoothstep(.22,.827,q);
return tint.r*edge*edge*(.233+1.36*cloud)*smoothstep(.0,.121,z)*(1.-smoothstep(.411,.983,z));""",
        dict(TC=uv,At=wp,Age=clock,tint=vc),1,-862,-136)
    col=custom("""
    if(tint.b>.64) return lerp(float3(.824,.961,.922),float3(.032,.049,.061),Night);
    return lerp(float3(.091,.109,.11),float3(.011,.015,.019),Night);
    """,dict(Night=dim,tint=vc),3,-640,251)
    send(col,'EMISSIVE_COLOR')
    send(a,'OPACITY')
    save()

def hanging():
    start('Mooring')
    wp=node('WorldPosition',-3460,236)
    clock=node('Time',-3460,454)
    c=node('VertexColor',-3460,689)
    send(c,'BASE_COLOR')
    offset=custom("""
float t=Age+.074*P.y;
float h=1.-smoothstep(1031.,1127.,P.z);
return float3(5.04*sin(t*1.03)+.34*sin(2.3*t),3.81*cos(.658*t),1.3*sin(t))*h;""",
                  dict(P=wp,Age=clock),3,-631,11)
    send(offset,'WORLD_POSITION_OFFSET')
    send(node('Constant',-343,436,r=.829),'ROUGHNESS')
    save()
tarn(False)
tarn(True)
vapor()
hanging()
lowcloud()
u.log('READY160 confined weather and pools')
