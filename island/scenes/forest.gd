extends RefCounted
# Small plants follow the same canopy, roads, building footprints and sea level
# as the terrain. World grid seeds keep a clump fixed across camera changes.
const SPECIES=["fern_02/variant0","fern_02/variant2","fern_02/variant3","weed_plant_02/variant1","pine_sapling_small/variant0","rock_07/rock_07_1k","shrub_01/shrub_01_1k","dry_branches_medium_01/dry_branches_medium_01_1k"]
const COURT={"warMuseum":36.,"terminal":10.,"baths":16.,"clinic":6.,"police":11.}
var plots={}
var assets={}
var pages={}
func index(sites):
    for h in sites:
        var radius=ceili(max(h[3],h[4])/24.)+1
        if COURT.has(h[12]):radius+=ceili(COURT[h[12]]/16.)
        var key=Vector2i(floori(h[0]/16),floori(h[2]/16))
        for i in range(-radius,radius+1):
            for j in range(-radius,radius+1):
                var addr=key+Vector2i(i,j)
                if not plots.has(addr):plots[addr]=[]
                plots[addr].append(h)

func viable(world,pos,addr):
    if absf(pos.x-1910.)<48. and absf(pos.y-78.)<18.:return false
    if absf(pos.x-2540.)<21. and absf(pos.y-2472.)<5.5:return false
    if max(abs(pos.x+60),abs(pos.y-386))<12:return false
    var uv=Vector2i((pos+Vector2.ONE*1024)*.75)
    if uv.x<2 or uv.y<2 or uv.x>3069 or uv.y>3069:return false
    var road=world.tracks.get_pixelv(uv)
    if max(road.r,road.g,road.b,road.a)>.03:return false
    for h in plots.get(addr,[]):
        var u=(pos-Vector2(h[0],h[2])).rotated(h[5])
        if abs(u.x)<h[3]*.5+1.7 and abs(u.y)<h[4]*.5+1.7:return false
        if COURT.has(h[12]) and abs(u.x)<h[3]*.5+1.35 and u.y>=0 and u.y<h[4]*.5+COURT[h[12]]+.4:return false
    return true

func scatter(world,addr):
    var rng=RandomNumberGenerator.new()
    rng.seed=hash(addr)
    var root=Node3D.new()
    var lists={}
    for i in 22:
        var origin=Vector2(addr)*16+Vector2(rng.randf()*16,rng.randf()*16)
        if not viable(world,origin,addr):continue
        var density=world.canopy.get_pixelv(Vector2i((origin+Vector2.ONE*1024)*.5)).r
        if origin.distance_to(Vector2(-60,386))<27:density=maxf(.53,density)
        if rng.randf()>.065+density*.93:continue
        var species=rng.randi_range(0,7)
        for j in (1 if species>=4 else rng.randi_range(2,6)):
            var point=origin+Vector2.from_angle(rng.randf()*TAU)*rng.randf_range(.08,1.54)
            if not viable(world,point,addr):continue
            var y=world.elevation(point.x,point.y)
            if y<1.9:continue
            var incline=absf(world.elevation(point.x+.33,point.y)-y)+absf(world.elevation(point.x,point.y+.33)-y)
            var s=5 if incline>.31 else species
            if j%2==1 and s<3:s=rng.randi_range(0,3)
            var size=rng.randf_range(.52,1.36)*(2.2 if s==5 else 1.)
            if s==4 and i%4!=0:s=0
            if s==6 and i%2==1:s=3
            var turn=Basis(Vector3.UP,rng.randf()*TAU)
            if s==5 or s==7:turn=ground_basis(world,point)*turn
            var tr=Transform3D(turn.scaled(Vector3.ONE*size),Vector3(point.x,y-(.058*size if s==5 else -.006 if s==7 else .019),point.y))
            if not lists.has(s):lists[s]=[]
            lists[s].append(tr)
    # A few shade-tolerant clumps at the cut behind a cabin, away from doors.
    # Each anchor belongs to one 16 m cell even if the foliage crosses a seam.
    var grove=RandomNumberGenerator.new()
    for h in plots.get(addr,[]):
        if h[8] not in ["hill","rural","villa","fish","hotel"]:continue
        grove.seed=int(h[10])*9173+12
        var porch=h[12] in ["hill","rural"] and int(h[6])<=2 and h[3]>=9 and int(h[10])%3==0
        for i in (22 if porch else 6):
            var u=grove.randf_range(-.55,.55)*h[3]
            var v=-h[4]*.5-grove.randf_range(2.45,5.45)
            if i>=3:
                u=(-1 if i==3 else 1)*(h[3]*.5+grove.randf_range(2.41,4.8))
                v=grove.randf_range(-.48,.21)*h[4]
            if i>=6:
                u=(-1 if i%2==0 else 1)*(h[3]*.5+grove.randf_range(2.2,7.8))
                v=grove.randf_range(-.71,.46)*h[4]
            var start=Vector2(h[0],h[2])+Vector2(u,v).rotated(-h[5])
            if Vector2i(floori(start.x/16),floori(start.y/16))!=addr:continue
            var patch=RandomNumberGenerator.new()
            patch.seed=int(h[10])*901+i
            for j in 5:
                var spot=start+Vector2.from_angle(patch.randf()*TAU)*patch.randf_range(0.,1.08)
                var cell=Vector2i(floori(spot.x/16),floori(spot.y/16))
                if not viable(world,spot,cell):continue
                var alt=world.elevation(spot.x,spot.y)
                if alt<1.8 or absf(alt-h[1])>(8. if porch else 3.):continue
                var species=[6 if i%2==0 else 4,5,0,2,3][j]
                var scale_factor=(1.7 if porch and j==0 else 1.)*patch.randf_range(.78,1.39)*[1.51,2.26,1.,.77,.91][j]
                var tr=Transform3D(Basis(Vector3.UP,patch.randf()*TAU).scaled(Vector3.ONE*scale_factor),Vector3(spot.x,alt-(.13 if j<=1 else .028),spot.y))
                if not lists.has(species):lists[species]=[]
                lists[species].append(tr)
    for s in lists:
        if not assets.has(s):
            var plant=load("res://island/house/"+SPECIES[s]+".gltf").instantiate()
            assets[s]=[]
            for leaf in plant.find_children("*","MeshInstance3D",true,false):
                if s==7 and not assets[s].is_empty():continue
                var pose=leaf.transform
                pose.origin=Vector3.ZERO
                assets[s].append([leaf.mesh,pose])
            plant.free()
        for shape in assets[s]:
            var m=MultiMesh.new()
            m.transform_format=MultiMesh.TRANSFORM_3D
            m.mesh=shape[0]
            m.instance_count=lists[s].size()
            for i in m.instance_count:m.set_instance_transform(i,lists[s][i]*shape[1])
            var node=MultiMeshInstance3D.new()
            node.multimesh=m
            root.add_child(node)
    windrows(world,addr,root,rng)
    return root

func update(world,p):
    if timber.is_empty():crowns(world,p)
    var center=Vector2i(floori(p.x/16.),floori(p.z/16.))
    var high=p.y-world.elevation(p.x,p.z)>25.
    for addr in pages.keys():
        if high or (addr-center).length_squared()>8:
            pages[addr].queue_free()
            pages.erase(addr)
    if high:return
    for x in range(-1,2):
        for z in range(-1,2):
            var addr=center+Vector2i(x,z)
            if pages.has(addr):continue
            var root=scatter(world,addr)
            pages[addr]=root
            world.add_child(root)

var timber=[]
var finish=[]
func crowns(world,p):
    if timber.is_empty():
        for i in 2:
            timber.append([load("res://island/architecture/trunk%d.obj"%i),load("res://island/architecture/needles%d.obj"%i)])
        var bark=ShaderMaterial.new()
        bark.shader=preload("res://island/rain/cabin.gdshader")
        bark.set_shader_parameter("surface",7)
        bark.set_shader_parameter("metres",1.55)
        bark.set_shader_parameter("tint",Vector3(.81,.86,.85))
        for k in {"base":"diff","relief":"nor_gl","grain":"rough"}:
            var file={"base":"diff","relief":"nor_gl","grain":"rough"}[k]
            bark.set_shader_parameter(k,load("res://island/house/pine_bark/pine_bark_%s_2k.jpg"%file))
        var leaf=ShaderMaterial.new()
        leaf.shader=preload("res://island/rain/needles.gdshader")
        var maps={"twig":"diff","mask":"alpha","nmap":"nor_gl","rough":"rough"}
        for k in maps:leaf.set_shader_parameter(k,load("res://island/house/pine_sprays/"+maps[k]+".jpg"))
        finish=[bark,leaf]

var profiles={}
func pines(parent,index,buffer,qty,distant):
    if distant and not profiles.has(index):
        var quad=QuadMesh.new()
        quad.size=Vector2(9.5,19)
        var shader=ShaderMaterial.new()
        shader.shader=preload("res://island/shaders/distant.gdshader")
        shader.set_shader_parameter("portrait",load("res://island/world/pine%d0.png"%index))
        shader.set_shader_parameter("overhead",load("res://island/world/pine%d1.png"%index))
        quad.material=shader
        profiles[index]=quad
    for t in (1 if distant else 2):
        var node=MultiMeshInstance3D.new()
        var m=MultiMesh.new()
        m.transform_format=MultiMesh.TRANSFORM_3D
        m.use_colors=true
        m.mesh=profiles[index] if distant else timber[index][t]
        m.instance_count=qty
        m.buffer=buffer
        node.multimesh=m
        if distant:
            node.cast_shadow=0
            node.extra_cull_margin=24
        else:node.material_override=finish[t]
        parent.add_child(node)

func ground_basis(world,p):
    var dx=world.elevation(p.x+.07,p.y)-world.elevation(p.x-.07,p.y)
    var dz=world.elevation(p.x,p.y+.07)-world.elevation(p.x,p.y-.07)
    var up=Vector3(-dx,.14,-dz).normalized()
    return Basis(Quaternion(Vector3.UP,up))

var litter=null
func windrows(world,addr,root,rng):
    var poses=[]
    for windrow in 16:
        var center=Vector2(addr)*16+Vector2(rng.randf()*16,rng.randf()*16)
        if not viable(world,center,addr):continue
        var shade=world.canopy.get_pixelv(Vector2i((center+Vector2.ONE*1024)*.5)).r
        if shade<.08 and center.distance_to(Vector2(-60,386))>30:continue
        var gust=rng.randf()*TAU
        for j in rng.randi_range(12,46):
            var point=center+Vector2(rng.randfn(0,.49),rng.randfn(0,.21)).rotated(gust)
            if not viable(world,point,addr):continue
            var height=world.elevation(point.x,point.y)
            if height<2:continue
            var b=ground_basis(world,point)*Basis(Vector3.UP,rng.randf()*TAU)
            var sc=rng.randf_range(.8,1.42)
            poses.append(Transform3D(b.scaled(Vector3.ONE*sc),Vector3(point.x,height+rng.randf_range(.002,.012),point.y)))
    if poses.is_empty():return
    if not litter:
        litter=ShaderMaterial.new()
        litter.shader=preload("res://island/rain/litter.gdshader")
        litter.set_shader_parameter("forest_floor",true)
        var files={"base":"diff","relief":"nor_gl","grain":"rough"}
        for k in files:litter.set_shader_parameter(k,load("res://island/house/dry_decay_leaves/dry_decay_leaves_%s_2k.jpg"%files[k]))
    var mm=MultiMesh.new()
    mm.transform_format=MultiMesh.TRANSFORM_3D
    mm.use_custom_data=true
    mm.mesh=load("res://island/rain/beech%d.obj"%rng.randi_range(0,5))
    mm.instance_count=poses.size()
    for i in poses.size():
        mm.set_instance_transform(i,poses[i])
        mm.set_instance_custom_data(i,Color(rng.randf(),rng.randf(),rng.randf(),1))
    var node=MultiMeshInstance3D.new()
    node.material_override=litter
    node.multimesh=mm
    node.visibility_range_end=22
    root.add_child(node)
