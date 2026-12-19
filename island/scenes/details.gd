extends RefCounted
var models={}
func prop(group,kind,m):
    var id=kind.substr(1)
    if id=="grand" or id=="cover":
        var source="res://island/urban/CarConcept.glb" if id=="grand" else "res://island/urban/covered_car/covered_car_1k.gltf"
        if not models.has(id):models[id]=load(source)
        var unit=models[id].instantiate()
        group.add_child(unit)
        var extent=AABB()
        var first=true
        for part in unit.find_children("*","MeshInstance3D",true,false):
            # The cell enters the scene tree only after all models are placed.
            var relative=Transform3D.IDENTITY
            var cursor=part
            while cursor!=group:
                if cursor is Node3D:relative=cursor.transform*relative
                cursor=cursor.get_parent()
            var volume=relative*part.get_aabb()
            extent=volume if first else extent.merge(volume)
            first=false
            for i in part.mesh.get_surface_count():
                var finish=part.get_active_material(i)
                if finish is StandardMaterial3D and finish.resource_name.begins_with("Paint"):
                    var coat=finish.duplicate()
                    coat.albedo_color=Color(m[12],m[13],m[14])
                    coat.roughness=.29
                    part.set_surface_override_material(i,coat)
        var centre=extent.get_center()
        centre.y=extent.position.y
        var ratio=4.39/maxf(extent.size.x,extent.size.z)
        var angle=atan2(m[2],m[10])+(PI/2 if extent.size.x>extent.size.z else 0.)
        var axis=Basis(Vector3.UP,angle).scaled(Vector3.ONE*ratio)
        unit.transform=Transform3D(axis,Vector3(m[3],m[7],m[11])-axis*centre)*unit.transform
        return
    if not models.has(id):
        var folder="urban" if id in ["street_lamp_01","outdoor_table_chair_set_01","bar_chair_round_01"] else "house"
        if id=="veranda_sconce":models[id]=preload("res://island/house/industrial_wall_lamp/industrial_wall_lamp_1k.gltf")
        elif id=="guard":models[id]=load("res://island/actor/Walker.glb")
        elif id=="bare":models[id]=load("res://island/house/dining_table/dining_table_1k.gltf")
        elif id=="books":models[id]=preload("res://island/house/book_encyclopedia_set_01/book_encyclopedia_set_01_1k.gltf")
        elif id=="binder_notebook":models[id]=load("res://island/house/binder_notebook/closed.gltf")
        elif id=="sapling":models[id]=load("res://island/house/pine_sapling_small/variant1.gltf")
        else:models[id]=load("res://island/%s/%s/%s_1k.gltf"%[folder,id,id])
    var obj=models[id].instantiate()
    obj.transform=Transform3D(Basis(Vector3.UP,atan2(m[2],m[10])).scaled(Vector3.ONE*m[5]),Vector3(m[3],m[7],m[11]))
    group.add_child(obj)
    if id=="guard":
        var anim=obj.find_child("*AnimationPlayer*",true,false)
        if anim:
            for clip in anim.get_animation_list():
                if clip!="RESET":
                    anim.play(clip)
                    anim.seek(.32,true)
                    anim.pause()
                    break
        var cloth=ShaderMaterial.new()
        cloth.shader=preload("res://island/shaders/runner.gdshader")
        cloth.set_shader_parameter("fabric",load("res://island/house/knitted_fleece/knitted_fleece_diff_2k.jpg"))
        cloth.set_shader_parameter("weave",load("res://island/house/knitted_fleece/knitted_fleece_nor_gl_2k.jpg"))
        for part in obj.find_children("*","MeshInstance3D",true,false):part.material_override=cloth
    if id=="veranda_sconce":
        var glow=OmniLight3D.new()
        glow.position=Vector3(0,0,.225)
        glow.light_color=Color(1,.775,.515)
        glow.light_energy=1.04
        glow.light_specular=.235
        glow.omni_range=3.53
        glow.shadow_enabled=true
        glow.distance_fade_enabled=true
        glow.distance_fade_begin=24.
        glow.distance_fade_length=9.
        glow.distance_fade_shadow=31.
        obj.add_child(glow)
        var mount=group.get_meta("lighting")
        glow.visible=mount.morning
        mount.changed.connect(glow.set_visible)
        for piece in obj.find_children("*","MeshInstance3D",true,false):
            for k in piece.mesh.get_surface_count():
                var original=piece.get_active_material(k)
                if original is StandardMaterial3D and "glass" in original.resource_name:
                    var glass=original.duplicate()
                    glass.emission_enabled=mount.morning
                    glass.emission=Color(1.,.78,.51)
                    glass.emission_energy_multiplier=.84
                    piece.set_surface_override_material(k,glass)
                    glow.visibility_changed.connect(sync_glass.bind(glow,glass))
    if id=="sofa_02":
        upholster(obj,0)
        for i in 2:
            var source=preload("res://island/house/throw_pillows_01/one.gltf") if i==0 else preload("res://island/house/throw_pillows_01/two.gltf")
            var cushion=source.instantiate()
            obj.add_child(cushion)
            cushion.position=Vector3(.365,.404,.057) if i==0 else Vector3(-.152,.404,-.051)
            cushion.rotation=Vector3(0,-.17,0) if i==0 else Vector3(-.12,.12,.23)
            cushion.scale=Vector3.ONE*.762
            upholster(cushion,2+i)
    if id=="modern_wooden_cabinet":upholster(obj,1)
    if id=="GothicBed_01":
        for piece in obj.find_children("*","MeshInstance3D",true,false):
            var bed=piece.get_active_material(0)
            if bed is StandardMaterial3D:
                var surface=bed.duplicate()
                surface.albedo_color=Color(.78,.74,.68)
                surface.metallic_specular=.18
                surface.roughness=.93
                piece.set_surface_override_material(0,surface)
    if id=="bare":
        for part in obj.find_children("*","MeshInstance3D",true,false):
            if "cloth" in part.name:part.hide()
    if id=="modern_ceiling_lamp_01":
        for part in obj.find_children("*","MeshInstance3D",true,false):
            for index in part.mesh.get_surface_count():
                var mat=part.get_active_material(index)
                if not mat is StandardMaterial3D:continue
                if "glass" in mat.resource_name:
                    var shade=ShaderMaterial.new()
                    shade.shader=preload("res://island/living/shade.gdshader")
                    part.set_surface_override_material(index,shade)
                elif "globe" in mat.resource_name:
                    var bulb=mat.duplicate()
                    bulb.emission_enabled=true
                    bulb.emission=Color(1,.79,.51)
                    bulb.emission_energy_multiplier=.86
                    part.set_surface_override_material(index,bulb)
var textiles={}
func upholster(obj,variant):
    for part in obj.find_children("*","MeshInstance3D",true,false):
        var original=part.get_active_material(0)
        if not original is StandardMaterial3D:continue
        var key=str(original.get_instance_id())+"_"+str(variant)
        if not textiles.has(key):
            var fabric=ShaderMaterial.new()
            fabric.shader=preload("res://island/living/upholstery.gdshader")
            fabric.set_shader_parameter("base",original.albedo_texture)
            fabric.set_shader_parameter("normal_tex",original.normal_texture)
            fabric.set_shader_parameter("kind",variant)
            textiles[key]=fabric
        part.set_surface_override_material(0,textiles[key])

var tenants=[]
var plates={}
func index(sites):
    for row in sites:
        if row[10]==23:continue
        if row[12] in ["warMuseum","baths","cafe","market","boutique","pub","grandHotel","galleria","cinema","office","internetCafe","clinic","police","hotel","museum","station","terminal","school","library"] and row[11]:
            var facing=Vector3(sin(row[5]),0,cos(row[5]))
            tenants.append([Vector3(row[0],row[1]+2.49,row[2])+facing*(row[4]*.5+1.166),row])

var sign_font=SystemFont.new()

func _init():
    sign_font.font_names=PackedStringArray(["Arial","Liberation Sans","DejaVu Sans"])

func lettering(world,p):
    for pair in tenants:
        var h=pair[1]
        var id=h[10]
        if pair[0].distance_squared_to(p)>3700.:
            if plates.has(id):
                plates[id].queue_free()
                plates.erase(id)
            continue
        if plates.has(id):continue
        var plate=MeshInstance3D.new()
        var nameplate=TextMesh.new()
        nameplate.font=sign_font
        nameplate.text=str(h[11]).strip_edges().to_upper()
        nameplate.font_size=54
        nameplate.pixel_size=.0063
        nameplate.depth=.021
        var max_width=minf(6.9,h[3]-.94)
        if nameplate.get_aabb().size.x>max_width:nameplate.pixel_size*=max_width/nameplate.get_aabb().size.x
        plate.mesh=nameplate
        var enamel=StandardMaterial3D.new()
        enamel.metallic=.32
        enamel.roughness=.34
        enamel.albedo_color=Color(.94,.85,.64)
        enamel.emission_enabled=h[12]=="cinema"
        enamel.emission=Color(.81,.71,.52)
        enamel.emission_energy_multiplier=.33
        plate.material_override=enamel
        plate.position=pair[0]+Vector3.UP*.14
        var sign={"galleria":[3.86,5.1],"police":[2.98,4.13],"clinic":[2.98,4.13],"warMuseum":[15.43,5.47],"baths":[4.69,6.87],"terminal":[2.95,.37]}
        if sign.has(h[12]):
            var mount=sign[h[12]]
            plate.position=Vector3(h[0],h[1]+mount[0],h[2])+Vector3(sin(h[5]),0,cos(h[5]))*(h[4]*.5+mount[1])
            if h[12] in ["warMuseum","baths","galleria"]:plate.scale=Vector3.ONE*1.65
            if h[12]=="police":
                nameplate.text="P O L I C E    /    "+str(h[11]).to_upper().trim_suffix(" POLICE")
                nameplate.pixel_size=minf(nameplate.pixel_size,.0063*7.24/maxf(7.24,nameplate.get_aabb().size.x))
        if h[12]=="cinema":
            plate.position+=Vector3.UP*1.88+Vector3(sin(h[5]),0,cos(h[5]))*1.06
            preload("res://island/scenes/marquee.gd").new().install(plate)
            enamel.emission_energy_multiplier=1.35
            enamel.emission=Color(1,.65,.19)
            plate.scale=Vector3.ONE*1.71
            for face in [-1,1]:
                var title=Label3D.new()
                title.text="P\nO\nR\nT\nO"
                title.position=Vector3(face*.261,5.46,-.72)/1.71
                title.rotation.y=face*PI/2
                title.font_size=160
                title.pixel_size=.0055
                title.outline_size=0
                title.modulate=Color(1,.73,.28)
                plate.add_child(title)
            for i in 2:
                var listings=Label3D.new()
                listings.text="1     THE PINES    /    16.30     20.45" if i==0 else "2     INLAND       /    14.15     19.00"
                listings.font_size=64
                listings.pixel_size=.00287
                listings.outline_size=0
                listings.position=Vector3(0,-.72-i*.442,.012)/1.71
                listings.modulate=Color(.086,.062,.031)
                plate.add_child(listings)
            for x in [-5.,0.,5.,-2.65,2.65]:
                var glow=OmniLight3D.new()
                glow.position=Vector3(x,-1.86,-1.22 if x!=0 else -3.51)/1.71
                glow.light_color=Color(1.,.655,.35)
                glow.omni_range=5.15
                glow.shadow_enabled=true
                glow.light_energy=3.6 if absf(x)!=2.65 else 1.75
                glow.light_specular=.23
                plate.add_child(glow)
            for j in [-1,1,-3,3,-3.62,3.62,-4.24,4.24]:
                var board=Node3D.new()
                board.position=Vector3(j*3.13,-4.51,-1.925)/1.71
                board.scale=Vector3.ONE/1.71
                plate.add_child(board)
                var print_frame=MeshInstance3D.new()
                var card=QuadMesh.new()
                card.size=Vector2(1.05,.595)
                print_frame.mesh=card
                print_frame.position.y=1.62
                var poster=StandardMaterial3D.new()
                poster.albedo_texture=preload("res://island/house/prints/porch.png") if j<0 else preload("res://island/house/prints/portrait.png")
                poster.emission_enabled=true
                poster.emission_texture=poster.albedo_texture
                poster.emission=Color(.83,.79,.7)
                poster.emission_energy_multiplier=.51
                poster.albedo_color=Color(.62,.63,.66)
                poster.roughness=.48
                print_frame.material_override=poster
                board.add_child(print_frame)
                var lines=["S C R E E N   0 1","THE PINES","16.30   /   20.45"] if j<0 else ["S C R E E N   0 2","INLAND","14.15   /   19.00"]
                for k in range(3):
                    var label=Label3D.new()
                    label.text=lines[k]
                    label.position=Vector3(0,[2.24,1.084,.67][k],.004)
                    label.font_size=56
                    label.pixel_size=.00335 if k==1 else .00192
                    label.outline_size=0
                    label.modulate=Color(.95,.81,.58)
                    board.add_child(label)
        plate.rotation.y=h[5]
        plates[id]=plate
        world.add_child(plate)

# Surveyed parallel parking bays, away from crossings, at the Exchange.
var motor=null
func bays(world,p):
    if p.distance_squared_to(Vector3(0,5,53))>10600:
        if motor:
            motor.queue_free()
            motor=null
        return
    if motor:return
    motor=Node3D.new()
    world.add_child(motor)
    var car=load("res://island/urban/CarConcept.glb")
    for pt in [Vector2(4.39,55),Vector2(-4.31,14)]:
        var vehicle=car.instantiate()
        motor.add_child(vehicle)
        var bounds=AABB()
        var first=true
        for part in vehicle.find_children("*","MeshInstance3D",true,false):
            var extent=part.global_transform*part.get_aabb()
            bounds=extent if first else bounds.merge(extent)
            first=false
            for i in part.mesh.get_surface_count():
                var finish=part.get_active_material(i)
                if not finish is StandardMaterial3D:continue
                if finish.resource_name.begins_with("Paint"):
                    var coat=finish.duplicate()
                    coat.albedo_color=Color(.32,.34,.35) if pt.x>0 else Color(.45,.11,.07)
                    coat.roughness=.32
                    part.set_surface_override_material(i,coat)
        var y=world.elevation(pt.x,pt.y)
        var dz=(world.elevation(pt.x,pt.y+1.4)-world.elevation(pt.x,pt.y-1.4))/2.8
        var dx=(world.elevation(pt.x+1,pt.y)-world.elevation(pt.x-1,pt.y))*.5
        var axis=Basis(Vector3.BACK,atan(dx))*Basis(Vector3.RIGHT,-atan(dz))*Basis(Vector3.UP,PI if pt.x>0 else 0.)
        var feet=bounds.get_center()
        feet.y=bounds.position.y
        var pose=Transform3D(axis,Vector3(pt.x,y-.022,pt.y)-axis*feet)
        vehicle.transform=pose*vehicle.transform
        var hit=StaticBody3D.new()
        var shape=BoxShape3D.new()
        shape.size=Vector3(1.91,1.42,4.13)
        hit.shape_owner_add_shape(hit.create_shape_owner(hit),shape)
        hit.transform=Transform3D(axis,Vector3(pt.x,y+.74,pt.y))
        motor.add_child(hit)


func sync_glass(glow,glass):
    glass.emission_enabled=glow.visible
