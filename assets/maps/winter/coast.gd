extends StaticBody3D
const LIMIT := 618.0

func build(vertices: PackedVector3Array) -> void:
	name = "CoastBoundary"
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	for axis in [0,2]:
		for side in [-1,1]:
			var edge: Array[Vector3] = []
			for v in vertices:
				if absf(v[axis]-side*550)<.05 and not edge.has(v): edge.append(v)
			edge.sort_custom(func(a,b): return a[2-axis]<b[2-axis])
			var previous := PackedVector3Array()
			for i in 23:
				var ring := PackedVector3Array()
				for v in edge:
					var point := v*(1.0+i*4.0/550)
					var t := float(i)*4.0
					var angle := atan2(v.z,v.x)
					var crag := smoothstep(-.38,.44,sin(angle*6.0+.4)+.37*cos(angle*11.0))
					var variation := sin(angle*25.)*3.+cos(angle*53.)*2.+sin(angle*133.)*1.6
					var rim := 37.+variation+sin(angle*12.)*7.
					var rise := crag*(26.+variation+7.*cos(angle*9.))
					var slope := smoothstep(0.,1.,t/58.)
					var drop := smoothstep(rim,rim+10.+5.*sin(angle*7.),t)
					var y := lerpf(v.y,-.8,slope)
					y = lerpf(y,lerpf(v.y+rise*smoothstep(0.,rim,t),-.85,drop),crag)
					y += (.45*sin(angle*140.+t*.21)+.34*sin(angle*78.))*sin(minf(t/65.,1.)*PI)
					point.y = y
					ring.append(point)
				if i>0:
					for j in range(1,ring.size()):
						for vertex in [previous[j-1],ring[j-1],ring[j],previous[j-1],ring[j],previous[j]]:
							tool.add_vertex(vertex)
				previous = ring
	var mesh := tool.commit()
	var coast := MeshInstance3D.new()
	coast.mesh = mesh
	var stone := ShaderMaterial.new()
	stone.shader = Shader.new()
	stone.shader.code = """
shader_type spatial;
render_mode cull_disabled;
uniform sampler2D rocks:source_color,repeat_enable,filter_linear_mipmap;
varying vec3 p;
void vertex(){p=VERTEX;}
void fragment(){
	vec3 n=normalize(cross(dFdx(p),dFdy(p)));
	vec3 w=pow(abs(n),vec3(4.));
	w/=max(dot(w,vec3(1.)),.001);
	vec3 r=texture(rocks,p.yz*.13).rgb*w.x+texture(rocks,p.xz*.13).rgb*w.y+texture(rocks,p.xy*.13).rgb*w.z;
	float snow=smoothstep(.58,.94,abs(n.y))*smoothstep(.15,3.,p.y+r.g*2.);
	ALBEDO=mix(r*vec3(.58,.63,.71),vec3(.71,.8,.93)+r*.22,snow);
	NORMAL=normalize(cross(dFdx(VERTEX),dFdy(VERTEX)));
	ROUGHNESS=.9;
}"""
	stone.set_shader_parameter("rocks",preload("res://assets/maps/winter/district/Rocks025.res"))
	coast.material_override = stone
	add_child(coast)
	var collision := CollisionShape3D.new()
	var terrain := mesh.create_trimesh_shape()
	terrain.backface_collision = true
	collision.shape = terrain
	add_child(collision)
	var sea := ShaderMaterial.new()
	sea.shader = Shader.new()
	sea.shader.code = """
shader_type spatial;
varying vec3 p;
void vertex(){p=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;}
void fragment(){
	float d=max(abs(p.x),abs(p.z))-550.;
	if(d<-.01) discard;
	float s=sin(p.z*.97+TIME*1.3+sin(p.x*1.8))+cos(p.x*.8+p.z*1.3-TIME);
	float c=sin(p.x*4.+p.z*5.+TIME);
	NORMAL=normalize(mat3(VIEW_MATRIX)*vec3(.06*s,1.,.08*c));
	ALBEDO=mix(vec3(.045,.34,.38),vec3(.012,.07,.14),smoothstep(47.,160.,d))+.035*s;
	ALBEDO+=.52*(1.-smoothstep(0.,4.,abs(d-52.+s*2.+c)));
	ROUGHNESS=.24;
}"""
	var ocean := MeshInstance3D.new()
	var plane := PlaneMesh.new()
	plane.size = Vector2.ONE*4600
	ocean.mesh = plane
	ocean.position.y = -.14
	ocean.material_override = sea
	ocean.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(ocean)
	for axis in [0,2]:
		for side in [-1,1]:
			var wall := CollisionShape3D.new()
			var shape := BoxShape3D.new()
			var size := Vector3(1250,600,1250)
			size[axis] = 6
			shape.size = size
			wall.shape = shape
			wall.position[axis] = side*(LIMIT+3)
			wall.position.y = 100
			add_child(wall)
