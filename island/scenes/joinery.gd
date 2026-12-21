extends RefCounted

# Floor-local drawing batches. A sweep of a handrail uses the same mesh as a
# door pull. Only the two moving leaves need independent transforms.
const TIMBER=0
const LOFT=1
const MODERN=2
const GRAND=3
const PLASTER="white_plaster_02"
const FLOOR="herringbone_parquet"
const TRIM="dark_wood"
const OAK="fine_grained_wood"
const BRASS="brass"
const IRON="iron"
const GLASS="glass"
const CARPET="dirty_carpet"
const LINEN="rough_linen"
const STONE="concrete_wall_007"
const BRICK="brick_wall_04"
const LIGHT="light"
var style=TIMBER
var accent=Color.WHITE
var batches={}
var materials={}
var shapes={}
var body:StaticBody3D

func scheme(h):
    if h[12] in ["hotel","grandHotel","manor","museum","cinema","temple","baths","hall","warMuseum"]:return GRAND
    if h[12] in ["office","mall","galleria","terminal","clinic","police","university","school","station","internetCafe"]:return MODERN
    if h[12] in ["cafe","pub","market","shopHouse","boutique","warehouse","community"]:return LOFT
    if h[8] in ["city","flats","villa"]:return [TIMBER,MODERN,LOFT][int(h[10])%3]
    return TIMBER

func _init():
    shapes.block=BoxMesh.new()
    var cylinder=CylinderMesh.new()
    cylinder.radial_segments=12
    cylinder.height=1.
    shapes.round=cylinder
    # Turned spindle, including the two moulded collars and tapered shaft.
    var profile=[.38,.48,.48,.30,.27,.47,.48,.29,.18,.14,.23,.39,.45,.34,.28,.48,.48,.38]
    var stops=[0.,.02,.065,.08,.16,.17,.20,.22,.32,.64,.70,.74,.79,.82,.89,.91,.98,1.]
    var st=SurfaceTool.new()
    st.begin(Mesh.PRIMITIVE_TRIANGLES)
    for i in profile.size()-1:
        for j in 12:
            for corner in [0,1,3,0,3,2]:
                var k=i+(corner>>1)
                var angle=TAU*(j+(corner&1))/12.
                st.add_vertex(Vector3(cos(angle)*profile[k],stops[k]-.5,sin(angle)*profile[k]))
    st.generate_normals()
    shapes.spindle=st.commit()

func material(kind):
    if materials.has(kind):return materials[kind]
    var m=StandardMaterial3D.new()
    m.vertex_color_use_as_albedo=true
    m.roughness=.7
    match kind:
        "brass","iron":
            m.albedo_color=Color("#e6b969") if kind==BRASS else Color("#292e33")
            m.metallic=.64
            m.roughness=.29
        "glass":
            m.transparency=BaseMaterial3D.TRANSPARENCY_ALPHA
            m.albedo_color=Color(.46,.69,.72,.29)
            m.roughness=.11
        "light":
            m.emission_enabled=true
            m.emission=Color("#ffcb80")
            m.emission_energy_multiplier=2.6
        _:
            var dir="urban" if kind in [BRICK,STONE] else "house"
            var path="res://island/%s/%s/%s_"%[dir,kind,kind]
            m.albedo_texture=load(path+("col" if kind==OAK else "diff")+"_2k.jpg")
            m.normal_enabled=true
            m.normal_texture=load(path+"nor_gl_2k.jpg")
            m.normal_scale=.57
            m.roughness_texture=load(path+"rough_2k.jpg")
            m.uv1_triplanar=true
            m.uv1_world_triplanar=true
            m.uv1_scale=Vector3.ONE*(.38 if kind in [FLOOR,STONE] else (.31 if kind==PLASTER else .72))
            m.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
    materials[kind]=m
    return m

func solid(center,size,axis=Basis.IDENTITY,target=body):
    var shape=BoxShape3D.new()
    shape.size=size
    var owner=target.create_shape_owner(target)
    target.shape_owner_set_transform(owner,Transform3D(axis,center))
    target.shape_owner_add_shape(owner,shape)

func part(center,size,kind,axis=Basis.IDENTITY,tint=Color.WHITE,shape="block"):
    if size.x<=.0001 or size.y<=.0001 or size.z<=.0001:return
    var key=Vector2i(kind.hash(),shape.hash())
    if not batches.has(key):batches[key]=[kind,shape,[]]
    batches[key][2].append([Transform3D(axis.scaled_local(size),center),tint])

func box(center,size,kind,collide=true,axis=Basis.IDENTITY):
    part(center,size,kind,axis)
    if collide and size.x>0 and size.y>0 and size.z>0:solid(center,size,axis)

func rod(a,b,diameter,kind,shape="round"):
    var v=b-a
    var up=v.normalized()
    var right=up.cross(Vector3.BACK if absf(up.z)<.9 else Vector3.RIGHT).normalized()
    part((a+b)*.5,Vector3(diameter,v.length(),diameter),kind,Basis(right,up,right.cross(up)),Color.WHITE,shape)

func flush(parent):
    for batch in batches.values():
        var mm=MultiMesh.new()
        mm.transform_format=MultiMesh.TRANSFORM_3D
        mm.use_colors=true
        mm.mesh=shapes[batch[1]]
        var parts=batch[2]
        mm.instance_count=parts.size()
        for i in parts.size():
            mm.set_instance_transform(i,parts[i][0])
            mm.set_instance_color(i,parts[i][1])
        var node=MultiMeshInstance3D.new()
        node.multimesh=mm
        node.material_override=material(batch[0])
        if batch[0] in [GLASS,LIGHT]:node.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
        parent.add_child(node)
    batches.clear()

func rail(a,b):
    var span=b-a
    var metal=BRASS if style==GRAND else IRON
    var top=Vector3.UP*.94
    var count=ceili(span.length() / [.19,.16,1.12,.21][style])
    for j in count+1:
        var base=a+span*(float(j)/count)
        var end_post=j==0 or j==count
        rod(base-Vector3.UP*.04,base+top,.062 if end_post else [.05,.019,.034,.056][style],metal if style!=TIMBER else TRIM,"spindle" if style in [TIMBER,GRAND] else "round")
        if end_post:
            rod(base,base+Vector3.UP*.09,.084,metal)
            rod(base+top*.91,base+top,.075,BRASS)
    if style==MODERN:
        var across=span.normalized()
        var normal=Vector3(across.z,0,-across.x).normalized()
        var axis=Basis(across,normal.cross(across),normal)
        part((a+b)*.5+top*.5,Vector3(span.length()-.06,.78*axis.y.y,.018),GLASS,axis)
    rod(a+top,b+top,.072,TRIM if style!=MODERN else IRON)
    rod(a+top*.13,b+top*.13,.032,metal)
    if style==GRAND:rod(a+top*.88,b+top*.88,.027,BRASS)

func casing(width,height,glazed):
    var trim=IRON if style in [LOFT,MODERN] else TRIM
    for side in [-1.,1.]:
        part(Vector3(side*(width*.5+.038),height*.5,0),Vector3(.086,height,.205),trim)
        part(Vector3(side*(width*.5+.082),height*.5,0),Vector3(.018,height,.219),BRASS if style==GRAND else trim)
    part(Vector3(0,height+.04,0),Vector3(width+.19,.085,.21),trim)
    part(Vector3(0,.009,0),Vector3(width,.018,.18),BRASS if glazed else TRIM)
    if style in [GRAND,TIMBER]:
        part(Vector3(0,height+.097,0),Vector3(width+.24,.034,.24),trim)
        part(Vector3(0,height+.074,0),Vector3(width+.21,.012,.23),BRASS)

func leaf(w,h,side,glazed):
    var trim=IRON if style in [MODERN,LOFT] and glazed else TRIM
    var stile=minf(.09,w*.15)
    var inner=w-2*stile
    var sill=.38 if glazed else .17
    for s in [-1.,1.]:
        part(Vector3(s*(w-stile)*.5,h*.5,0),Vector3(stile-.002,h,.067),trim)
    part(Vector3(0,sill*.5,0),Vector3(inner,sill,.061),trim)
    part(Vector3(0,h-.058,0),Vector3(inner,.116,.061),trim)
    if glazed:
        part(Vector3(0,(h+sill-.115)*.5,0),Vector3(inner,h-sill-.115,.012),GLASS)
        if style!=MODERN:
            for y in [sill+.47,h-.54]:
                part(Vector3(0,y,0),Vector3(inner,.029,.042),trim)
            if inner>.58:part(Vector3(0,(h+sill-.115)*.5,0),Vector3(.028,h-sill-.115,.042),trim)
        if style==GRAND:
            for i in 16:
                var angle=(i+.5)*PI/16
                part(Vector3(inner*.46*cos(angle),h-.54+.38*sin(angle),0),Vector3(.028,.015+.1*inner,.045),BRASS,Basis(Vector3.BACK,angle))
    else:
        var heights=[.17,.86,1.24,h-.116] if style in [TIMBER,GRAND] else [.17,h-.116]
        for j in heights.size()-1:
            var y=(heights[j]+heights[j+1])*.5
            var span=heights[j+1]-heights[j]
            part(Vector3(0,y,0),Vector3(inner,span,.034),OAK,Basis.IDENTITY,accent)
            for s in [-1.,1.]:
                part(Vector3(0,y+s*(span-.052)*.5,0),Vector3(inner,.052,.063),trim)
                part(Vector3(0,y+s*(span-.122)*.5,0),Vector3(inner,.019,.05),BRASS if style==GRAND else TRIM)
                part(Vector3(s*(inner-.026)*.5,y,0),Vector3(.026,span-.09,.05),trim)
        if style==MODERN:
            for i in 4:
                part(Vector3(-inner*.38+i*.033,h*.5,0),Vector3(.009,h-.35,.038),TRIM)
    for face in [-1.,1.]:
        var grip=Vector3(-side*(w*.5-stile*.55),1.04,0)
        var half=.295 if glazed else .098
        for s in [-1.,1.]:
            var point=grip+Vector3.UP*half*s
            rod(point,point+Vector3.BACK*.086*face,.034,BRASS)
        grip.z=.086*face
        rod(grip-Vector3.UP*(half+.032),grip+Vector3.UP*(half+.032),.027,BRASS)
        part(Vector3(0,.078,face*.033),Vector3(inner,.093,.009),BRASS if glazed else TRIM)
