extends RefCounted

# Reserve by dictionary identity. Two identical items may have different ammo,
# and sales, displays and the safe can all change warehouse indices.
const Inv=preload("res://scripts/survival_inventory.gd")
const SLOTS={"primary":"主武器 1","primary2":"主武器 2","secondary":"副武器","melee":"近战武器","grenade":"投掷物"}
var gear:={}
var bag:=[]
var expanded:=false

func clear() -> void:
	gear.clear()
	bag.clear()

func code() -> int:
	return gear.get("pack",{}).get("clip",0)

func entries() -> Array:
	return gear.values()+bag.map(func(e):return e.origin)

func reserved(entry: Dictionary) -> bool:
	return gear.values().any(func(e):return is_same(e,entry)) or bag.any(func(e):return is_same(e.origin,entry))

func indices(items: Array) -> Array:
	var out:=[]
	for e in entries(): out.append(items.find_custom(func(item):return is_same(item,e)))
	return out

func plan(catalog: Dictionary,items: Array) -> Dictionary:
	var refs:=indices(items)
	return {"code":code(),"used":Inv.used(catalog,bag),"valid":-1 not in refs and Inv.fits(catalog,bag,code())}

func equip(f,destination: Array) -> void:
	f.pack_perks=code()
	for slot in ["melee","grenade","secondary","primary2","primary"]:
		if gear.has(slot): Inv.equip(f,slot,gear[slot])
	for entry in bag:
		var copy: Dictionary=entry.duplicate()
		copy.erase("origin")
		destination.append(copy)

func accepts(catalog: Dictionary,e: Dictionary,target: String) -> bool:
	if target=="pack": return e.id=="fieldpack" and e.clip!=0
	if not SLOTS.has(target): return false
	var kind: String=catalog.weapons.get(e.id,{}).get("slot","")
	return kind==("primary" if target=="primary2" else target) and e.id!="knife"

func automatic(catalog: Dictionary,e: Dictionary) -> String:
	for target in ["pack","primary","primary2","secondary","melee","grenade"]:
		if not gear.has(target) and accepts(catalog,e,target) and not gear.values().any(func(other):return other.id==e.id):
			return target
	return "bag"

# Build the move first. Safe changes are durable immediately. All other
# reservations are debited together by the normal match deployment.
func move(db,catalog: Dictionary,source: String,entry: Dictionary,target: String,cell:=Rect2i(),commit:=true) -> bool:
	if not db.writable: return false
	var h: Dictionary=db.home("player")
	var items: Array=h.items.duplicate()
	var safe: Array=h.get("safe",[])
	var next:=gear.duplicate()
	var pack:=bag.duplicate()
	var index:=items.find_custom(func(x):return is_same(x,entry))
	var safe_index: int=-1
	var origin:=entry
	if source=="safe":
		safe_index=safe.find_custom(func(x):return is_same(x,entry))
		if safe_index<0: return false
		origin=Inv.loose(entry)
		items.append(origin)
	elif index<0: return false
	elif source=="bag":
		var i:=pack.find_custom(func(x):return is_same(x.origin,entry))
		if i<0: return false
		pack.remove_at(i)
	elif source=="stock":
		if reserved(entry) or entry.get("locked",false): return false
	elif next.has(source) and is_same(next[source],entry): next.erase(source)
	else: return false
	if target=="auto": target=automatic(catalog,origin)
	var new_code: int=next.get("pack",{}).get("clip",0)
	if target=="pack" and accepts(catalog,origin,target): new_code=origin.clip
	if new_code!=code():
		pack=pack.map(func(e):return Inv.loose(e))
	if target=="safe":
		safe=Inv.staged(catalog,safe,Inv.SAFE,origin,cell,safe_index)
		if safe.is_empty(): return false
		items.remove_at(items.size()-1 if source=="safe" else index)
	else:
		if source=="safe":
			safe=safe.duplicate()
			safe.remove_at(safe_index)
		if target=="bag":
			var copy:=Inv.loose(origin)
			if cell.has_area():
				var shape:=Inv.shape(catalog,origin.id)
				if cell.size!=shape and cell.size!=Vector2i(shape.y,shape.x): return false
				var size:=Inv.size_for(new_code)
				if not Rect2i(Vector2i.ZERO,size).encloses(cell): return false
				Inv.pin(copy,cell,size.x)
			copy.origin=origin
			pack.append(copy)
		elif target!="stock":
			if not accepts(catalog,origin,target): return false
			if next.has(target) and source in SLOTS and accepts(catalog,next[target],source):
				next[source]=next[target]
			next[target]=origin
			if target!="pack" and next.values().filter(func(e):return e.id==origin.id).size()>1: return false
	var cells:=Inv.layout(catalog,pack,new_code)
	if cells.size()!=pack.size(): return false
	if not commit: return true
	if source=="safe" or target=="safe":
		var old_items: Array=h.items
		var old_safe: Array=h.get("safe",[])
		h.items=items
		h.safe=safe
		if not db.save():
			h.items=old_items
			h.safe=old_safe
			return false
	for i in pack.size(): Inv.pin(pack[i],cells[i],Inv.size_for(new_code).x)
	gear=next
	bag=pack
	return true

# Presets describe desired inventory, never own copies of the goods.
func snapshot(wallet: int) -> Dictionary:
	var rows:=[]
	for slot in ["pack","primary","primary2","secondary","melee","grenade"]:
		if gear.has(slot): rows.append({"slot":slot,"id":gear[slot].id,"clip":gear[slot].clip})
	for e in bag:
		rows.append({"slot":"bag","id":e.id,"clip":e.clip,"cell":e.cell,"turned":e.turned})
	return {"wallet":wallet,"rows":rows}

func restore(db,catalog: Dictionary,preset: Dictionary) -> bool:
	var h: Dictionary=db.home("player")
	if preset.is_empty() or h.cash<preset.wallet: return false
	var trial=get_script().new()
	for row in preset.rows:
		var index: int=h.items.find_custom(func(e):
			return e.id==row.id and not trial.reserved(e) and not e.get("locked",false) and (e.clip==row.clip or catalog.weapons.has(e.id)))
		if index<0: return false
		var cell:=Rect2i()
		if row.slot=="bag":
			var width:=Inv.size_for(trial.code()).x
			var d:=Inv.shape(catalog,row.id)
			if row.turned: d=Vector2i(d.y,d.x)
			cell=Rect2i(Vector2i(int(row.cell)%width,int(row.cell)/width),d)
		if not trial.move(db,catalog,"stock",h.items[index],row.slot,cell): return false
	gear=trial.gear
	bag=trial.bag
	db.wallet=int(preset.wallet)
	expanded=true
	return true
