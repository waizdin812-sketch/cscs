extends Node3D

# All coordinates, including the survey, use +Y up, north -Z, one unit per metre.
const Palette=preload("res://island/scenes/palette.gd")
const LODGE=Vector3(-60,36,386)
const LAND_SHADER=preload("res://island/shaders/island.gdshader")
const OCEAN_SHADER=preload("res://island/shaders/channel.gdshader")
const SKY_SHADER=preload("res://island/shaders/marine_sky.gdshader")
@onready var eye=$Explorer/Aim/Eye
@onready var hero=$Explorer
var db
var bytes:PackedByteArray
var heights:PackedFloat32Array
var tracks:Image
var canopy:Image
var library=Palette.new()
var forest=preload("res://island/scenes/forest.gd").new()
var interiors=preload("res://island/scenes/interiors.gd").new()
var native=preload("res://island/scenes/details.gd").new()
var terrain_mat=ShaderMaterial.new()
var meshes={}
var loaded={}
var pages={}
var pending=[]
var lamp_bins={}
var fixtures=[]
var lamp_levels={}
var daylight=[]
var cabin
var last=Vector3.INF
var survey=false
var layer=0
var count=0
var sky=Sky.new()
var horizon_field:Image

func unpack(record,at=0):
    var start=int(record[at])
    return bytes.slice(start,start+int(record[at+1])).decompress(int(record[at+2]),FileAccess.COMPRESSION_DEFLATE)

func image(key,n,fmt):
    return Image.create_from_data(n,n,false,fmt,unpack(db[key]))

var porto=preload("res://island/scenes/porto.gd").new()
func _ready():
    var view=get_viewport()
    view.msaa_3d=Viewport.MSAA_4X
    view.scaling_3d_scale=1.2
    if RenderingServer.get_current_rendering_method()=="forward_plus":
        view.use_taa=true
        view.use_debanding=true
        preload("res://scripts/forward_effects.gd").apply($Woodland.environment)
        $Sunrise.light_angular_distance=1.3
    db=JSON.parse_string(FileAccess.get_file_as_string("res://island/world/world.json"))
    bytes=FileAccess.get_file_as_bytes("res://island/world/land.bin")
    bytes.append_array(FileAccess.get_file_as_bytes("res://island/world/craft.bin"))
    forest.index(db.sites)
    interiors.index(db.sites)
    native.index(db.sites)
    heights=unpack(db.height).to_float32_array()
    library.terrain_y=ImageTexture.create_from_image(image("height",2049,Image.FORMAT_RF))
    init_world()
    add_child(preload("res://island/scenes/basement.gd").new())
    add_child(porto)
    porto.setup(self)
    for r in db.terrain:
        pages[pages.size()]=[5 if r[0]==1 else 6,Vector3(r[1],0,r[2]),r]
    for r in db.cells:
        pages[pages.size()]=[int(r[0]),Vector3(r[1],r[3],r[2]),r]
    for s in db.boxes:
        var k=s.split(",")
        pages[pages.size()]=[7,Vector3(int(k[0])*32+16,0,int(k[1])*32+16),db.boxes[s]]
    for loc in db.lights:
        var p=Vector3(loc[0],loc[1],loc[2])
        var k=Vector3i((p/6.).floor())
        if not lamp_bins.has(k):lamp_bins[k]=[]
        lamp_bins[k].append(p)
        lamp_levels[p]=p.y-elevation(p.x,p.z)
    for i in 5:
        var light=OmniLight3D.new()
        light.light_color=Color(1,.804,.588)
        light.light_energy=1.72
        light.omni_range=4.4
        light.omni_attenuation=1.23
        light.shadow_enabled=true
        light.light_specular=.055
        light.visible=false
        add_child(light)
        fixtures.append(light)
    for i in 3:
        var scatter=SpotLight3D.new()
        scatter.shadow_enabled=true
        scatter.light_specular=.015
        scatter.spot_range=5.2
        scatter.spot_attenuation=1.41
        scatter.spot_angle=69.
        scatter.spot_angle_attenuation=1.38
        scatter.visible=false
        add_child(scatter)
        daylight.append(scatter)
    for h in db.sites:
        if h[12]=="galleria" or h[12]=="baths":
            var mall=h[12]=="galleria"
            for x in ([-28.63,-19.09,-9.55,9.55,19.09,28.63] if mall else [-15.,-8.,-3.,3.,8.,15.]):
                var lamp=OmniLight3D.new()
                lamp.position=Vector3(h[0]+x,h[1]+3.2,h[2]+h[4]*.5-2.3)
                lamp.light_color=Color(1,.794,.54)
                lamp.light_energy=2.1
                lamp.light_specular=.13
                lamp.omni_range=4.45
                lamp.shadow_enabled=true
                lamp.distance_fade_enabled=true
                lamp.distance_fade_begin=75.
                lamp.distance_fade_shadow=80.
                lamp.distance_fade_length=15.
                add_child(lamp)
        if h[12]!="pub":continue
        var axes=Basis(Vector3.UP,h[5])
        for u in [-5.5,-2.1,1.38]:
            var spot=SpotLight3D.new()
            add_child(spot)
            spot.position=Vector3(h[0],h[1],h[2])+axes*Vector3(u,3.38,-1.67)
            spot.look_at(spot.position+axes*Vector3(0,-1.12,-1.46))
            spot.light_color=Color(1.,.828,.622)
            spot.light_energy=2.05
            spot.shadow_enabled=true
            spot.light_specular=.38
            spot.spot_range=3.15
            spot.spot_angle=59.
            spot.distance_fade_enabled=true
            spot.distance_fade_begin=24.
            spot.distance_fade_length=9.
    $Sunrise.directional_shadow_split_3=.46
    $Lighting.changed.connect(climate)
    climate(true)
    var directory=preload("res://island/scenes/directory.gd").new()
    add_child(directory)
    directory.build(self)
    hero.transfer(0)
    print("TIDEFALL_READY ",db.sites.size()," sites, ",db.meshes.size()," surfaces, ",pages.size()," pages")

func init_world():
    var sm=ShaderMaterial.new()
    sm.shader=SKY_SHADER
    sm.set_shader_parameter("panorama",load("res://island/urban/kloofendal.hdr"))
    sm.set_shader_parameter("forest",load("res://island/house/misty_pines_4k.hdr"))
    sky.sky_material=sm
    sky.radiance_size=Sky.RADIANCE_SIZE_128
    $Lighting.native_sky=sky
    var alt=ImageTexture.create_from_image(image("coast",2049,Image.FORMAT_RGB8))
    tracks=image("road",3072,Image.FORMAT_RGBA8)
    tracks.generate_mipmaps()
    canopy=image("canopy",2049,Image.FORMAT_R8)
    terrain_mat.shader=LAND_SHADER
    var encoded=FileAccess.get_file_as_bytes("res://island/world/horizon.bin")
    var field=Image.create_from_data(2049,2049,false,Image.FORMAT_RGBA8,encoded.decompress(2049*2049*4,FileAccess.COMPRESSION_DEFLATE))
    field.generate_mipmaps()
    horizon_field=field
    library.horizon=ImageTexture.create_from_image(field)
    terrain_mat.set_shader_parameter("horizon",library.horizon)
    terrain_mat.set_shader_parameter("tarmac",library.depth_map("asphalt_02"))
    terrain_mat.set_shader_parameter("slab",library.depth_map("pavement_02"))
    terrain_mat.set_shader_parameter("slab_n",library.image("walk","_N"))
    terrain_mat.set_shader_parameter("outcrop",library.depth_map("rock_face_03"))
    terrain_mat.set_shader_parameter("outcrop_n",library.image("rock","_N"))
    var car_field=FileAccess.get_file_as_bytes("res://island/world/chassis.bin").decompress(4096*4096*4,FileAccess.COMPRESSION_DEFLATE)
    var car_map=Image.create_from_data(4096,4096,false,Image.FORMAT_RGBA8,car_field)
    terrain_mat.set_shader_parameter("chassis_map",ImageTexture.create_from_image(car_map))
    var sun_data=FileAccess.get_file_as_bytes("res://island/world/sun.bin").decompress(4096*4096*4,FileAccess.COMPRESSION_DEFLATE)
    var blocks=Image.create_from_data(4096,4096,false,Image.FORMAT_RGBA8,sun_data)
    blocks.generate_mipmaps()
    terrain_mat.set_shader_parameter("blocks",ImageTexture.create_from_image(blocks))
    terrain_mat.set_shader_parameter("cast_shadows",ImageTexture.create_from_image(image("shadow",2049,Image.FORMAT_R8)))
    terrain_mat.set_shader_parameter("routes",ImageTexture.create_from_image(tracks))
    terrain_mat.set_shader_parameter("altitude",alt)
    terrain_mat.set_shader_parameter("canopy",ImageTexture.create_from_image(canopy))
    var tm={"turf":"grass_path_3","loam":"forest_ground_05","leaves":"forest_ground_06","rock":"rock","beach":"sand","street":"asphalt2","kerb":"walk","grit":"gravel"}
    for k in tm:terrain_mat.set_shader_parameter(k,library.image(tm[k]))
    terrain_mat.set_shader_parameter("street_n",library.image("asphalt2","_N"))
    terrain_mat.set_shader_parameter("loam_n",library.image("forest_ground_05","_N"))
    var sea=MeshInstance3D.new()
    sea.name="Strait"
    var plane=PlaneMesh.new()
    plane.size=Vector2(14500,14500)
    plane.center_offset=Vector3(1024,0,1024)
    plane.subdivide_width=31
    plane.subdivide_depth=31
    sea.mesh=plane
    var water=ShaderMaterial.new()
    water.shader=OCEAN_SHADER
    water.set_shader_parameter("altitude",alt)
    water.set_shader_parameter("ripple",library.image("sand","_N"))
    sea.material_override=water
    sea.cast_shadow=0
    add_child(sea)

var afternoon_depth:Texture2D
func _unhandled_key_input(event):
    if event is InputEventKey and event.pressed and not event.echo and event.keycode==KEY_F4:
        afternoon()

    if event is InputEventKey and event.pressed and not event.echo and event.keycode==KEY_F5:
        dusk()

func dusk():
    $Lighting.apply(true)
    twilight=true
    $Sunrise.light_energy=.17
    var env=$Woodland.environment
    env.background_energy_multiplier=.63
    env.ambient_light_color=Color(.713,.773,.924)
    env.ambient_light_energy=.49
    env.fog_light_color=Color(.29,.39,.57)

func afternoon():
    $Lighting.apply(true)
    late_sun=true
    $Sunrise.rotation=Vector3(-deg_to_rad(32.),-.91,0.)
    $Sunrise.light_color=Color(1.,.905,.789)
    $Sunrise.light_energy=1.38
    $Sunrise.light_specular=.54
    var env=$Woodland.environment
    env.ambient_light_color=Color(.727,.792,.881)
    env.ambient_light_energy=.51
    if not afternoon_depth:
        var data=FileAccess.get_file_as_bytes("res://island/world/afternoon.bin").decompress(4096*4096,FileAccess.COMPRESSION_DEFLATE)
        var depth=Image.create_from_data(4096,4096,false,Image.FORMAT_R8,data)
        depth.generate_mipmaps()
        afternoon_depth=ImageTexture.create_from_image(depth)
    terrain_mat.set_shader_parameter("low_sun",afternoon_depth)
    terrain_mat.set_shader_parameter("afternoon",true)
    porto.last=Vector3.INF

var twilight=false
var late_sun=false
var forest_mix=-1.
var sky_mix=-1.
func climate(morning):
    twilight=false
    late_sun=false
    $Sunrise.rotation.y=-1.84
    terrain_mat.set_shader_parameter("afternoon",false)
    porto.last=Vector3.INF
    terrain_mat.set_shader_parameter("early",morning)
    var env=$Woodland.environment
    env.background_energy_multiplier=1.
    env.sky=sky if morning else $Lighting.studio
    env.fog_density=.00094 if morning else .00028
    env.fog_enabled=true
    env.fog_light_color=Color(.654,.743,.808)
    env.fog_sky_affect=.085
    env.fog_sun_scatter=.16
    if cabin:cabin.get_node("Lighting").apply_lamps(morning)
    last=Vector3.INF

func elevation(x:float,z:float):
    var u=clampf((x+1024.)*.5,0,2047.999)
    var v=clampf((z+1024.)*.5,0,2047.999)
    var k=int(u)+int(v)*2049
    u-=int(u)
    v-=int(v)
    if u+v<1.:return heights[k]*(1-u-v)+heights[k+1]*u+heights[k+2049]*v
    return heights[k+1]*(1-v)+heights[k+2049]*(1-u)+heights[k+2050]*(u+v-1.)

# Godot 4.4 has byte converters for floats and indices only. Reuse the engine's
# type headers to decode the same tightly packed floats without per-vertex loops.
func vectors(data,n,empty):
    var header=var_to_bytes(empty)
    header.encode_u32(4,n)
    header.append_array(data)
    return bytes_to_var(header)

var beds=JSON.parse_string(FileAccess.get_file_as_string("res://island/world/beds.json"))
var bed_file=FileAccess.open("res://island/world/beds.bin",FileAccess.READ)
var bed_cache={}
var bed_nodes={}

func update_beds(p):
    for mi in bed_nodes:
        var info=bed_nodes[mi]
        var bounds:AABB=info[0]
        var delta=p-p.clamp(bounds.position,bounds.end)
        var near=delta.length_squared()<(625. if info[2] else 400.)
        if near==info[2]:continue
        info[2]=near
        var id=info[1]
        var mesh=meshes[id]
        if near:
            mesh=bed_cache[id].get_ref() if bed_cache.has(id) else null
            if not mesh:
                mesh=geometry(beds[str(id)],false,true)
                bed_cache[id]=weakref(mesh)
        mi.multimesh.mesh=mesh

func geometry(r,land=false,bed=false):
    var j=3 if land else 0
    var n=int(r[j])
    var b:PackedByteArray
    if bed:
        bed_file.seek(int(r[1])-bytes.size())
        b=bed_file.get_buffer(int(r[2])).decompress(int(r[3]),FileAccess.COMPRESSION_DEFLATE)
    else:b=unpack(r,j+1)
    var arrays=[]
    arrays.resize(Mesh.ARRAY_MAX)
    arrays[Mesh.ARRAY_VERTEX]=vectors(b.slice(0,n*12),n,PackedVector3Array())
    arrays[Mesh.ARRAY_NORMAL]=vectors(b.slice(n*12,n*24),n,PackedVector3Array())
    if not land:
        arrays[Mesh.ARRAY_TEX_UV]=vectors(b.slice(n*24,n*32),n,PackedVector2Array())
        arrays[Mesh.ARRAY_COLOR]=vectors(b.slice(n*32,n*48),n,PackedColorArray())
    arrays[Mesh.ARRAY_INDEX]=b.slice(n*(24 if land else 48)).to_int32_array()
    # Cut the actual near terrain before both rendering and trimesh collision.
    if land and r[0]==1 and r[1]==2112 and r[2]==192:
        var vs:PackedVector3Array=arrays[Mesh.ARRAY_VERTEX]
        var original:PackedInt32Array=arrays[Mesh.ARRAY_INDEX]
        var filtered=PackedInt32Array()
        for idx in range(0,original.size(),3):
            var c=(vs[original[idx]]+vs[original[idx+1]]+vs[original[idx+2]])/3.
            if c.z>166 and c.z<190 and absf(c.x-2082)<2:continue
            filtered.append_array(original.slice(idx,idx+3))
        for idx in vs.size():
            var pt=vs[idx]
            if pt.z>=166 and pt.z<=190 and absf(pt.x-2082)==2:
                pt.x+=signf(pt.x-2082)
                vs[idx]=pt
        arrays[Mesh.ARRAY_VERTEX]=vs
        arrays[Mesh.ARRAY_INDEX]=filtered
    var mesh=ArrayMesh.new()
    mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
    return mesh

func hotel_skirt():
    # The curved tower's zinc skirt includes a triangle fan across its base.
    # Remove only the bottom fan. Keep the parapet, window posts and top rim.
    if meshes.has("skirt"):return meshes["skirt"]
    var arrays=meshes[483].surface_get_arrays(0)
    var points=arrays[Mesh.ARRAY_VERTEX]
    var indices=arrays[Mesh.ARRAY_INDEX]
    var kept=PackedInt32Array()
    for i in range(0,indices.size(),3):
        var tri=indices.slice(i,i+3)
        if points[tri[0]].y==0. and points[tri[1]].y==0. and points[tri[2]].y==0.:continue
        kept.append_array(tri)
    arrays[Mesh.ARRAY_INDEX]=kept
    var skirt=ArrayMesh.new()
    skirt.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
    meshes["skirt"]=skirt
    return skirt

func scenery(r,distant=false):
    var group=Node3D.new()
    group.set_meta("lighting",$Lighting)
    var b=unpack(r,4)
    var offset=0
    var list=r[7]
    for i in range(0,list.size(),3):
        var id=int(list[i])
        var kind=str(db.materials[int(list[i+1])])
        var num=int(list[i+2])
        # Replaced by walkable slabs with stair openings and door partitions.
        if kind=="ceiling" or (r[0]==3 and (kind=="partition" or id==217)):
            offset+=64*num
            continue
        if kind.begins_with("pine"):
            forest.pines(group,int(kind.right(1)),b.slice(offset,offset+64*num).to_float32_array(),num,distant)
            offset+=64*num
            continue
        if kind.begins_with("@"):
            var records=b.slice(offset,offset+64*num).to_float32_array()
            for ii in num:
                var record=records.slice(ii*16,ii*16+16)
                if not interiors.reserved(Vector3(record[3],record[7],record[11])):
                    native.prop(group,kind,record)
            offset+=64*num
            continue
        if not meshes.has(id):meshes[id]=geometry(db.meshes[id])
        var mm=MultiMesh.new()
        mm.transform_format=MultiMesh.TRANSFORM_3D
        mm.use_colors=true
        mm.mesh=meshes[id]
        mm.instance_count=num
        var transforms=b.slice(offset,offset+64*num).to_float32_array()
        if id==483 and kind=="zinc":
            var hotel=db.sites[1806]
            var base=Vector3(hotel[0],hotel[1]+hotel[7],hotel[2])
            for j in num:
                var k=j*16
                var at=Vector3(transforms[k+3],transforms[k+7],transforms[k+11])
                if at.distance_to(base)>.035:continue
                var shell=MeshInstance3D.new()
                shell.mesh=hotel_skirt()
                shell.material_override=library.surface(kind)
                shell.transform=Transform3D(Basis(Vector3(transforms[k],0,0),Vector3(0,transforms[k+5],0),Vector3(0,0,transforms[k+10])),at)
                group.add_child(shell)
                for component in [0,1,2,4,5,6,8,9,10]:
                    transforms[k+component]=0.
        # A legacy podium roof sits across the opening at the first suspended slab.
        # Match only that elevation and centre, never the skyline roof or nearby lots.
        if id==185 and kind=="roof":
            for j in num:
                var k=j*16
                var origin=Vector3(transforms[k+3],transforms[k+7],transforms[k+11])
                for site in [1693,1807,1810]:
                    var h=db.sites[site-1]
                    if origin.distance_to(Vector3(h[0],h[1]+h[7],h[2]))<.035 and interiors.atrium(h).has_area():
                        for component in [0,1,2,4,5,6,8,9,10]:
                            transforms[k+component]=0.
                        break
        mm.buffer=transforms
        offset+=64*num
        if r[0]==2 and id not in [6,7]:
            for j in num:
                var tr=mm.get_instance_transform(j)
                if interiors.reserved(tr.origin):
                    mm.set_instance_transform(j,Transform3D(tr.basis.scaled(Vector3.ZERO),tr.origin))
        var mi=MultiMeshInstance3D.new()
        if kind=="automotive":
            if db.fleet.has(str(id)):
                var full_id=int(db.fleet[str(id)])
                if not meshes.has(full_id):meshes[full_id]=geometry(db.meshes[full_id])
                var close_cars=MultiMeshInstance3D.new()
                var full=mm.duplicate()
                full.mesh=meshes[full_id]
                close_cars.multimesh=full
                if mm.get_aabb().end.y<7.5:close_cars.layers|=1<<16
                close_cars.material_override=library.surface(kind)
                close_cars.visibility_range_end=38.
                mi.visibility_range_begin=38.
                group.add_child(close_cars)
            else:
                mi.visibility_range_end=415.
        if kind=="porto_clay":
            var coarse_id=int(db.porto_far)
            if not meshes.has(coarse_id):meshes[coarse_id]=geometry(db.meshes[coarse_id])
            var distant_wall=MultiMeshInstance3D.new()
            var proxy=mm.duplicate()
            proxy.mesh=meshes[coarse_id]
            distant_wall.multimesh=proxy
            distant_wall.material_override=library.surface(kind)
            distant_wall.visibility_range_begin=50.
            distant_wall.visibility_range_begin_margin=0.
            mi.visibility_range_end=50.
            mi.visibility_range_end_margin=0.
            group.add_child(distant_wall)
        mi.multimesh=mm
        if kind=="automotive" and mm.get_aabb().end.y<7.5:mi.layers|=1<<16
        mi.material_override=library.surface(kind)
        if kind in ["porto_entry","porto_glazing"]:mi.layers=1<<17
        # Walls and soffits include open, single-surface parts.
        mi.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF if kind in ["glass","glow","porto_entry","porto_glazing"] else GeometryInstance3D.SHADOW_CASTING_SETTING_DOUBLE_SIDED
        group.add_child(mi)
        if beds.has(str(id)) and int(r[0])!=8:
            bed_nodes[mi]=[mm.get_aabb(),id,false]
            mi.tree_exiting.connect(func():bed_nodes.erase(mi))
    return group

func land_tile(r,phys):
    var piece=MeshInstance3D.new()
    piece.mesh=geometry(r,true)
    piece.material_override=terrain_mat
    if phys:
        var shape=piece.mesh.create_trimesh_shape()
        shape.backface_collision=true
        var body=StaticBody3D.new()
        var owner=body.create_shape_owner(body)
        body.shape_owner_add_shape(owner,shape)
        piece.add_child(body)

    return piece

func collision(r):
    var body=StaticBody3D.new()
    var data=unpack(r).to_float32_array()
    for i in range(0,data.size(),9):
        var pos=Vector3(data[i],data[i+1],data[i+2])
        var size=Vector3(data[i+3],data[i+4],data[i+5])
        if size.min_axis_index()>=0 and (size.x<=0 or size.y<=0 or size.z<=0):continue
        if size.y<2. and maxf(size.x,size.z)<3. and interiors.reserved(pos):continue
        var b=BoxShape3D.new()
        var pitch=atan2(data[i+8],size.z)
        size.z=sqrt(size.z*size.z+data[i+8]*data[i+8])
        b.size=size
        var owner=body.create_shape_owner(body)
        body.shape_owner_set_transform(owner,Transform3D(Basis(Vector3.UP,atan2(data[i+7],data[i+6]))*Basis(Vector3.RIGHT,-pitch),pos))
        body.shape_owner_add_shape(owner,b)
    return body

func lodge_walls():
    var file=FileAccess.open("res://island/world/lodge_beds.bin",FileAccess.READ)
    var parts=JSON.parse_string(FileAccess.get_file_as_string("res://island/world/lodge_beds.json"))
    for key in parts:
        var r=parts[key]
        var n=int(r[0])
        file.seek(int(r[1]))
        var b=file.get_buffer(int(r[2])).decompress(int(r[3]),FileAccess.COMPRESSION_DEFLATE)
        var arrays=[]
        arrays.resize(Mesh.ARRAY_MAX)
        arrays[Mesh.ARRAY_VERTEX]=vectors(b.slice(0,n*12),n,PackedVector3Array())
        arrays[Mesh.ARRAY_NORMAL]=vectors(b.slice(n*12,n*24),n,PackedVector3Array())
        arrays[Mesh.ARRAY_TEX_UV]=vectors(b.slice(n*24,n*32),n,PackedVector2Array())
        arrays[Mesh.ARRAY_INDEX]=b.slice(n*32).to_int32_array()
        var mesh=ArrayMesh.new()
        mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
        mesh.regen_normal_maps()
        cabin.get_node("Structure/"+key).mesh=mesh

func place_lodge():
    cabin=load("res://island/scenes/pine_rain.tscn").instantiate()
    lodge_walls()
    cabin.position=LODGE
    cabin.get_node("Walker").free()
    # The original still has a raised horizon. Join the walkable apron to
    # surveyed island terrain, then derive its physics from the same triangles.
    var apron=cabin.get_node("Structure/Clearing")
    var arrays=apron.mesh.surface_get_arrays(0)
    var v=arrays[Mesh.ARRAY_VERTEX]
    for i in v.size():
        var pt=v[i]
        var radius=maxf(absf(pt.x),absf(pt.z))
        if radius>10.3:
            var grade=elevation(LODGE.x+pt.x,LODGE.z+pt.z)-LODGE.y
            pt.y=lerpf(pt.y,grade-.13,smoothstep(10.3,14.1,radius))
            v[i]=pt
    arrays[Mesh.ARRAY_VERTEX]=v
    var adjusted=ArrayMesh.new()
    adjusted.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
    apron.mesh=adjusted
    var hit=adjusted.create_trimesh_shape()
    hit.backface_collision=true
    cabin.get_node("Solid/Earth").shape=hit
    cabin.get_node("Woodland").environment=null
    cabin.get_node("Sunrise").visible=false
    cabin.get_node("Lighting").morning=$Lighting.morning
    add_child(cabin)
    interiors.lodge(cabin)
    cabin.get_node("Woodland").environment=null
    cabin.get_node("Lighting").set_process_unhandled_key_input(false)
    eye.current=true

func local_lights(p):
    for l in fixtures:l.visible=false
    if not $Lighting.morning or survey:return
    var candidates=[]
    var center=Vector3i((p/6.).floor())
    for x in range(-1,2):
        for y in range(-1,2):
            for z in range(-1,2):
                for v in lamp_bins.get(center+Vector3i(x,y,z),[]):
                    if v.y>p.y-1.1 and v.y<p.y+3.45 and v.distance_squared_to(p)<105:candidates.append(v)
    candidates.sort_custom(func(a,b):return a.distance_squared_to(p)<b.distance_squared_to(p))
    var used=0
    for pt in candidates:
        var ok=true
        for j in used:
            if fixtures[j].position.distance_to(pt)<1.6:ok=false
        if ok:
            var reading=lamp_levels[pt]<1.7
            var bar=lamp_levels[pt]>3.36
            fixtures[used].omni_range=2.38 if reading else (5.2 if bar else 4.45)
            fixtures[used].light_energy=1.09 if reading else (2.32 if bar else 1.15)
            fixtures[used].light_color=Color(1,.742,.438) if reading else (Color(1,.869,.70) if bar else Color(1,.804,.588))
            fixtures[used].position=pt-Vector3.UP*.17
            fixtures[used].visible=true
            used+=1
            if used==fixtures.size():return

# Approximate diffuse fill over the nearest ground floor only. The first
# two cones start inside opposite window reveals. The third faces upward.
func window_fill(pos,sites):
    for light in daylight:light.hide()
    if survey or not $Lighting.morning:return
    for h in sites:
        if int(h[10])!=library.current_lot:continue
        var axes=Basis(Vector3.UP,h[5])
        var center=Vector3(h[0],h[1],h[2])
        var local=axes.inverse()*(pos-center)
        var W=h[3]*.5
        var D=h[4]*.5
        if abs(local.x)>W+.15 or abs(local.z)>D+.15 or local.y>h[7]:return
        var bays=maxi(1,roundi(D*2./3.24))
        var z=0. if bays%2==1 else -D/bays
        var sun_dir=$Sunrise.global_basis.z
        var outward=axes.x
        var daylight_gain=.17 if twilight else 1.
        var transmitted=0.
        for i in 2:
            var lamp=daylight[i]
            var side=-1. if i==0 else 1.
            var normal=side*outward
            var point=Vector3(side*(W-.39),1.89,z)
            lamp.position=center+axes*point
            lamp.look_at(lamp.position+axes*Vector3(-side,-.39,.07))
            var sample_pos=(lamp.position+normal*3.+Vector3(1024.,0.,1024.))*.5
            var cover=horizon_field.get_pixel(clampi(roundi(sample_pos.x),0,2048),clampi(roundi(sample_pos.z),0,2048))
            var open=1.-.57*cover.r
            var incidence=maxf(0.,normal.dot(sun_dir))*(1.-(cover.a if late_sun else cover.g))
            transmitted+=incidence*open
            lamp.light_color=Color(.79,.89,1.).lerp(Color(.996,.919,.8),.4*incidence)
            lamp.light_energy=(.67+.37*incidence)*open*daylight_gain
            lamp.spot_range=clampf(W+1.9,4.3,7.)
            lamp.visible=true
        var bounce=daylight[2]
        bounce.position=center+axes*Vector3(clampf(outward.dot(sun_dir),-.7,.7)*W*.54,.23,z)
        bounce.look_at(bounce.position+axes*Vector3(.15,1.,-.14))
        bounce.light_color=Color(1.,.819,.65)
        bounce.light_energy=(.11+.26*transmitted)*daylight_gain
        bounce.visible=true
        return

# Match the forest stage near the house. Retain the longer street cascades
# and align the terrain shadow hand-off to the actual cascade range.
func light_zone(p,alt):
    var dist=p.distance_to(LODGE)
    var woods=1.-smoothstep(17.,65.,dist) if $Lighting.morning and not late_sun and not twilight else 0.
    var env=$Woodland.environment
    var haze=.00094 if $Lighting.morning else .00031
    env.fog_density=lerpf(haze,$Lighting.WET.haze,woods)*clampf(100./maxf(100.,alt),.021,1.)
    env.fog_light_color=(Color(.29,.39,.57) if twilight else Color(.604,.704,.795)).lerp($Lighting.WET.haze_color,woods)
    env.fog_sky_affect=lerpf(.085,.03,woods)
    env.fog_sun_scatter=lerpf(.16,.29,woods)
    if is_equal_approx(forest_mix,woods):return
    forest_mix=woods
    # Only refresh the sky cubemap when its blend has changed visibly.
    var blend=snappedf(woods,1./64.)
    if blend!=sky_mix:
        sky_mix=blend
        sky.sky_material.set_shader_parameter("woodland",blend)
    var sun=$Sunrise
    var closeup=woods>.94
    sun.directional_shadow_mode=DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS if closeup else DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS
    sun.directional_shadow_max_distance=lerpf(112.,24.,woods)
    sun.directional_shadow_split_1=.1 if closeup else 6.5/sun.directional_shadow_max_distance
    sun.directional_shadow_split_2=maxf(.18,sun.directional_shadow_split_1+.125)
    sun.directional_shadow_blend_splits=not closeup
    sun.directional_shadow_fade_start=.8 if closeup else .86
    sun.shadow_normal_bias=lerpf(.89,1.55,woods)
    sun.shadow_bias=lerpf(.061,.085,woods)
    terrain_mat.set_shader_parameter("shadow_reach",sun.directional_shadow_max_distance)

func schedule(p:Vector3,now=false):
    # Lighting transitions follow the eye independently of the 4 m page grid.
    if not now and p.distance_squared_to(last)<16:
        if p.distance_squared_to(LODGE)<70.*70.:
            light_zone(p,0.)
        return
    last=p
    var alt=maxf(0.,p.y-elevation(p.x,p.z))
    survey=alt>360.
    if RenderingServer.get_current_rendering_method()=="forward_plus":
        $Woodland.environment.volumetric_fog_enabled=not survey
    light_zone(p,alt)
    $Sunrise.shadow_enabled=not survey
    eye.near=clampf(alt*.0017,.052,2.)
    var ranges=[850.,108.,46.,345.,438.,230.,1350.,62.]
    if survey:ranges=[5000.,0.,0.,5000.,5000.,0.,5000.,0.]
    elif alt>110:ranges=[1280.,85.,39.,590.,630.,245.,1900.,55.]
    if not survey:ranges[3]=166.
    ranges[0]=maxf(ranges[0],1450.)
    ranges[6]=4600.
    ranges.append(1450.)
    ranges[4]=4900. if survey else 1080.
    if survey:
        ranges[3]=0.
        ranges[8]=4800.
    if p.y<7.46 and absf(p.x-2082.)<11.85 and p.z>192. and p.z<228.:
        # Keep the ramp and its approach visible, cull the sky city behind the slab.
        ranges=[150.,90.,0.,120.,130.,200.,0.,62.,0.]
    if p.distance_to(LODGE)<135:
        if not cabin:place_lodge()
    elif cabin:
        cabin.queue_free()
        cabin=null
    local_lights(p)

    forest.update(self,p)
    var nearby=forest.plots.get(Vector2i(floori(p.x/16.),floori(p.z/16.)),[])
    interiors.update(self,p,nearby)
    library.receive(p,nearby)
    window_fill(p,nearby)
    native.lettering(self,p)
    native.bays(self,p)
    pending.clear()
    for id in pages:
        var page=pages[id]
        var k=page[0]
        var pos=page[1]
        var distance=Vector2(pos.x-p.x,pos.z-p.z).length_squared()
        var want=distance<ranges[k]*ranges[k]

        if k==8 and distance<ranges[3]*ranges[3]:want=false
        if k==6 and distance<ranges[5]*ranges[5]:want=false
        if k==4 and loaded.has(id) and loaded[id].get_meta("far")!=(survey or alt>95. or distance>10240.):
            loaded[id].queue_free()
            loaded.erase(id)
        if want:
            if not loaded.has(id):pending.append([distance+(0 if k==7 or k==5 else 1400),id])
        elif loaded.has(id):
            loaded[id].queue_free()
            loaded.erase(id)
    pending.sort_custom(func(a,b):return a[0]>b[0])
    if now:stream(0)
    else:update_beds(p)

func stream(budget):
    var start=Time.get_ticks_usec()
    var added=false
    while not pending.is_empty():
        added=true
        var id=pending.pop_back()[1]
        var page=pages[id]
        var r=page[2]
        var obj
        match page[0]:
            5,6:obj=land_tile(r,page[0]==5)
            7:obj=collision(r)
            4:
                var far_=(survey or last.y-elevation(last.x,last.z)>95. or Vector2(last.x-r[1],last.z-r[2]).length_squared()>10240.)
                obj=scenery(r,far_)
                obj.set_meta("far",far_)
            _:obj=scenery(r)
        add_child(obj)
        loaded[id]=obj
        if budget>0 and Time.get_ticks_usec()-start>budget:break
    if added or budget==0:update_beds(last)

func _process(_dt):
    schedule(eye.global_position)
    stream(4200)
