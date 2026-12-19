extends Node3D

func _ready():
    furnish()
    $Lighting.changed.connect(_set_lights)
    _set_lights($Lighting.morning)

func _set_lights(active: bool):
    indoor(active)
    for path in ["lime","sage","parquet"]:
        $Structure.get_node(path).material_override.set_shader_parameter("sunlit",active)
    $Lights/Welcome0.visible = active
    $Lights/Welcome1.visible = active
    $Structure/glass.material_override.set_shader_parameter("studio", not active)
    for s in [$Veranda/Sconce0, $Veranda/Sconce1]:
        s.get_child(0).get_surface_override_material(0).emission_enabled = active

func plant(active: bool):
    $Veranda/PorchPlant.visible = active
    $Solid/Body132.set_deferred("disabled",not active)
    $Structure/deck.material_override.set_shader_parameter("pot_present",active)

func _unhandled_key_input(event: InputEvent):
    if event is InputEventKey and event.pressed and not event.echo and event.keycode == KEY_F3:
        indoor(not $Lights/HobLight.visible)
    if event is InputEventKey and event.pressed and not event.echo and event.keycode == KEY_P:
        plant(not $Veranda/PorchPlant.visible)

var shade = ShaderMaterial.new()
var local_glass: StandardMaterial3D

func indoor(active: bool):
    for lamp in $Lights.get_children():
        if not lamp.name.begins_with("Welcome"):
            lamp.visible = active
    shade.set_shader_parameter("lit",active)
    local_glass.emission_enabled = active

func furnish():
    for mesh in $Garden.find_children("*","MeshInstance3D",true,false):
        mesh.layers |= 4
    $Structure/Clearing.layers = 5
    for path in ["lime","sage","parquet"]:
        var surface = $Structure.get_node(path).material_override
        surface.set_shader_parameter("ground_pass",preload("res://island/living/ground.png"))
        surface.set_shader_parameter("west_pass",preload("res://island/living/west.png"))
        surface.set_shader_parameter("north_pass",preload("res://island/living/north.png"))
    $Living/kilim.material_override.set_shader_parameter("ground_pass",preload("res://island/living/ground.png"))
    for group in [$SittingRoom,$Living,$Kitchen,$Bedroom,$Structure]:
        for piece in group.find_children("*","MeshInstance3D",true,false):
            piece.layers |= 2
    for entry in [[$SittingRoom/Leather,0],[$Kitchen/OakBuffet,1],[$SittingRoom/RecordShelf,1],[$Living/Flax,2],[$Living/Indigo,3]]:
        for piece in entry[0].find_children("*","MeshInstance3D",true,false):
            var original = piece.get_active_material(0)
            var fabric = ShaderMaterial.new()
            fabric.shader = preload("res://island/living/upholstery.gdshader")
            fabric.set_shader_parameter("base",original.albedo_texture)
            fabric.set_shader_parameter("normal_tex",original.normal_texture)
            fabric.set_shader_parameter("kind",entry[1])
            piece.set_surface_override_material(0,fabric)
    for item in [$Kitchen/Range,$Living/Stoneware,$Living/WindowPalm,$Living/Landscape,$Living/Fern,$Living/FernHeart,$Living/TableHerb]:
        if item == $Living/Landscape:
            var print_mat = item.get_child(0).get_surface_override_material(0).duplicate()
            print_mat.albedo_color = Color(.54,.426,.292)
            item.get_child(0).set_surface_override_material(0,print_mat)
            var frame = item.get_child(0).get_active_material(1).duplicate()
            frame.albedo_color *= Color(.4,.32,.26)
            item.get_child(0).set_surface_override_material(1,frame)
            continue
        # Balance bright glTF ceramics under the window fill.
        for piece in item.find_children("*","MeshInstance3D",true,false):
            var mat = piece.get_active_material(0).duplicate()
            mat.albedo_color *= Color(.68,.657,.615) if item == $Kitchen/Range else Color(.554,.57,.504)
            piece.set_surface_override_material(0,mat)
    var clay = $Living/SillClay.get_child(3)
    var terracotta = clay.get_active_material(0).duplicate()
    terracotta.albedo_color *= Color(.49,.306,.206)
    clay.set_surface_override_material(0,terracotta)
    shade.shader = preload("res://island/living/shade.gdshader")
    for fixture in [$SittingRoom/ReadingPendant,$Kitchen/SupperPendant,$Bedroom/BedPendant]:
        for piece in fixture.find_children("*","MeshInstance3D",true,false):
            piece.set_surface_override_material(0,shade)
            piece.set_surface_override_material(2,shade)
    local_glass = $Veranda/Sconce0.get_child(0).get_surface_override_material(0).duplicate()
    local_glass.emission_energy_multiplier *= .19
    for fixture in [$Kitchen/Opal,$Bedroom/BedLamp]:
        fixture.get_child(0).set_surface_override_material(0,local_glass)
