extends RefCounted

# Smooth, indexed patches for stitched fabric and curved metal parts.
static func patch(parent: Node3D, columns: int, rows: int, sample: Callable, mat: Material) -> MeshInstance3D:
	var tool:=SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	tool.set_material(mat)
	for j in rows+1:
		for i in columns+1:
			var uv:=Vector2(float(i)/columns,float(j)/rows)
			tool.set_uv(uv)
			tool.add_vertex(sample.call(uv.x,uv.y))
			if i==0 or j==0: continue
			var k:=j*(columns+1)+i
			for index in [k-columns-2,k-columns-1,k-1,k-1,k-columns-1,k]:
				tool.add_index(index)
	tool.generate_normals()
	var node:=MeshInstance3D.new()
	node.mesh=tool.commit()
	parent.add_child(node)
	return node

static func material(tint: Color,metal:=0.0,roughness:=.75) -> StandardMaterial3D:
	var m:=StandardMaterial3D.new()
	m.albedo_color=tint
	m.metallic=metal
	m.roughness=roughness
	m.cull_mode=BaseMaterial3D.CULL_DISABLED
	return m

static func rail(parent: Node3D,a: Vector3,b: Vector3,r: float,m: Material,top:=-1.0) -> MeshInstance3D:
	var mesh:=CylinderMesh.new()
	mesh.top_radius=r if top<0 else top
	mesh.bottom_radius=r
	mesh.radial_segments=32
	mesh.rings=1
	mesh.height=a.distance_to(b)
	mesh.material=m
	var node:=MeshInstance3D.new()
	node.mesh=mesh
	parent.add_child(node)
	node.position=(a+b)*.5
	node.quaternion=Quaternion(Vector3.UP,a.direction_to(b))
	return node

# Project a subdivided cube onto the fillet at each edge, preserving flat panels.
static func rounded(parent: Node3D,pos: Vector3,size: Vector3,radius: float,m: Material) -> MeshInstance3D:
	var half:=size*.5
	var r:=minf(radius,half[half.min_axis_index()]*.99)
	var core:=half-Vector3.ONE*r
	var st:=SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	st.set_material(m)
	var count:=0
	for axis in 3:
		var u:=(axis+1)%3
		var v:=(axis+2)%3
		for side in [-1,1]:
			for j in 6:
				for i in 6:
					var p:=Vector3.ZERO
					p[axis]=half[axis]*side
					p[u]=[-half[u],-core[u]-r*.5,-core[u],core[u],core[u]+r*.5,half[u]][i]
					p[v]=[-half[v],-core[v]-r*.5,-core[v],core[v],core[v]+r*.5,half[v]][j]
					var center:=p.clamp(-core,core)
					var normal:=(p-center).normalized()
					st.set_normal(normal)
					st.set_uv(Vector2(p[u]/size[u],p[v]/size[v]))
					st.add_vertex(center+normal*r)
					if i and j:
						for k in ([7,1,6,6,1,0] if side==1 else [7,6,1,6,0,1]):
							st.add_index(count-k)
					count+=1
	var node:=MeshInstance3D.new()
	node.mesh=st.commit()
	parent.add_child(node)
	node.position=pos
	return node
