extends RefCounted

# The bottom five bits are the existing perk mask. Older packs retain the 5×4 frame.
const PRODUCTS := [
	{"id":"ammo","clip":0,"price":150,"name":"主武器弹药包","detail":"指定一把枪，补满弹匣与备弹"},
	{"id":"fieldpack","clip":33,"price":900,"name":"苔原 · 轻行包","detail":"5 × 6　30 格　负重降低 15%"},
	{"id":"fieldpack","clip":66,"price":1100,"name":"冰川 · 横向包","detail":"3 × 10　30 格　降温减缓 30%"},
	{"id":"fieldpack","clip":101,"price":2200,"name":"赤岩 · 远征包","detail":"6 × 6　36 格　轻盈 + 急救"},
	{"id":"side_ammo","clip":0,"price":90,"name":"副武器弹药包","detail":"为一把副武器补满弹匣与备弹"}
]
const SAFE:=-1
const FRAMES := [Vector2i(5,4),Vector2i(6,5),Vector2i(10,3),Vector2i(6,6)]

static func frame(code: int) -> int:
	return (code >> 5) & 3

static func size_for(code: int) -> Vector2i:
	return Vector2i(2,2) if code==SAFE else FRAMES[frame(code)]

static func shape(catalog: Dictionary,id: String) -> Vector2i:
	if id in ["armor","medkit","fieldpack"]: return Vector2i(2,2)
	var w: Dictionary=catalog.weapons.get(id,{})
	match w.get("category",""):
		"pistol": return Vector2i(2,1) if w.base=="elite" else Vector2i.ONE
		"smg": return Vector2i(3,2)
		"rifle","shotgun": return Vector2i(4,2)
		"sniper": return Vector2i(5,1)
		"machinegun": return Vector2i(5,2)
	return Vector2i.ONE

static func used(catalog: Dictionary,items: Array) -> int:
	var area:=0
	for e in items:
		var d:=shape(catalog,e.id)
		area+=d.x*d.y
	return area

const SHOP := {
	"medkit":["医疗包",200,0,"恢复 100 生命"],
	"ammo":["主武器弹药包",150,0,"补满一把主武器"],
	"side_ammo":["副武器弹药包",90,0,"补满一把副武器"],
	"armor":["护甲包",600,300,"装备 300 点护甲"]
}
const Collection=preload("res://scripts/survival_collection.gd")
const TREASURE=Collection.ITEMS

static func value(catalog: Dictionary,e: Dictionary) -> int:
	if TREASURE.has(e.id): return TREASURE[e.id][1]
	if e.id=="fieldpack" and not e.get("clip",0): return 0
	if e.get("value",0)>0: return int(e.value)
	if e.id in ["armor","helmet"]: return maxi(100,e.get("clip",0))*2
	if SHOP.has(e.id): return SHOP[e.id][1]
	if e.id=="fieldpack": return PRODUCTS[frame(e.clip)].price if frame(e.clip) else 500
	return maxi(0,catalog.weapons.get(e.id,{}).get("price",0))

static func sale(catalog: Dictionary,e: Dictionary) -> int:
	return value(catalog,e)/10

static func loose(e: Dictionary) -> Dictionary:
	var copy:=e.duplicate()
	copy.erase("cell")
	copy.erase("turned")
	return copy

static func mask(size: Vector2i,d: Vector2i) -> int:
	var bits:=0
	for y in d.y: bits|=((1<<d.x)-1)<<(y*size.x)
	return bits

# Pinned items remain in place. The remaining items are packed largest first.
static func layout(catalog: Dictionary,items: Array,code: int) -> Array:
	var size:=size_for(code)
	var order:=[]
	var area:=0
	var bits:=0
	var result:=[]
	result.resize(items.size())
	for i in items.size():
		var e: Dictionary=items[i]
		var d:=shape(catalog,e.id)
		area+=d.x*d.y
		if area>size.x*size.y: return []
		if not e.has("cell"):
			order.append({"i":i,"d":d,"area":d.x*d.y})
			continue
		if e.get("turned",false): d=Vector2i(d.y,d.x)
		var k:=int(e.cell)
		if k<0 or k%size.x+d.x>size.x or k/size.x+d.y>size.y: return []
		var occupied:=mask(size,d)<<k
		if bits & occupied: return []
		bits|=occupied
		result[i]=Rect2i(Vector2i(k%size.x,k/size.x),d)
	order.sort_custom(func(a,b): return a.area>b.area)
	if not _place(size,order,0,bits,result,{}): return []
	return result

static func _place(size: Vector2i,order: Array,n: int,bits: int,out: Array,failed: Dictionary) -> bool:
	if n==order.size(): return true
	var d: Vector2i=order[n].d
	var start:=0
	if n>0 and order[n-1].d==d:
		var prev: Vector2i=out[order[n-1].i].position
		start=prev.y*size.x+prev.x+1
	var memo:=bits*64+start
	if failed.has(memo): return false
	for turn in (1 if d.x==d.y else 2):
		if turn: d=Vector2i(d.y,d.x)
		if d.x>size.x or d.y>size.y: continue
		var pattern:=mask(size,d)
		for k in range(start,(size.y-d.y+1)*size.x):
			if k%size.x+d.x>size.x or bits & (pattern<<k): continue
			out[order[n].i]=Rect2i(Vector2i(k%size.x,k/size.x),d)
			if _place(size,order,n+1,bits | (pattern<<k),out,failed): return true
			if d==Vector2i.ONE: break
	failed[memo]=true
	return false

static func pin(entry: Dictionary,r: Rect2i,width: int) -> void:
	entry.cell=r.position.x+r.position.y*width
	entry.turned=r.size.y>r.size.x

static func pin_layout(f,bag: Array) -> void:
	var cells:=layout(f.catalog,bag,f.pack_perks)
	for i in cells.size(): pin(bag[i],cells[i],size_for(f.pack_perks).x)

static func vacant(f,bag: Array,id: String,r: Rect2i,skip:=-1) -> bool:
	var d:=shape(f.catalog,id)
	if r.size!=d and r.size!=Vector2i(d.y,d.x): return false
	if not Rect2i(Vector2i.ZERO,size_for(f.pack_perks)).encloses(r): return false
	var cells:=layout(f.catalog,bag,f.pack_perks)
	if cells.size()!=bag.size(): return false
	for i in cells.size():
		if i!=skip and cells[i].intersects(r): return false
	return true

# Return a staged layout. No source is debited until every cell and save is valid.
static func staged(catalog: Dictionary,items: Array,code: int,e: Dictionary,cell: Rect2i,skip:=-1) -> Array:
	var next:=items.duplicate(true)
	var copy:=loose(e)
	if skip>=0: next.remove_at(skip)
	if not cell.has_area():
		next.append(copy)
		return next if fits(catalog,next,code) else []
	var size:=size_for(code)
	var d:=shape(catalog,e.id)
	if cell.size!=d and cell.size!=Vector2i(d.y,d.x): return []
	if not Rect2i(Vector2i.ZERO,size).encloses(cell): return []
	var cells:=layout(catalog,items,code)
	if cells.size()!=items.size(): return []
	for i in cells.size():
		if i==skip: continue
		if cells[i].intersects(cell): return []
		pin(next[i-1 if skip>=0 and i>skip else i],cells[i],size.x)
	pin(copy,cell,size.x)
	if skip>=0: next.insert(skip,copy)
	else: next.append(copy)
	return next

static func carried(f,bag: Array,safe: Array) -> int:
	var total: int=f.cash
	for e in bag+safe: total+=value(f.catalog,e)
	for id in f.slots.values():
		if id!="knife": total+=value(f.catalog,{"id":id})
	if f.pack_perks: total+=value(f.catalog,{"id":"fieldpack","clip":f.pack_perks})
	if f.armor>0: total+=value(f.catalog,{"id":"armor","clip":f.armor})
	if f.helmet_hp>0: total+=value(f.catalog,{"id":"helmet","clip":f.helmet_hp})
	return total

static func fits(catalog: Dictionary,items: Array,code: int) -> bool:
	return items.is_empty() or not layout(catalog,items,code).is_empty()

static func can_add(f,bag: Array,entry: Dictionary) -> bool:
	return fits(f.catalog,bag+[entry],f.pack_perks)

static func weapon_entry(f,id: String) -> Dictionary:
	var e:={"id":id,"clip":int(f.clips.get(id,0)),"reserve":int(f.reserve.get(f.ammo_type(id),0)),"value":int(f.catalog.weapons[id].price)}
	for suffix in ["",".gas"]:
		if f.launcher_rounds.has(id+suffix): e["launcher" if suffix=="" else "gas"]=f.launcher_rounds[id+suffix]
	return e

static func equip(f,slot: String,e: Dictionary) -> void:
	var old: String=f.slots.get(slot,"")
	if old!="":
		f.reserve.erase(f.ammo_type(old))
		f.clips.erase(old)
		f.launcher_rounds.erase(old)
		f.launcher_rounds.erase(old+".gas")
	f.slots[slot]=e.id
	f.clips[e.id]=int(e.clip)
	f.reserve[f.ammo_type(e.id)]=int(f.catalog.weapons[e.id].reserve if e.get("full",false) else e.get("reserve",0))
	if e.has("launcher"): f.launcher_rounds[e.id]=int(e.launcher)
	if e.has("gas"): f.launcher_rounds[e.id+".gas"]=int(e.gas)
	f.equip(e.id)

const AMMO={"primary":"ammo","secondary":"side_ammo"}

static func pack_for(catalog: Dictionary,id: String) -> String:
	return AMMO.get(catalog.weapons.get(id,{}).get("slot",""),"")

static func matches_ammo(catalog: Dictionary,pack: String,id: String) -> bool:
	return pack!="" and pack==pack_for(catalog,id)

static func needs_ammo(catalog: Dictionary,e: Dictionary) -> bool:
	var w: Dictionary=catalog.weapons.get(e.id,{})
	if w.get("slot","") not in ["primary","secondary"]: return false
	return e.clip<w.clip or (not e.get("full",false) and e.get("reserve",0)<w.reserve)

static func refill(f,id: String) -> bool:
	if id not in f.slots.values() or not needs_ammo(f.catalog,weapon_entry(f,id)): return false
	var w: Dictionary=f.catalog.weapons[id]
	f.clips[id]=int(w.clip)
	f.reserve[f.ammo_type(id)]=int(w.reserve)
	if f.active==id and f.reloading: f.cancel_action()
	return true

static func free_slot(slots: Dictionary,w: Dictionary) -> String:
	if w.id in slots.values(): return ""
	if not slots.has(w.slot): return w.slot
	if w.slot=="primary" and not slots.has("primary2"): return "primary2"
	return ""

static var icons:={}

static func icon(id: String,code: int) -> Texture2D:
	if TREASURE.has(id): return Collection.icon(id)
	var style:=frame(code) if id=="fieldpack" else 0
	var key:=id+str(style)
	if icons.has(key): return icons[key]
	var colors: Array=[["#b6ac91","#70644d"],["#91a67a","#435638"],["#83b6cb","#32556f"],["#e78356","#8c352b"]][style]
	if id=="medkit": colors=["#ee7561","#87382f"]
	var svg:='<svg width="192" height="192" xmlns="http://www.w3.org/2000/svg"><defs><linearGradient id="cloth" x2="0" y2="1"><stop stop-color="%s"/><stop offset=".45" stop-color="%s"/><stop offset="1" stop-color="#232a30"/></linearGradient><linearGradient id="metal"><stop stop-color="#5c3e24"/><stop offset=".38" stop-color="#ffe49c"/><stop offset="1" stop-color="#81552f"/></linearGradient></defs>'%colors
	match id:
		"fieldpack":
			var transform: String=["translate(11 15) scale(.89 .86)","translate(9 2) scale(.90 1)","translate(-13 39) scale(1.14 .72)","translate(0 0)"][style]
			svg+='<g transform="%s" stroke="#182128" stroke-width="3"><path d="M72 29 Q96 -10 120 29" fill="none" stroke-width="9"/>'%transform
			for x in [20,136]:
				svg+='<rect x="%d" y="77" width="36" height="89" rx="13" fill="url(#cloth)"/><path d="M%d 96h33v8h-33Z" fill="#303a3b"/>'%[x,x+2]
			svg+='<rect x="38" y="24" width="116" height="153" rx="26" fill="url(#cloth)"/><rect x="45" y="31" width="102" height="137" rx="21" stroke="#ffffff" stroke-opacity=".32" fill="none" stroke-width="2"/>'
			if style==3: svg+='<rect x="24" y="14" width="144" height="32" rx="15" fill="url(#cloth)"/><path d="M60 13v33M132 13v33" stroke="#242b2e" stroke-width="11"/>'
			svg+='<path d="M44 44Q96 28 148 44L143 82Q96 96 49 82Z" fill="url(#cloth)"/><rect x="55" y="100" width="82" height="62" rx="12" fill="url(#cloth)"/><path d="M60 113H132" stroke-width="4"/><path d="M122 113v13" stroke="#ddc492" stroke-width="4"/>'
			for x in [59,120]:
				svg+='<g transform="translate(%d 44)"><rect width="13" height="52" fill="#242d30"/><rect x="-3" y="26" width="19" height="15" rx="3" fill="#6c7777"/><path d="M1 33h11"/></g>'%x
			for y in [132,144]: svg+='<path d="M62 %dh68" stroke="#1c2527" stroke-width="6"/>'%y
			svg+='<path d="M96 49l12 11-12 11-12-11Z" fill="#efca88"/><path d="M96 55v10"/></g>'
		"side_ammo":
			svg+='<rect x="12" y="75" width="168" height="92" rx="14" fill="#23516b" stroke="#87cfeb" stroke-width="5"/>'
			for x in [30,67,104,141]:
				svg+='<g transform="translate(%d 43)" stroke="#3c3027" stroke-width="2"><path d="M0 38V18Q0 -7 14 -7Q28 -7 28 18V38Z" fill="#d28a59"/><rect y="29" width="28" height="73" rx="3" fill="url(#metal)"/><path d="M0 95H28" stroke-width="4"/></g>'%x
		"ammo":
			for x in [32,66,100,134]:
				svg+='<g transform="translate(%d 18)" stroke="#4b3622" stroke-width="2"><path d="M5 48Q5 19 13 2Q21 19 21 48Z" fill="#c17f4a"/><path d="M1 153V64L5 54V42H21V54L25 64V153Z" fill="url(#metal)"/><path d="M0 146h26M0 151h26" stroke-width="4"/></g>'%x
		"medkit":
			svg+='<path d="M69 52V33H123V52" fill="none" stroke="#222b33" stroke-width="11"/><rect x="14" y="47" width="164" height="111" rx="19" fill="url(#cloth)" stroke="#301f21" stroke-width="5"/><rect x="22" y="55" width="148" height="95" rx="13" fill="none" stroke="#e09b7d" stroke-width="2"/><path d="M96 74v57M68 102h56" stroke="#fff6e1" stroke-width="18"/>'
		"helmet":
			svg+='<path d="M26 119Q14 33 97 32Q164 31 169 114L128 119L116 151H62L54 128Z" fill="url(#cloth)" stroke="#141a21" stroke-width="6"/><path d="M33 100L165 90M54 106L74 163H107L125 108" fill="none" stroke="#2b3234" stroke-width="8"/>'
		_:
			svg+='<path d="M49 15L81 22Q96 51 111 22L143 15L147 72L167 82L153 169L96 179L39 169L25 82L45 72Z" fill="url(#cloth)" stroke="#192328" stroke-width="5"/><rect x="55" y="60" width="82" height="81" rx="9" fill="url(#cloth)" stroke="#293238" stroke-width="4"/>'
			for y in [78,94,110,126]: svg+='<path d="M61 %dh70" stroke="#292f2e" stroke-width="8"/>'%y
	var img:=Image.new()
	if img.load_svg_from_string(svg+"</svg>",1.5)!=OK: return null
	icons[key]=ImageTexture.create_from_image(img)
	return icons[key]
