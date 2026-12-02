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
var alternate := false
var switching := false
const AMMO_BOXES := {"9mm":[30,20],"45acp":[12,25],"357SIG":[13,50],"50AE":[7,40],
	"57mm":[50,50],"buckshot":[8,65],"556Nato":[30,60],"762Nato":[30,80],
	"338Magnum":[10,125],"556NatoBox":[30,60]}
var kit := false
var blind := 0.0
var trigger_held := false
var queued_press := false
var trigger_delay := 0.0

func _init(definitions: Dictionary, id: String) -> void:
	catalog = definitions
	role_id = id
	team = catalog.roles[id].team

func spawn(keep_gear: bool) -> void:
	blind = 0
	hp = 100
	faction = team
	infected = false
	cancel_action()
	if not keep_gear:
		kit = false
		armor = 0
		slots.clear()
		clips.clear()
		reserve.clear()
		active = ""
		give("knife")
		give("usp" if team == "CT" else "glock18")
		reserve[ammo_type(active)] = 24 if team == "CT" else 40
	else:
		slots.erase("objective")
		clips.erase("c4")
		if active == "c4": equip(slots.get("primary",slots.get("secondary","knife")))

func definition() -> Dictionary:
	var data: Dictionary = catalog.weapons[active]
	if alternate and data.has("alternate"):
		var result := data.duplicate(false)
		result.merge(data.alternate,true)
		return result
	return data

func give(id: String, magazine := -1) -> String:
	var previous := store_item(id,magazine)
	equip(id)
	return previous

func store_item(id: String, magazine := -1) -> String:
	var item: Dictionary = catalog.weapons[id]
	var previous: String = slots.get(item.slot, "")
	slots[item.slot] = id
	if previous != "":
		clips.erase(previous)
	clips[id] = int(item.clip) if magazine < 0 else magazine
	var key := ammo_type(id)
	if not reserve.has(key):
		reserve[key] = 0
	if item.has("nst") and magazine < 0:
		reserve[key] = int(item.reserve)
	return previous

func ammo_type(id: String) -> String:
	var item: Dictionary = catalog.weapons[id]
	return str(item.get("ammo_type", id))

func equip(id: String) -> void:
	if not id in slots.values():
		return
	active = id
	cancel_action()
	if id == "m4a1": action_time = 0.81

func cancel_action() -> void:
	reloading = false
	alternate = false
	switching = false
	trigger_held = false
	queued_press = false
	trigger_delay = 0.0
	action_time = 0
	zoom_level = 0
	burst_left = 0
	burst = false
	suppressed = false

func spare() -> int:
	return reserve.get(ammo_type(active), 0)

func ammo_box() -> Array:
	return AMMO_BOXES.get(ammo_type(active),[int(definition().clip),60])

func start_reload() -> bool:
	var item := definition()
	if hp <= 0 or action_time > 0.001 or int(item.clip) <= clips[active] or spare() <= 0:
		return false
	reloading = true
	zoom_level = 0
	action_time = 3.05 if active == "m4a1" else maxf(0.1, float(item.reload_time))
	return true

func tick(delta: float) -> void:
	blind = maxf(0,blind-delta)
	trigger_delay = maxf(0,trigger_delay-delta)
	action_time = maxf(0, action_time - delta)
	if switching and action_time <= 0.001:
		switching = false
		alternate = not alternate
	if reloading and action_time <= 0.001:
		var count := mini(int(definition().clip) - int(clips[active]), spare())
		var shells: bool = definition().special == "shell_reload"
		if shells: count = mini(count,1)
		clips[active] += count
		reserve[ammo_type(active)] -= count
		reloading = shells and clips[active] < int(definition().clip) and spare() > 0
		if reloading: action_time = maxf(0.15,float(definition().reload_time))

# The original client's command and magazine traces differ by approximately
# two 60 Hz steps on a fresh M4 trigger. A short tap still fires once.
func m4_trigger(pressed: bool) -> bool:
	var edge := pressed and not trigger_held
	trigger_held = pressed
	if edge and action_time <= 0.001 and not reloading:
		queued_press = true
		trigger_delay = 0.03
	if queued_press:
		if trigger_delay > 0.001: return false
		queued_press = false
		return true
	return pressed

func attack(secondary := false) -> bool:
	if reloading and definition().special == "shell_reload" and clips[active] > 0:
		cancel_action()
	if hp <= 0 or reloading or action_time > 0.001:
		return false
	var item := definition()
	if item.slot != "melee" and not secondary:
		if clips[active] <= 0:
			return false
		clips[active] -= 1
	action_time = 0.8 if secondary else maxf(0.04, float(item.interval))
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
	if not item.buyable: return "未开放购买"
	if item.team != "both" and item.team != team:
		return "仅限另一阵营"
	if slots.get(item.slot) == id:
		return "已装备"
	if cash < int(item.price):
		return "资金不足"
	return ""
