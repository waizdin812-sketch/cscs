extends RefCounted

var catalog: Dictionary
var role_id: String
var team: String
var faction: String
var cash := 800
var hp := 100
var armor := 0
var slots := {}
var clips := {}
var reserve := {}
var active := ""
var action_time := 0.0
var reloading := false
var zoom_level := 0
var infected := false
var burst := false
var burst_left := 0
var suppressed := false
var losses := 0

func _init(definitions: Dictionary, id: String) -> void:
	catalog = definitions
	role_id = id
	team = catalog.roles[id].team

func spawn(keep_gear: bool) -> void:
	hp = 100
	faction = team
	infected = false
	cancel_action()
	if not keep_gear:
		armor = 0
		slots.clear()
		clips.clear()
		reserve.clear()
		active = ""
		give("knife")
		give("usp" if team == "CT" else "glock18")

func definition() -> Dictionary:
	return catalog.weapons[active]

func give(id: String, magazine := -1) -> String:
	var item: Dictionary = catalog.weapons[id]
	var previous: String = slots.get(item.slot, "")
	slots[item.slot] = id
	if previous != "":
		clips.erase(previous)
	clips[id] = int(item.clip) if magazine < 0 else magazine
	var key := ammo_type(id)
	if not reserve.has(key):
		reserve[key] = int(item.reserve)
	equip(id)
	return previous

func ammo_type(id: String) -> String:
	var item: Dictionary = catalog.weapons[id]
	return str(item.get("ammo_type", id))

func equip(id: String) -> void:
	if not id in slots.values():
		return
	active = id
	cancel_action()

func cancel_action() -> void:
	reloading = false
	action_time = 0
	zoom_level = 0
	burst_left = 0
	burst = false
	suppressed = false

func spare() -> int:
	return reserve.get(ammo_type(active), 0)

func start_reload() -> bool:
	var item := definition()
	if hp <= 0 or action_time > 0.001 or int(item.clip) <= clips[active] or spare() <= 0:
		return false
	reloading = true
	zoom_level = 0
	action_time = maxf(0.1, float(item.reload_time))
	return true

func tick(delta: float) -> void:
	action_time = maxf(0, action_time - delta)
	if reloading and action_time <= 0.001:
		var count := mini(int(definition().clip) - int(clips[active]), spare())
		clips[active] += count
		reserve[ammo_type(active)] -= count
		reloading = false

func attack() -> bool:
	if hp <= 0 or reloading or action_time > 0.001:
		return false
	var item := definition()
	if item.slot != "melee":
		if clips[active] <= 0:
			return false
		clips[active] -= 1
	action_time = maxf(0.04, float(item.interval))
	return true

func receive_damage(amount: int) -> bool:
	if hp <= 0:
		return false
	var absorbed := mini(armor, floori(amount * 0.5))
	armor -= absorbed
	hp = maxi(0, hp - amount + absorbed)
	if hp == 0:
		cancel_action()
	return hp == 0

func purchase_error(id: String, allowed: bool) -> String:
	if not allowed or hp <= 0 or infected:
		return "购买时段或购买区不符"
	var item: Dictionary = catalog.weapons[id]
	if item.team != "both" and item.team != team:
		return "仅限另一阵营"
	if slots.get(item.slot) == id:
		return "已装备"
	if cash < int(item.price):
		return "资金不足"
	return ""
