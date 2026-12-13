extends SceneTree
func _initialize():
	var m=load("res://assets/maps/winter/polder.glb").instantiate()
	var n=m.find_child("SolidTerrain",true,false)
	var v=n.mesh.surface_get_arrays(0)[0]
	print(v.size(),v.slice(0,5))
	FileAccess.open("/tmp/terrain.bin",FileAccess.WRITE).store_buffer(v.to_byte_array())
	m.free()
	quit()
