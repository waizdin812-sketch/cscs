extends SceneTree

const Inventory=preload("res://scripts/survival_inventory.gd")
const Collection=Inventory.Collection

func _initialize(): call_deferred("run")

func run():
	var studio=preload("res://scripts/survival_collectible_model.gd").new()
	var db=preload("res://scripts/survival_homes.gd").new()
	db.path="user://collection_%d.json"%Time.get_ticks_usec()
	var h=db.home("player")
	var red=[]
	var counts=[0,0,0,0,0,0]
	var samples=[0,0,0,0,0,0]
	var prices={}
	var tiles={}
	for roll in 10000: samples[Collection.tier(Collection.draw(roll))]+=1
	assert(samples==Collection.WEIGHTS)
	for id in Collection.ITEMS:
		var tier=Collection.tier(id)
		counts[tier]+=1
		var e={"id":id,"clip":0}
		var price=Inventory.value({},e)
		assert(not prices.has(price) and Inventory.sale({},e)==price/10)
		prices[price]=true
		assert(Inventory.shape({"weapons":{}},id)==Vector2i.ONE)
		var icon=Inventory.icon(id,0)
		assert(icon and not tiles.has(icon.region))
		tiles[icon.region]=true
		var model=studio.make(id)
		var bounds=model.get_aabb()
		assert(bounds.has_volume() and absf(bounds.position.y)<.001 and bounds.size.length()<.4)
		model.free()
		if tier==5: red.append(id)
		h.items.append(e)
	assert(counts==[27,21,19,14,11,8] and prices.size()==100)
	print("CATALOG PASS ",counts," ",samples)
	db.selected.assign([0,4,5])
	assert(not db.move_exhibit("ruby",true))
	db.writable=false
	assert(not db.move_exhibit("diamond",true) and db.home("player").items.size()==100)
	db.writable=true
	for id in red:
		assert(db.move_exhibit(id,true))
		assert(not db.move_exhibit(id,true))
	assert(db.selected==[0,4])
	db.read_save()
	h=db.home("player")
	assert(h.exhibit.size()==8 and h.items.size()==92)
	var room=Node3D.new()
	var interior=preload("res://scripts/survival_interior.gd").new()
	interior.showcase(room,Vector3.ZERO,h.exhibit)
	for id in red:
		assert(room.get_node("Exhibition").has_node(id))
		assert(db.move_exhibit(id,false) and not db.move_exhibit(id,false))
	room.free()
	db.read_save()
	assert(db.home("player").exhibit.is_empty() and db.home("player").items.size()==100)
	DirAccess.remove_absolute(ProjectSettings.globalize_path(db.path))
	print("EXHIBIT PASS")
	quit()
