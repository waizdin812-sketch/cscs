extends RefCounted
# Metres from the cinema facade. All tubes share one transparent draw.
var points=PackedVector3Array()
var tangents=PackedVector3Array()
var across=PackedVector2Array()
var spread=PackedVector2Array()

func tube(path:Array, amber:float, width:float, strength:float):
    for i in range(path.size()-1):
        for j in [0,1,2,2,1,3]:
            var n=i+(j>>1)
            points.append(path[n])
            tangents.append((path[mini(n+1,path.size()-1)]-path[maxi(n-1,0)]).normalized())
            across.append(Vector2(1 if j%2 else -1,amber))
            spread.append(Vector2(width,strength))

func install(plate):
    var rig=Node3D.new()
    rig.position=Vector3(0,-4.51,-2.226)/1.71
    rig.scale=Vector3.ONE/1.71
    plate.add_child(rig)
    for s in [-1.,1.]:
        for r in [.27,.363]:
            var line=[Vector3(0,4.671+r,2.215)]
            for i in 13:
                var a=i*PI/24
                line.append(Vector3(s*(3.95+r*sin(a)),4.671+r*cos(a),2.215))
            var y=3.82+r
            line.append_array([Vector3(s*(3.95+r),4.273,2.215),Vector3(s*4.42,y,2.215),Vector3(s*7.2,y,2.215)])
            tube(line,0,.46,.89)
        for j in 4:
            var y=3.232+.212*j
            tube([Vector3(s*6.18,y,2.18),Vector3(s*7.2,y,2.18)],float(j==1 or j==2),.27,.72)
        for z in [.484,2.518]:
            tube([Vector3(s*.25,5.64,z),Vector3(s*.25,14.27,z)],0,.54,1.05)
        for y in [5.64,14.27]:
            tube([Vector3(s*.25,y,.484),Vector3(s*.25,y,2.518)],0,.4,.87)
        tube([Vector3(s*.138,5.58,2.596),Vector3(s*.138,14.31,2.596)],1,.32,.72)
        # Wall-facing spill, kept clear of the two faces of the blade.
        for y in [6.8,9.9,13.]:
            var light=SpotLight3D.new()
            light.position=Vector3(s*.54,y,1.48)
            light.rotation.y=-s*.31
            light.spot_range=3.65
            light.spot_angle=68
            light.spot_angle_attenuation=.6
            light.light_color=Color(1,.323,.086)
            light.light_energy=2.55
            light.light_specular=.09
            rig.add_child(light)
    tube([Vector3(-7.24,3.064,2.18),Vector3(7.24,3.064,2.18)],0,.4,1.)
    for j in range(-5,6):
        tube([Vector3(j*1.33,2.987,.292),Vector3(j*1.33,2.987,2.056)],1,.31,.77)
    var arrays=[]
    arrays.resize(Mesh.ARRAY_MAX)
    arrays[Mesh.ARRAY_VERTEX]=points
    arrays[Mesh.ARRAY_NORMAL]=tangents
    arrays[Mesh.ARRAY_TEX_UV]=across
    arrays[Mesh.ARRAY_TEX_UV2]=spread
    var haze=MeshInstance3D.new()
    haze.mesh=ArrayMesh.new()
    haze.mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
    haze.extra_cull_margin=.6
    haze.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
    var mat=ShaderMaterial.new()
    mat.shader=preload("res://island/shaders/tube_halo.gdshader")
    haze.material_override=mat
    rig.add_child(haze)
