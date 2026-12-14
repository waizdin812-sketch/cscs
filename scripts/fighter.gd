extends RefCounted

var catalog: Dictionary
var role_id: String
var team: String
var faction: String
var cash := 800
var hp := 100
var armor := 0
var helmet := false
var helmet_hp := 0
var kills_pvp:=0
var individual_ammo:=false
var entry_value:=0
var pack_perks:=0
var scavenged := 0
var extracted := false
var night_vision := false
var shield := false
var shield_up := false
var slots := {}
var clips := {}
var reserve := {}
var active := ""
var action_time := 0.0
var reloading := false
var zoom_level := 0
var infected := false
var hero := false
var custom_id := ""
var custom_model := ""
var zombie_class := ""
var bio_level := 1
var evolution := 0
var bio_max_hp := 1000
var bio_deaths := 0
var skill_wait := 0.0
var skill_time := 0.0
var stagger := 0.0
var trapped := 0.0
var evolution_damage := 0
var damage_window := 0.0
var recovery_time := 0.0
var burst := false
var burst_left := 0
var burst_followup := false
var suppressed := false
var losses := 0
var kills := 0
var deaths := 0
var alternate := false
var switching := false
var launcher_rounds := {}
var gas_selected := false
var spun_up := false
var frozen_time := 0.0
var burn_time := 0.0
var burn_tick := 0.0
var burn_source: CharacterBody3D
const AMMO_BOXES := {"9mm":[30,20],"45acp":[12,25],"357SIG":[13,50],"50AE":[7,40],
	"57mm":[50,50],"buckshot":[8,65],"556Nato":[30,60],"762Nato":[30,80],
	"338Magnum":[10,125],"556NatoBox":[30,60]}
var kit := false
var blind := 0.0
var trigger_held := false
var queued_press := false
var trigger_delay := 0.0
var shot_pressure := 0.0

func _init(definitions: Dictionary, id: String) -> void:
	catalog = definitions
	role_id = id
	team = catalog.roles[id].team

func spawn(keep_gear: bool) -> void:
	blind = 0
	frozen_time = 0
	burn_time = 0
	burn_tick = 0
	burn_source = null
	hp = 100
	faction = team
	infected = false
	hero = false
	custom_id = ""
	custom_model = ""
	zombie_class = ""
	bio_level = 1
	evolution = 0
	bio_deaths = 0
	skill_time = 0
	skill_wait = 0
	stagger = 0
	trapped = 0
	evolution_damage = 0
	damage_window = 0
	recovery_time = 0
	cancel_action()
	shield_up = false
	if not keep_gear:
		helmet = false
		night_vision = false
		shield = false
		kit = false
		armor = 0
		slots.clear()
		clips.clear()
		launcher_rounds.clear()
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
		launcher_rounds.erase(previous)
		launcher_rounds.erase(previous+".gas")
	clips[id] = int(item.clip) if magazine < 0 else magazine
	if item.has("launcher") and id != "m79":
		launcher_rounds[id] = int(item.launcher.nade) if magazine < 0 else 0
	var key := ammo_type(id)
	if not reserve.has(key):
		reserve[key] = 0
	if (item.has("nst") or item.get("first_stage",0) >= 7) and magazine < 0:
		reserve[key] = int(item.reserve)
	return previous

func ammo_type(id: String) -> String:
	if individual_ammo: return id
	var item: Dictionary = catalog.weapons[id]
	return str(item.get("ammo_type", id))

func equip(id: String) -> void:
	if not id in slots.values():
		return
	active = id
	shield_up = false
	cancel_action()
	if id == "m4a1": action_time = 0.81

func cancel_action() -> void:
	gas_selected = false
	reloading = false
	alternate = false
	switching = false
	spun_up = false
	trigger_held = false
	queued_press = false
	trigger_delay = 0.0
	action_time = 0
	shot_pressure = 0.0
	zoom_level = 0
	burst_left = 0
	burst_followup = false
	burst = false
	suppressed = false

func spare() -> int:
	return reserve.get(ammo_type(active), 0)

func ammo_box() -> Array:
	return AMMO_BOXES.get(definition().get("ammo_type",active),[int(definition().clip),60])

func start_reload() -> bool:
	var item := definition()
	if (item.special == "launcher" and alternate) or hp <= 0 or action_time > 0.001 or int(item.clip) <= clips[active] or spare() <= 0:
		return false
	reloading = true
	zoom_level = 0
	action_time = 3.05 if active == "m4a1" else maxf(0.1, float(item.reload_time))
	return true

func tick(delta: float) -> void:
	stagger = maxf(0, stagger - delta)
	shot_pressure = maxf(0.0, shot_pressure - delta * 3.0)
	frozen_time = maxf(0,frozen_time-delta)
	blind = maxf(0,blind-delta)
	trigger_delay = maxf(0,trigger_delay-delta)
	action_time = maxf(0, action_time - delta)
	if switching and action_time <= 0.001:
		switching = false
		zoom_level = 0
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
	if item.special == "launcher" and alternate:
		var pool := active+".gas" if active=="m4a1_m203" and gas_selected else active
		if launcher_rounds.get(pool,0) <= 0: return false
		launcher_rounds[pool] -= 1
		action_time = float(item.launcher.get("time_r",1))
		return true
	if item.slot != "melee" and not secondary:
		if clips[active] <= 0:
			return false
		clips[active] -= 1
	action_time = 0.8 if secondary else maxf(0.04, float(item.interval))
	return true

func receive_damage(amount: int, ignore_armor := false, ballistic := false) -> bool:
	if hp <= 0:
		return false
	var armor_cost := 0
	var absorbed := 0
	if not ignore_armor:
		absorbed = mini(armor * (2 if ballistic else 1), floori(amount * 0.5))
		armor_cost = ceili(absorbed * 0.5) if ballistic else absorbed
	armor -= armor_cost
	hp = maxi(0, hp - amount + absorbed)
	if hp == 0:
		cancel_action()
	return hp == 0

func purchase_error(id: String, allowed: bool) -> String:
	if not allowed or hp <= 0:
		return "购买时段或购买区不符"
	var item: Dictionary = catalog.weapons[id]
	if infected != bool(item.get("infected_only",false)): return "当前身份不可用"
	if not item.buyable: return "未开放购买"
	if item.team != "both" and item.team != team:
		return "仅限另一阵营"
	if slots.get(item.slot) == id:
		return "已装备"
	if cash < int(item.price):
		return "资金不足"
	return ""
