extends RefCounted

const Inventory=preload("res://scripts/survival_inventory.gd")
var studio:=preload("res://scripts/survival_collectible_model.gd").new()
var piles: Array[Dictionary]=[]
var next_check:=0.0

func clear() -> void:
	for pile in piles:
		if is_instance_valid(pile.node): pile.node.queue_free()
	piles.clear()
	studio.baked.clear()
	next_check=0.0

func begin(game,points: Array) -> void:
	clear()
	var candidates:=points.duplicate()
	candidates.shuffle()
	var actors: Array=game.state_by_body.keys()
	for point in candidates:
		if actors.any(func(b):return b.position.distance_squared_to(point)<9): continue
		if piles.any(func(p):return p.node.position.distance_squared_to(point)<4): continue
		place(game,point,Inventory.Collection.draw(randi_range(0,9999)))
		if piles.size()>=40: break

func place(game,point: Vector3,id: String,blocked:=false) -> bool:
	var ray:=PhysicsRayQueryParameters3D.create(point+Vector3.UP*.65,point-Vector3.UP*1.5,1)
	ray.exclude=[game.player.get_rid()]
	var hit: Dictionary=game.get_world_3d().direct_space_state.intersect_ray(ray)
	if hit.is_empty() or hit.normal.y<.8 or not hit.collider is StaticBody3D: return false
	var node:=studio.make(id)
	game.add_child(node)
	node.global_position=hit.position+hit.normal*.005
	node.quaternion=Quaternion(Vector3.UP,hit.normal)*Quaternion(Vector3.UP,randf()*TAU)
	var halo:=MeshInstance3D.new()
	var ring:=TorusMesh.new()
	ring.inner_radius=.21
	ring.outer_radius=.223
	ring.rings=48
	ring.ring_segments=8
	var mat:=StandardMaterial3D.new()
	mat.albedo_color=Color(Inventory.Collection.COLORS[Inventory.Collection.tier(id)])
	mat.roughness=.42
	ring.material=mat
	halo.mesh=ring
	node.add_child(halo)
	halo.position.y=.015
	piles.append({"base":node.position,"node":node,"id":id,"blocked":blocked,"discarded":blocked})
	return true

# Only proximity can reveal a collectible. No entry in the map or AI loot targets.
func tick(game) -> void:
	for i in piles.size():
		var pile:=piles[i]
		if pile.base.distance_squared_to(game.player.position)>6400: continue
		pile.node.position.y=pile.base.y+.28+.04*sin(game.elapsed*1.85+i)
		pile.node.rotation.y=game.elapsed*.74+i
	if piles.is_empty() or game.elapsed<next_check: return
	next_check=game.elapsed+.10
	for body in game.state_by_body:
		var f=game.state_by_body[body]
		if f.hp<=0 or f.extracted or game.survival.story.down.has(body): continue
		if body==game.player and (game.bag_panel.visible or game.menu.visible): continue
		collect(game,body)

func collect(game,body) -> void:
	var f=game.state_by_body[body]
	var origin: Vector3=body.global_position
	for i in range(piles.size()-1,-1,-1):
		var p:=piles[i]
		var point: Vector3=p.node.global_position
		if origin.distance_squared_to(point)>1.44:
			if body==game.player: p.blocked=false
			continue
		if p.blocked and body==game.player: continue
		var ray:=PhysicsRayQueryParameters3D.create(origin+Vector3.UP,point+Vector3.UP*.12,1)
		ray.exclude=[body.get_rid()]
		if not game.get_world_3d().direct_space_state.intersect_ray(ray).is_empty(): continue
		if not game._store_entry(f,{"id":p.id,"clip":0}): return
		game.survival.story.review.add(game,"物资",body,null,"拾获 "+Inventory.Collection.label(p.id))
		if not p.get("discarded",false): f.scavenged+=1
		if body==game.player: game.say("拾获 %s　估价 $%d"%[Inventory.Collection.label(p.id),Inventory.TREASURE[p.id][1]])
		p.node.queue_free()
		piles.remove_at(i)
