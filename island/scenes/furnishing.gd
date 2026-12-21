extends RefCounted

# The room origin is the centre of the far wall. +X points at the corridor.
var models={}
var prints={}
var node:StaticBody3D
var origin:Vector3
var axes:Basis

func prop(id,x,z,yaw=0.,scale_factor=1.,y=0.,footprint=Vector2.ZERO):
    if not models.has(id):
        models[id]=load("res://island/house/%s/%s_1k.gltf"%[id,id])
    var thing=models[id].instantiate()
    var basis=axes*Basis(Vector3.UP,yaw)
    thing.transform=Transform3D(basis.scaled(Vector3.ONE*scale_factor),origin+axes*Vector3(x,y,z))
    node.add_child(thing)
    if footprint!=Vector2.ZERO:
        var shape=BoxShape3D.new()
        shape.size=Vector3(footprint.x,.62,footprint.y)*scale_factor
        var owner=node.create_shape_owner(node)
        node.shape_owner_set_transform(owner,Transform3D(basis,thing.position+Vector3.UP*shape.size.y*.5))
        node.shape_owner_add_shape(owner,shape)
    return thing

func picture(which,x,y,z,yaw,scale_factor):
    if not prints.has(which):
        var photo=StandardMaterial3D.new()
        photo.albedo_texture=load("res://island/house/prints/"+which+".png")
        var cover=StandardMaterial3D.new()
        cover.transparency=BaseMaterial3D.TRANSPARENCY_ALPHA
        cover.albedo_color=Color(.78,.84,.83,.045)
        prints[which]=[photo,cover]
    var frame=prop("hanging_picture_frame_02",x,z,yaw,scale_factor,y)
    var mesh=frame.get_child(0)
    mesh.set_surface_override_material(0,prints[which][0])
    mesh.set_surface_override_material(2,prints[which][1])

func warm_light(at,radius):
    var lamp=OmniLight3D.new()
    lamp.position=origin+axes*at
    lamp.light_color=Color("#ffcf92")
    lamp.light_energy=.68
    lamp.omni_range=radius
    lamp.light_specular=.28
    lamp.distance_fade_enabled=true
    lamp.distance_fade_begin=6.
    lamp.distance_fade_length=4.
    node.add_child(lamp)

func lounge(depth,span,flip):
    prop("sofa_02",.64,0,PI*.5,1.,0.,Vector2(1.78,.76))
    prop("modern_coffee_table_01",1.86,.05,0.,1.,0.,Vector2(.58,1.16))
    prop("tea_set_01",1.86,0,PI*.5,.89,.391)
    prop("potted_plant_02",.56,flip*(span*.5-.47),0.,1.12)
    if span>3.7:
        prop("side_table_01",.61,-flip*1.32)
        prop("potted_plant_04",.61,-flip*1.32,0.,1.,.55)
    if depth>4.95:
        prop("dining_chair_02",2.75,flip*.67,-PI*.63)
        prop("modern_wooden_cabinet",depth-1.82,-flip*(span*.5-.39),0. if flip>0 else PI,.83,0.,Vector2(2.4,.48))
        prop("potted_plant_04",depth-1.33,-flip*(span*.5-.39),0.,1.3,.565)

func dining(span,work):
    prop("dining_table",1.83,0,0.,.86,0.,Vector2(2.22,1.34))
    for side in [-1.,1.]:
        for x in [1.34,2.34]:
            if work and side>0:continue
            prop("dining_chair_02",x,.9*side,PI if side>0 else 0.,.96,0.,Vector2(.42,.48))
    prop("potted_plant_04",1.15,.12,0.,1.,.754)
    if work:
        prop("book_encyclopedia_set_01",1.7,.35,0.,.85,.754)
        prop("drawer_cabinet",.39,-.25,PI*.5,.88,0.,Vector2(1.08,.47))
    else:
        prop("tea_set_01",2.,-.04,0.,1.,.754)
        prop("potted_plant_02",.47,span*.5-.55)

func bedroom(depth,span,flip):
    prop("GothicBed_01",1.24,-.16*flip,PI*.5,1.,0.,Vector2(1.45,2.02))
    prop("side_table_01",.63,1.03*flip)
    prop("alarm_clock_01",.63,1.03*flip,PI*.42,1.,.555)
    if depth>4.:
        prop("drawer_cabinet",depth-1.4,flip*(span*.5-.4),PI if flip>0 else 0.,1.,0.,Vector2(1.1,.48))
        prop("potted_plant_02",depth-2.52,-flip*(span*.5-.56))

func populate(parent):
    node=StaticBody3D.new()
    node.name="Furnishings"
    parent.add_child(node)
    for room in parent.get_meta("rooms"):
        origin=room[0]
        axes=Basis(Vector3.UP,room[1])
        var depth=room[2]
        var span=room[3]
        var flip=room[5]
        match room[4]:
            "salon":
                prop("sofa_02",3.05,0,-PI*.5,.93,0.,Vector2(1.78,.76))
                prop("potted_plant_02",3.06,-1.4*flip,0.,1.48)
                continue
            "green":
                prop("potted_plant_02",0,0,0.,1.64)
                prop("potted_plant_04",.54,.07,0.,1.36)
                continue
            "crockery":
                prop("tea_set_01",1.8,.975,PI*.5,.72,1.056)
                prop("potted_plant_02",1.25,-1.76,0.,1.24)
                continue
            "mantel":
                picture("porch",0,1.971,0,0.,1.74)
                prop("potted_plant_04",.65,.08,0.,.82,1.33)
                prop("book_encyclopedia_set_01",-.61,.077,0.,.66,1.33)
                continue
            "hearth_chair":
                prop("dining_chair_02",2.94,-.89,-PI*.59)
                prop("side_table_01",3.03,.18)
                prop("book_encyclopedia_set_01",3.02,.18,PI*.06,.78,.56)
                warm_light(Vector3(1.34,1.72,.16),3.46)
                continue
            "desk","bar","ticket":
                prop("potted_plant_04",1.8,-.64,0.,.86,1.056)
                prop("book_encyclopedia_set_01",1.77,-.12,0.,.68,1.056)
                if room[4]=="bar":
                    for z in [-.86,0.,.86]:
                        prop("wooden_stool_01",2.63,z,0.,1.,0.,Vector2(.42,.42))
                else:
                    prop("dining_chair_02",1.02,.2,-PI*.5,.9)
                    prop("potted_plant_02",2.08,1.56)
            "exhibit","shelf":
                prop("potted_plant_02",.57,1.32*flip,0.,1.12)
            "archive":
                prop("dining_chair_02",1.52,-.54*flip,PI*.41)
                prop("side_table_01",1.6,.33*flip)
                prop("book_encyclopedia_set_01",1.6,.33*flip,0.,.8,.55)
            "sleep":bedroom(depth,span,flip)
            "work","eat":dining(span,room[4]=="work")
            "lounge":lounge(depth,span,flip)
            "gallery":
                picture("porch",0,1.56,0,0.,1.53)
                for side in [-1.,1.]:
                    prop("industrial_wall_lamp",side*.94,0,0.,.68,1.84)
                    warm_light(Vector3(side*.94,1.79,.23),1.75)
            "console":
                prop("modern_wooden_cabinet",.39,0,PI*.5,.82,0.,Vector2(2.4,.45))
                prop("potted_plant_04",.4,.63,0.,1.2,.56)
                prop("book_encyclopedia_set_01",.4,-.1,PI*.5,.87,.56)
            "plant":prop("potted_plant_02",0,0,0.,1.25)
            "reading":
                prop("dining_chair_02",.59,-.48,PI*.36)
                prop("side_table_01",.56,.32)
                prop("potted_plant_04",.56,.32,0.,1.,.55)
        if room[4] not in ["plant","console","gallery"]:
            if depth>3.6 and room[6]:
                picture("portrait" if flip>0 else "porch",depth*.47,1.56,-span*.5+.072,0.,1.54)
            warm_light(Vector3(depth*.46,minf(2.23,parent.get_meta("height")-.84),0),3.32)
            if room[4]=="bar":continue
            var light_at=origin+axes.x*(depth*.46)
            if parent.has_meta("court") and parent.get_meta("court").has_point(Vector2(light_at.x,light_at.z)):
                continue
            var scale_factor=minf(1.,(parent.get_meta("height")-2.1)/1.15)
            prop("modern_ceiling_lamp_01",depth*.46,0,0.,scale_factor,parent.get_meta("height")-.14-1.17*scale_factor)
