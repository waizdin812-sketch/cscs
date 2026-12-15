extends RefCounted

const TRACKS := ["scenario_ready","scenario_start","scenario_start_boss"]
const CLIPS := {
	"start": ["准备时间一分钟。收集物资，找到绿色撤离点。",preload("res://assets/catalog/radio/start.res")],
	"wave": ["警报！大批僵尸已经进入城区！",preload("res://assets/catalog/radio/wave.res")],
	"warning": ["还有十秒，僵尸就要来了。",preload("res://assets/catalog/radio/warning.res")],
	"exit": ["撤离倒计时开始，请留在圈内。",null],
	"final": ["只剩最后一分钟了，立即撤离！",preload("res://assets/catalog/radio/final.res")],
	"flight": ["运输机已经起飞，物资马上就到。",preload("res://assets/catalog/radio/flight.res")],
	"ready": ["物资达标。打开地图，前往绿色撤离点。",preload("res://assets/catalog/radio/ready.res")],
	"danger": ["附近有僵尸！快离开这里！",preload("res://assets/catalog/radio/danger.res")],
	"join": ["别开火！我是来投奔你的。能带我一起走吗？",preload("res://assets/catalog/radio/join.res")],
	"follow": ["收到，我会跟着你。",preload("res://assets/catalog/radio/follow.res")],
	"friend": ["是我，老朋友。先别开火！",preload("res://assets/catalog/radio/friend.res")],
	"unanswered": ["暂时没有人回应。",preload("res://assets/catalog/radio/unanswered.res")],
	"truce": ["好，两分钟内，双方停火。",preload("res://assets/catalog/radio/truce.res")],
	"rescue": ["坚持住！我们马上就到！",preload("res://assets/catalog/radio/rescue.res")],
	"power": ["区域停电。请到电力站恢复供电。 [M] 地图 · [F] 恢复供电，奖励 $400。",preload("res://assets/catalog/radio/power.res")],
	"market": ["黑市开始营业，九十秒后关闭。 可购买护甲或交付医疗包。",preload("res://assets/catalog/radio/market.res")],
	"medic": ["医生到了，医疗包数量有限。",preload("res://assets/catalog/radio/medic.res")],
	"bounty": ["新任务，九十秒内击败两个僵尸，奖励五百元。",preload("res://assets/catalog/radio/bounty.res")],
	"snow": ["暴风雪就要来了，快进屋！",preload("res://assets/catalog/radio/snow.res")],
	"convoy": ["列车到站了，请从最后一节车厢上下车。 [F] 取货 · [L] 上下车。",preload("res://assets/catalog/radio/convoy.res")],
	"landing": ["飞机正在紧急降落，远离降落区！",preload("res://assets/catalog/radio/landing.res")],
	"cargo": ["运输机已经出发，注意观察地面的烟雾。",preload("res://assets/catalog/radio/cargo.res")],
	"landed": ["飞机已经降落。行李在机尾右边。",preload("res://assets/catalog/radio/landed.res")],
	"rally": ["队员们，向我集合！",preload("res://assets/catalog/radio/rally.res")],
	"offer": ["我想买点物资，方便交易吗？",preload("res://assets/catalog/radio/offer.res")],
	"stop": ["列车已经停稳，可以上下车了。",preload("res://assets/catalog/radio/stop.res")],
}
const SPOKEN:={"join":"别开火，能带我一起走吗？","follow":"收到，我跟着你。","danger":"小心，附近有僵尸！","rescue":"坚持住，我来救你！","offer":"我想买你的物资。","friend":"老朋友，是我！","truce":"好，两分钟内停火。","rally":"全队集合，注意警戒！","refuse":"不行，我拒绝停战。","recruit":"有人愿意加入我的小队吗？","peace":"我们停战吧。","release":"解除集合，自由行动。"}
var history: Array[String]=[]
var banks:={}
func bank(role: String) -> Resource:
	if not banks.has(role):
		var path:="res://assets/catalog/radio/roles/"+role+".res"
		if not ResourceLoader.exists(path): return null
		if banks.size()>=10: banks.erase(banks.keys()[0])
		banks[role]=load(path)
	return banks[role]

var queue: Array[AudioStream]=[]
var layers := []
var subtitle := ""
var until := 0.0
var previous := -1.0
var alarm_until := 0.0
var at_exit := false
var last_contact := -30.0
var ready := false
var enabled := true
var receiver: AudioStreamPlayer

func begin(game) -> void:
	stop()
	enabled=game.menu.radio_voice
	receiver=AudioStreamPlayer.new()
	receiver.finished.connect(next_voice)
	game.add_child(receiver)
	for id in TRACKS:
		var player:=AudioStreamPlayer.new()
		player.stream=load("res://assets/catalog/music/"+id+".res")
		player.volume_db=-80
		game.add_child(player)
		layers.append(player)
	previous=-1
	last_contact=-30
	alarm_until=0
	ready=false
	at_exit=false
	play_clip(game,"指挥台","start")

func stop() -> void:
	if is_instance_valid(receiver): receiver.queue_free()
	receiver=null
	for music in layers:
		if is_instance_valid(music): music.queue_free()
	layers.clear()
	history.clear()
	queue.clear()
	subtitle=""

func post(speaker: String,line: String) -> void:
	subtitle=speaker+"："+line
	history.append(subtitle)
	if history.size()>5: history.pop_front()

func next_voice() -> void:
	if queue.is_empty() or not enabled or not is_instance_valid(receiver): return
	receiver.stream=queue.pop_front()
	receiver.play()

func play_clip(game,speaker: String,key: String,detail: String="",role:="") -> void:
	var line: Array=CLIPS.get(key,[])
	var message: String=SPOKEN.get(key,"") if line.is_empty() or role!="" else line[0]
	var voice: AudioStream=null
	if role!="":
		var pack:=bank(role)
		if pack and pack.has_meta(key):
			voice=pack.get_meta(key)
			message=pack.get_meta(key+"_text")
	else:
		if not line.is_empty(): voice=line[1]
		var dispatch:=bank("system")
		if dispatch and dispatch.has_meta(key):
			voice=dispatch.get_meta(key)
			message=dispatch.get_meta(key+"_text")
	post(speaker if role!="" else "系统提示",message+detail)
	until=game.elapsed+maxf(4.5,voice.get_length()+.25 if voice else 0)
	if not enabled or not is_instance_valid(receiver) or not voice: return
	if key=="exit":
		queue.clear()
		receiver.stop()
	if queue.size()>=2: queue.pop_front()
	queue.append(voice)
	if not receiver.playing: next_voice()

func speak(game,b,key: String,detail:="") -> void:
	var role: String=game.state_by_body[b].role_id
	var who: String=game.catalog.roles[role].name
	if b==game.player: who+="（你）"
	elif game.state_by_body[b].faction==game.local.faction: who+="（队友）"
	play_clip(game,who,key,detail,role)

func tick(game,delta: float) -> void:
	if layers.is_empty(): return
	var s=game.survival
	var t: float=game.elapsed
	var contact:=false
	for b in s.horde.living:
		if b.position.distance_squared_to(game.player.position)<625:
			contact=true
			alarm_until=t+7
			break
	var extracting: bool=s.raid.timers.has(game.player)
	if t>=until: subtitle=""
	if previous<60 and t>=60:
		play_clip(game,"指挥台","wave")
		game._world_sound(game.player.position,"res://assets/catalog/sounds/nst_zombie/zombi_coming_1.wav")
	elif previous<50 and t>=50:
		play_clip(game,"指挥台","warning")
	elif extracting and not at_exit:
		play_clip(game,"撤离组","exit")
	elif previous<840 and t>=840:
		play_clip(game,"指挥台","final")
	elif floori(t/300)>floori(maxf(0,previous)/300):
		play_clip(game,"运输机","flight")
	elif not ready and s.raid.can_extract(game,game.player):
		ready=true
		play_clip(game,"指挥台","ready")
	elif contact and t-last_contact>=25 and t>until:
		last_contact=t
		var nearby=game.player
		for ally in s.allies.leaders:
			if s.allies.leaders[ally]==game.player and ally.position.distance_to(game.player.position)<40:
				nearby=ally
				break
		speak(game,nearby,"danger")
	at_exit=extracting
	previous=t
	var priority := 2 if extracting or t<alarm_until or t>=840 else (0 if t<50 else 1)
	var gain: float=game.menu.music.level if game.menu.music else .42
	for i in layers.size():
		var music: AudioStreamPlayer=layers[i]
		var target := gain*(.42 if i==2 else .29) if priority==i else 0.0
		if subtitle!="": target*=.33
		if target>0 and not music.playing: music.play()
		var volume:=move_toward(db_to_linear(music.volume_db),target,delta*.18)
		music.volume_db=linear_to_db(maxf(.0001,volume))
		if volume<=.0001 and target==0 and music.playing: music.stop()
