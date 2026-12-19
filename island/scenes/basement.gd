extends Node3D

func mark(message,pos,yaw,px):
    var sign=Label3D.new()
    sign.text=message
    sign.position=pos
    sign.rotation.y=yaw
    sign.font_size=84
    sign.pixel_size=px
    sign.outline_size=0
    sign.modulate=Color(.92,.94,.9)
    sign.shaded=true
    sign.double_sided=false
    sign.visibility_range_end=72.
    add_child(sign)

func _ready():
    for z in [200.,218.]:
        mark("B1    /    LIFTS    →      P   01–20",Vector3(2082,6.937,z-.057),PI,.00271)
        mark("↑    EXIT     /     JADE  AVE.",Vector3(2082,6.937,z+.057),0.,.003)
    for x in [2076.,2088.]:
        for z in [193.,202.,211.,220.,226.]:
            mark("B1",Vector3(x,6.15,z-.237),PI,.00334)
            mark("B1",Vector3(x,6.15,z+.237),0.,.00334)
    mark("B1     /     GRANITE  HOUSE",Vector3(2082.,6.06,227.787),PI,.009)
    for i in 10:
        for side in [-1,1]:
            mark("P %02d"%(i+1+(10 if side==1 else 0)),Vector3(2082+11.79*side,5.99,194.5+i*3.),-side*PI/2,.0046)
    for z in [195,205,215,224]:
        for side in [-1,1]:
            var tube=SpotLight3D.new()
            tube.position=Vector3(2082+side*3.35,7.08,z)
            tube.light_color=Color(.8,.9,1.) if z!=215 else Color(1.,.91,.76)
            tube.light_energy=1.94
            tube.light_specular=.18
            tube.light_size=.58
            tube.spot_range=8.1
            tube.rotation.x=-PI/2
            tube.spot_angle=76.
            tube.spot_angle_attenuation=.43
            tube.shadow_enabled=true
            tube.distance_fade_enabled=true
            tube.distance_fade_begin=36.
            tube.distance_fade_length=7.
            add_child(tube)
    # Downward spill from the strips over the bays. The cone stays below the slab.
    for side in [-1,1]:
        for z in [195.,205.,215.,224.]:
            var wash=SpotLight3D.new()
            wash.position=Vector3(2082+side*7.38,6.86,z)
            wash.rotation.x=-PI/2
            wash.spot_range=7.7
            wash.spot_angle=73.
            wash.spot_angle_attenuation=.4
            wash.light_color=Color(.86,.91,1.)
            wash.light_energy=2.1
            wash.light_specular=.24
            wash.distance_fade_enabled=true
            wash.distance_fade_begin=25.
            wash.distance_fade_length=10.
            add_child(wash)
    # Interior diffuse returns. Restrict their influence to the vehicle layer to
    # prevent light from crossing the concrete roof into the motor court.
    for side in [-1,1]:
        for z in [197.,209.,221.]:
            var bounce=OmniLight3D.new()
            bounce.position=Vector3(2082+side*5.64,6.29,z)
            bounce.omni_range=9.2
            bounce.light_color=Color(.95,.924,.87)
            bounce.light_energy=.82
            bounce.light_specular=.12
            bounce.light_cull_mask=1<<16
            add_child(bounce)
    var probe=ReflectionProbe.new()
    probe.position=Vector3(2082.,5.89,209.)
    probe.size=Vector3(23.85,3.19,37.92)
    # Keep the reflection volume from blacking out indirect light in Compatibility.
    probe.interior=false
    probe.ambient_mode=ReflectionProbe.AMBIENT_COLOR
    probe.ambient_color=Color(.51,.55,.59)
    probe.ambient_color_energy=.58
    probe.box_projection=true
    probe.intensity=.48
    probe.max_distance=26.
    probe.visible=false
    add_child(probe)
    set_meta("probe",probe)

func _process(_delta):
    var eye=get_viewport().get_camera_3d()
    if eye:
        var p=eye.global_position
        get_meta("probe").visible=p.y<7.8 and absf(p.x-2082.)<12. and absf(p.z-209.)<25.
