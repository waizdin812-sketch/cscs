extends RefCounted

const TIERS:=["白","绿","蓝","紫","金","红"]
const COLORS:=["#dae3e9","#75d695","#62baff","#c094ff","#ffcb62","#ff6565"]
const MINIMUM:=[100,500,1000,3000,8000,20000]
# Per ten thousand rolls, first choose quality, then a uniform item in that pool.
const WEIGHTS:=[5000,2600,1400,700,260,40]
# Stable save ID → display name, full price, model family, pattern, finish.
const ITEMS:={
	"tram_token":["电车代币",130,"medal",0,"97735b"],
	"silver_cache":["纪念银币",1200,"medal",1,"cfdae5"],
	"gold_cache":["典藏金币",3600,"medal",2,"e7b757"],
	"royal_cache":["皇家金章",8800,"medal",3,"edc66b"],
	"lunar_coin":["月蚀双金章",22800,"medal",4,"efc671"],
	"quartz":["烟晶",760,"stone",0,"c19975"],
	"amethyst":["紫水晶",2350,"stone",1,"9658c7"],
	"emerald":["祖母绿",6900,"stone",2,"27b99a"],
	"ruby":["鸽血红宝石",14500,"stone",3,"c71246"],
	"diamond":["冰蓝钻石",25000,"stone",4,"86daff"],
	"brass_key":["黄铜柜钥匙",180,"key",0,"bd9150"],
	"room_key":["旅馆房门钥匙",310,"key",1,"948577"],
	"clock_key":["老钟发条钥匙",820,"key",2,"b08650"],
	"rose_key":["玫瑰镂空钥匙",1780,"key",3,"c7957e"],
	"palace_key":["王室宝库钥匙",9200,"key",4,"f2c873"],
	"ink":["蓝黑墨水瓶",240,"bottle",0,"293d68"],
	"balm":["薄荷油瓶",290,"bottle",1,"328e6c"],
	"lavender":["薰衣草香水",860,"bottle",2,"ae85cf"],
	"amber_scent":["琥珀古龙水",1960,"bottle",3,"c97c38"],
	"rose_scent":["玫瑰精萃",5200,"bottle",4,"c34b67"],
	"tin_cup":["搪瓷杯",150,"cup",0,"bad9d9"],
	"coffee_cup":["咖啡盏",370,"cup",1,"9c6040"],
	"tea_cup":["青瓷茶盏",960,"cup",2,"80b6a6"],
	"sake_cup":["描金酒盅",2140,"cup",3,"273d70"],
	"chalice":["鎏金圣杯",11400,"cup",4,"c99948"],
	"clay_pot":["陶土小罐",330,"vase",0,"ac5942"],
	"bud_vase":["白瓷花插",690,"vase",1,"eadfc5"],
	"jade_vase":["青釉玉壶春瓶",2690,"vase",2,"76b396"],
	"plum_vase":["霁蓝梅瓶",7600,"vase",3,"235a9f"],
	"moon_vase":["御窑抱月瓶",38600,"vase",4,"c44139"],
	"spool":["红线轴",110,"reel",0,"a32c39"],
	"wire":["漆包铜线卷",260,"reel",1,"c97945"],
	"film":["相机胶卷",540,"reel",2,"ecb93e"],
	"tape":["录音母带",1540,"reel",3,"778a98"],
	"cinema":["首映电影拷贝",4700,"reel",4,"ccad7a"],
	"manual":["维修手册",190,"book",0,"45788d"],
	"diary":["皮面日记",450,"book",1,"835039"],
	"passport":["旧护照",730,"book",2,"77303a"],
	"atlas":["航海图志",2520,"book",3,"2b4c61"],
	"codex":["金箔手抄本",17100,"book",4,"69283a"],
	"button":["旧制服纽扣",100,"badge",0,"796859"],
	"pin":["珐琅纪念章",630,"badge",1,"388bad"],
	"rescue_pin":["救援队徽章",990,"badge",2,"c34133"],
	"pilot_pin":["飞行员翼章",2430,"badge",3,"495771"],
	"order":["北极星勋章",8100,"badge",4,"2b5074"],
	"field_clock":["旅行闹钟",440,"dial",0,"808c83"],
	"gauge":["气压计",910,"dial",1,"b49e7c"],
	"compass":["黄铜罗盘",2820,"dial",2,"c39956"],
	"pocket_watch":["猎壳怀表",7200,"dial",3,"cfd4d7"],
	"chronometer":["星轨航海钟",61900,"dial",4,"e3b459"],
	"ring":["素银指环",650,"ring",0,"bccbd0"],
	"signet":["纹章戒指",1880,"ring",1,"c69355"],
	"pearl_ring":["南洋珍珠戒",4800,"ring",2,"e1c7a1"],
	"sapphire_ring":["蓝宝石戒指",13700,"ring",3,"b8d9e9"],
	"sun_ring":["日冕钻戒",88800,"ring",4,"edbc61"],
	"pencil":["木杆铅笔",120,"pen",0,"cf9236"],
	"roller_pen":["金属签字笔",390,"pen",1,"85a5b0"],
	"brush":["紫毫小楷笔",780,"pen",2,"743732"],
	"fountain_pen":["赛璐珞钢笔",2150,"pen",3,"397365"],
	"gold_pen":["限量金笔",8300,"pen",4,"d4a759"],
	"flash_drive":["随身存储盘",350,"device",0,"52748f"],
	"pager":["数字寻呼机",570,"device",1,"474f61"],
	"player":["磁带随身听",1670,"device",2,"e3a431"],
	"recorder":["袖珍录音机",3400,"device",3,"a8b1bd"],
	"console":["初代掌机",5700,"device",4,"e5dabe"],
	"camera_toy":["一次性相机",420,"camera",0,"e0b733"],
	"camera_mini":["袖珍相机",890,"camera",1,"9ca0a4"],
	"camera_instant":["拍立得",2950,"camera",2,"b5c7bd"],
	"camera_slr":["老式单反",6500,"camera",3,"343942"],
	"camera_twin":["双镜头反光相机",18500,"camera",4,"524337"],
	"tin":["薄荷糖铁盒",160,"case",0,"50866c"],
	"matchbox":["旅店火柴盒",220,"case",1,"b44535"],
	"jewelry_box":["丝绒首饰匣",970,"case",2,"425789"],
	"music_box":["发条八音盒",5750,"case",3,"804235"],
	"imperial_box":["金丝珐琅宝匣",48600,"case",4,"277783"],
	"pawn":["木制兵棋",210,"chess",0,"ad7349"],
	"rook":["黄铜城堡棋",740,"chess",1,"b68b4c"],
	"bishop":["象牙色主教棋",1390,"chess",2,"eadabb"],
	"queen":["黑曜石皇后棋",4420,"chess",3,"393447"],
	"king":["加冕国王棋",33500,"chess",4,"e1ae52"],
	"bell":["铜铃",280,"bell",0,"bb834a"],
	"call_bell":["柜台服务铃",590,"bell",1,"a4b4c2"],
	"wind_bell":["青铜风铃",980,"bell",2,"559187"],
	"silver_bell":["雕花银铃",2600,"bell",3,"d6d9de"],
	"temple_bell":["鎏金祈福钟",6100,"bell",4,"b49652"],
	"candle":["蜂蜡烛",170,"lamp",0,"efd6a3"],
	"nightlight":["陶瓷夜灯",480,"lamp",1,"7db4c0"],
	"lantern":["袖珍提灯",870,"lamp",2,"486657"],
	"oil_lamp":["古铜油灯",2250,"lamp",3,"b67b3c"],
	"aladdin":["波斯神灯",16300,"lamp",4,"c99e4d"],
	"padlock":["铁挂锁",250,"lock",0,"717e88"],
	"brass_lock":["黄铜旅行锁",470,"lock",1,"c89649"],
	"combination":["滚轮密码锁",930,"lock",2,"4d6084"],
	"heart_lock":["同心锁",2460,"lock",3,"bd4853"],
	"longevity":["纯金长命锁",11900,"lock",4,"e5b24e"],
	"toy_top":["木陀螺",140,"relic",0,"b96341"],
	"hourglass":["旅行沙漏",950,"relic",1,"9c7748"],
	"globe":["桌面地球仪",2870,"relic",2,"4684a6"],
	"orrery":["微型浑天仪",7950,"relic",3,"be9156"],
	"coronation":["曙光王冠",99800,"relic",4,"edb954"]
}

static func tier(id: String) -> int:
	var price: int=ITEMS[id][1]
	for i in range(5,0,-1):
		if price>=MINIMUM[i]: return i
	return 0

static func label(id: String) -> String:
	return "【%s】%s"%[TIERS[tier(id)],ITEMS[id][0]]

static var pools: Array=[]
static func draw(roll: int) -> String:
	if pools.is_empty():
		for i in WEIGHTS.size(): pools.append([])
		for id in ITEMS: pools[tier(id)].append(id)
	for i in WEIGHTS.size():
		roll-=WEIGHTS[i]
		if roll<0: return pools[i].pick_random()
	return ""

static var atlas: Texture2D
static var icons:={}
static func icon(id: String) -> Texture2D:
	if icons.has(id): return icons[id]
	if not atlas:
		const PATH="res://assets/survival/collection.png"
		if ResourceLoader.exists(PATH): atlas=load(PATH)
		else:
			var img:=Image.load_from_file(PATH)
			if not img: return null
			img.generate_mipmaps()
			atlas=ImageTexture.create_from_image(img)
	var index:=ITEMS.keys().find(id)
	var tile:=AtlasTexture.new()
	tile.atlas=atlas
	var side:=atlas.get_width()/10
	tile.region=Rect2((index%10)*side,(index/10)*side,side,side)
	tile.filter_clip=true
	icons[id]=tile
	return tile
