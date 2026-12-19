extends RefCounted
const HOUSES=["knitted_fleece","rough_linen","dirty_carpet","grass_path_3","fine_grained_wood","dark_wood","roof_slates_02","weathered_plank_siding","wood_floor_deck","herringbone_parquet","white_plaster_02","forest_ground_05","forest_ground_06"]
var textures={}
var palette={}
var terrain_y
var horizon
func depth_map(name):
    if not textures.has(name+"_height"):
        var buffer=FileAccess.get_file_as_bytes("res://island/world/"+name+".relief.bin")
        var img=Image.create_from_data(2048,2048,false,Image.FORMAT_R8,buffer.decompress(4194304,FileAccess.COMPRESSION_DEFLATE))
        img.generate_mipmaps()
        textures[name+"_height"]=ImageTexture.create_from_image(img)
    return textures[name+"_height"]
func image(n:String,suffix=""):
    var key=n+suffix
    if textures.has(key):return textures[key]
    var path=""
    if n not in HOUSES:
        var name_={"rock":"rock_face_03","sand":"coast_sand_01","asphalt2":"asphalt_02","walk":"pavement_02","brick":"brick_wall_04","cement":"concrete_wall_007","gravel":"sandy_gravel"}.get(n,n)
        path="res://island/urban/%s/%s_%s_2k.jpg"%[name_,name_,{"_N":"nor_gl","_R":"rough","":"diff"}[suffix]]
    if n in HOUSES:
        var ext={"_N":"nor_gl","_R":"rough","":"col" if n=="fine_grained_wood" else "diff"}[suffix]
        path="res://island/house/%s/%s_%s_2k.jpg"%[n,n,ext]
    var t=load(path) if ResourceLoader.exists(path) else null
    if t:
        if not t.get_image().has_mipmaps():
            var raw=t.get_image()
            if raw.is_compressed():raw.decompress()
            raw.generate_mipmaps(suffix=="_N")
            t=ImageTexture.create_from_image(raw)
    textures[key]=t
    return t

const FINISH={
 "precast":["cement",3.8,"dbeaff",.69,0,.18],
 "porcelain":["white_plaster_02",2.65,"e5f7ff",.48,.08,.14],
 "terracotta":["brick",2.13,"ac7f68",.78,0,.51],
 "sandstone":["cement",2.6,"d6b995",.71,0,.22],
 "mullion":["cement",2.1,"6e7a80",.4,.55,.06],
 "fieldstone":["rock",1.77,"c6b6a6",.92,0,.77],
 "patina":["cement",1.73,"849176",.63,.27,.31],
 "timberpost":["fine_grained_wood",2.92,"966747",.65,0,.41],
 "coveled":["white_plaster_02",.3,"ffe8ae",.44,0,.025],
 "steel":["cement",2.8,"cdd4d6",.38,.54,.082],
 "cobalt":["cement",2.9,"174d93",.34,.14,.082],
 "ashlar":["cement",2.65,"f2e9d5",.79,0,.38],
 "teak":["fine_grained_wood",2.16,"b38a69",.54,0,.3],
 "lime":["white_plaster_02",2.58,"ddcbb1",.91,0,.18],
 "velvet":["knitted_fleece",.56,"5a4534",.85,0,.36],
 "coach":["cement",2.1,"f5f6f8",.26,.37,.032],
 "rubber":["asphalt2",1.9,"3d3934",.89,0,.093],
 "paint":["white_plaster_02",1.9,"eee9d0",.74,0,.32],
 "boards":["wood_floor_deck",2.5,"969491",.73,0,.4],
 "silk":["rough_linen",.52,"ecc492",.74,0,.2],
 "opal":["white_plaster_02",.71,"ffeaca",.45,0,.05],
 "neon":["white_plaster_02",.23,"ff230b",.4,0,.04],
 "stop":["white_plaster_02",.27,"fd3d07",.35,0,.03],
 "go":["white_plaster_02",.23,"53df89",.35,0,.03],
 "awning":["rough_linen",.66,"27433f",.8,0,.24],
 "wine":["rough_linen",.68,"7c3021",.83,0,.27],
 "runner":["knitted_fleece",.68,"586e67",.98,0,.59],
 "hem":["knitted_fleece",.68,"ac9574",.96,0,.41],
 "linen":["rough_linen",.68,"baa582",.96,0,.31],
 "rug":["dirty_carpet",2.4,"beac91",.93,0,.32],
 "earth":["forest_ground_06",1.3,"816e54",.92,0,.87],
 "partition":["white_plaster_02",2.65,"817461",.89,0,.23],
 "label0":["white_plaster_02",.42,"cdbf96",.82,0,.08],
 "label1":["white_plaster_02",.41,"886948",.86,0,.08],
 "label2":["white_plaster_02",.41,"7d3528",.85,0,.08],
 "green":["white_plaster_02",.81,"203629",.22,0,.032],
 "amber":["white_plaster_02",.76,"733c11",.21,0,.032],
 "claret":["white_plaster_02",.81,"3a1812",.17,0,.03],
 "brick":["brick",3.,"bba397",.8,0,.84],
 "stone":["cement",2.25,"cabfb0",.78,0,.34],
 "siding":["weathered_plank_siding",2.45,"ab9883",.76,0,.65],
 "ceiling":["wood_floor_deck",2.65,"867d6d",.77,0,.48],
 "parquet":["herringbone_parquet",2.5,"ad9f8d",.59,0,.46],
 "oak":["dark_wood",1.76,"ead6bc",.47,0,.41],
 "wood":["fine_grained_wood",1.51,"bb8260",.39,0,.31],
 "roof":["roof_slates_02",2.4,"797f85",.69,0,.58],
 "zinc":["cement",2.1,"59646a",.41,.54,.16],
 "oxide":["cement",2.1,"ad5037",.43,.32,.12],
 "bronze":["cement",1.37,"584c3d",.38,.62,.11],
 "brass":["cement",1.55,"ffce81",.26,.8,.09],
 "tar":["asphalt2",4.25,"b4a99c",.68,0,.42],
 "paving":["walk",3.1,"c8bba9",.8,0,.5],
 "stripe":["white_plaster_02",1.5,"ded6c8",.77,0,.24]
}
# Peak-to-valley depth (m), mean sample, surface wear, normal strength.
const WALLS={
    "brick":["brick_wall_006",.041,.804,.93,.84],
    "stone":["concrete_wall_007",.011,.51,.69,.62],
    "ashlar":["concrete_wall_007",.009,.51,.5,.56],
    "fieldstone":["rock_face_03",.032,.51,.9,.82],
    "sandstone":["concrete_wall_007",.012,.51,.73,.61],
    "precast":["concrete_wall_007",.006,.51,.39,.41],
    "siding":["weathered_plank_siding",.019,.53,.71,.68],
    "partition":["white_plaster_02",.003,.5,.24,.3],
    "lime":["white_plaster_02",.008,.5,.62,.54],
    "paint":["white_plaster_02",.004,.5,.32,.36],
    "porcelain":["white_plaster_02",.001,.5,.075,.09],
    "terracotta":["brick_wall_04",.017,.5,.64,.61],
    "zinc":["concrete_wall_007",.0016,.5,.095,.13]
}
var porto_sky
func surface(t):
    if palette.has(t):return palette[t]
    var mat=ShaderMaterial.new()
    palette[t]=mat
    if t=="resin":
        mat.shader=preload("res://island/shaders/basement.gdshader")
        mat.set_shader_parameter("slab",image("cement"))
        mat.set_shader_parameter("relief",image("cement","_N"))
        return mat
    if t=="automotive":
        mat.shader=preload("res://island/shaders/automotive.gdshader")
        return mat
    if t in ["porto_entry","porto_glazing"]:
        mat.shader=preload("res://island/shaders/porto_window.gdshader")
        mat.set_shader_parameter("dust",image("cement","_R"))
        mat.set_shader_parameter("door",t=="porto_entry")
        return mat
    if t.begins_with("porto_"):
        var key=t.trim_prefix("porto_")
        if not porto_sky:
            var data=FileAccess.get_file_as_bytes("res://island/world/porto_sky.bin").decompress(1600*640,FileAccess.COMPRESSION_DEFLATE)
            var atlas=Image.create_from_data(1600,640,false,Image.FORMAT_R8,data)
            atlas.generate_mipmaps()
            porto_sky=ImageTexture.create_from_image(atlas)
        if key=="clay":
            mat.shader=preload("res://island/shaders/porto_clay.gdshader")
            var maps={"clay":"diff","pores":"nor_gl","arm":"arm","profile":"disp"}
            for channel in maps:
                mat.set_shader_parameter(channel,load("res://island/urban/brick_wall_006/brick_wall_006_%s_4k.jpg"%maps[channel]))
            mat.set_shader_parameter("fines",image("cement","_R"))
            mat.set_shader_parameter("sky_access",porto_sky)
            return mat
        mat=surface(key).duplicate()
        palette[t]=mat
        mat.set_shader_parameter("theatre",true)
        mat.set_shader_parameter("visibility_map",porto_sky)
        if key in ["terracotta","sandstone","ashlar"]:
            var clay=key=="terracotta"
            mat.set_shader_parameter("heights",depth_map("brick_wall_04" if clay else "concrete_wall_007"))
            mat.set_shader_parameter("amplitude",.006 if clay else .0014)
            mat.set_shader_parameter("dye",Color("ba9884") if clay else Color("c4af94"))
            mat.set_shader_parameter("finish",Vector4(1.91 if clay else 2.44,.74,0.,.77 if clay else .34))
        if key=="opal":mat.set_shader_parameter("radiance",Vector3(.88,.749,.55))
        if key=="neon":mat.set_shader_parameter("radiance",Vector3(2.7,.284,.059))
        return mat
    if t=="ocean":
        mat.shader=preload("res://island/shaders/curtainwall.gdshader")
        return mat
    if t=="glass" or t=="pane":
        mat.shader=preload("res://island/shaders/window.gdshader")
        mat.set_shader_parameter("terrain_y",terrain_y)
        mat.set_shader_parameter("opaque",t=="pane")
        return mat
    mat.set_shader_parameter("curtain",t=="linen")
    if t=="rug":
        mat.set_shader_parameter("kilim",true)
        mat.set_shader_parameter("medallion",preload("res://island/living/medallion.jpg"))
    if t=="paving":
        var ao=FileAccess.get_file_as_bytes("res://island/world/patio.bin").decompress(262144,FileAccess.COMPRESSION_DEFLATE)
        var patch=Image.create_from_data(512,512,false,Image.FORMAT_R8,ao)
        patch.generate_mipmaps()
        mat.set_shader_parameter("patio",ImageTexture.create_from_image(patch))
        mat.set_shader_parameter("paved",true)
    var spec=FINISH[t]
    var heights={"paving":["pavement_02",.011],"tar":["asphalt_02",.008]}
    if heights.has(t):
        mat.set_shader_parameter("heights",depth_map(heights[t][0]))
        mat.set_shader_parameter("amplitude",heights[t][1]/spec[1])
    mat.set_shader_parameter("masonry",t in ["stone","brick","siding","zinc"])
    mat.set_shader_parameter("terrain_y",terrain_y)
    mat.shader=preload("res://island/shaders/craft.gdshader")
    mat.set_shader_parameter("horizon",horizon)
    mat.set_shader_parameter("reclaimed_floor",t=="boards")
    mat.set_shader_parameter("upright",t=="timberpost")
    var lamps={"coveled":Vector3(2.85,1.77,.62),"neon":Vector3(3.6,.11,.022),"stop":Vector3(2.6,.04,.01),"go":Vector3(.02,1.64,.32),"opal":Vector3(1.08,.87,.57),"silk":Vector3(.77,.45,.19)}
    if lamps.has(t):mat.set_shader_parameter("radiance",lamps[t])
    mat.set_shader_parameter("finish",Vector4(spec[1],spec[3],spec[4],spec[5]))
    mat.set_shader_parameter("dye",Color(spec[2]))
    for channel in 3:
        var tex=image(spec[0],["","_N","_R"][channel])
        if not tex:tex=image("cement","_N" if channel==1 else "")
        mat.set_shader_parameter(["albedo_map","relief","grain"][channel],tex)
    if WALLS.has(t):
        var w=WALLS[t]
        mat.set_shader_parameter("wall_spec",Vector4(w[1],w[2],w[3],w[4]))
        mat.set_shader_parameter("fines",image("cement","_R"))
        mat.set_shader_parameter("amplitude",w[1]/spec[1])
        if t=="brick":
            var channels={"albedo_map":"diff","relief":"nor_gl","grain":"arm","heights":"disp"}
            for k in channels:
                mat.set_shader_parameter(k,load("res://island/urban/brick_wall_006/brick_wall_006_%s_4k.jpg"%channels[k]))
            mat.set_shader_parameter("packed_arm",true)
        else:mat.set_shader_parameter("heights",depth_map(w[0]))
    return mat

var patches=JSON.parse_string(FileAccess.get_file_as_string("res://island/world/contact.json"))
var stream=FileAccess.open("res://island/world/contact.bin",FileAccess.READ)
var current_lot=-1
func receive(p,nearby):
    var best=INF
    var plot=null
    for h in nearby:
        var rel=Vector2(p.x-h[0],p.z-h[2]).rotated(h[5])
        var margin=maxf(absf(rel.x)-h[3]/2.,absf(rel.y)-h[4]/2.)
        if margin<best and margin<5. and p.y>=h[1]-.3 and p.y<h[1]+h[7]:
            best=margin
            plot=h
    var num=int(plot[10]) if plot else -1
    if current_lot==num:return
    current_lot=num
    for finish in ["parquet","rug","boards"]:
        surface(finish).set_shader_parameter("local_ao",num>=0)
    if num<0:return
    var rec=patches[str(num)]
    stream.seek(int(rec[0]))
    var res=int(rec[2])
    var raw=stream.get_buffer(int(rec[1])).decompress(res*res,FileAccess.COMPRESSION_DEFLATE)
    var field=Image.create_from_data(res,res,false,Image.FORMAT_R8,raw)
    field.generate_mipmaps()
    var baked=ImageTexture.create_from_image(field)
    for finish in ["parquet","rug","boards"]:
        var mat=surface(finish)
        mat.set_shader_parameter("contact",baked)
        mat.set_shader_parameter("origin",Vector4(plot[0],plot[2],cos(plot[5]),sin(plot[5])))
        mat.set_shader_parameter("span",rec[3])
