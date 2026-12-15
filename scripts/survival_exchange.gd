extends RefCounted

const Inv=preload("res://scripts/survival_inventory.gd")

static func eligible(game,b) -> bool:
	var s=game.survival
	if not is_instance_valid(b) or not game.state_by_body.has(b) or game.local.hp<=0 or game.state_by_body[b].hp<=0: return false
	if s.story.down.has(b) or s.story.down.has(game.player): return false
	if s.allies.leaders.get(b)!=game.player and not s.story.peaceful(game,b,game.player): return false
	return b.position.distance_to(game.player.position)<4 and s.events.visible(game,b.position,game.player.position)

static func quote(game,b,e: Dictionary) -> int:
	var supplies:=0
	for drop in game.drops:
		if drop.get("supply",false) and drop.node.position.distance_squared_to(b.position)<3600: supplies+=1
	var t: Dictionary=game.survival.allies.traits[b]
	var rate: float=.49+.035*(3-t.sociability)+.12*clampf(game.elapsed/900.0,0,1)+(.14 if supplies<3 else 0.0)
	return maxi(1,roundi(Inv.value(game.catalog,e)*rate))

static func options(game,menu: PopupMenu,offered: Dictionary) -> void:
	var s=game.survival
	for b in s.allies.traits:
		if game.bot_bags.get(game.state_by_body[b],[]).is_empty() or not eligible(game,b): continue
		var list:=PopupMenu.new()
		list.name="Shop"+str(b.get_instance_id())
		menu.add_child(list)
		menu.add_submenu_item("交易 · "+s.story.title(game,b),list.name,200+menu.get_child_count())
		var requests:=[]
		for e in game.bot_bags[game.state_by_body[b]]:
			var label: String=game.bag_view.item_name(game,e)
			var cost:=quote(game,b,e)
			list.add_item("购买 "+label+"  $%d"%cost,requests.size())
			requests.append([e,cost,false])
			if Inv.value(game.catalog,offered)>=cost:
				list.add_item("用所选物品换 "+label,requests.size())
				requests.append([e,cost,true])
		list.id_pressed.connect(func(i):
			var row: Array=requests[i]
			if not exchange(game,b,offered,row[0],row[1],row[2]): game.bag_title.text="未成交 · 检查距离、库存、现金和双方容量")

static func exchange(game,b,offered: Dictionary,wanted: Dictionary,price: int,barter: bool) -> bool:
	if not eligible(game,b) or price<1: return false
	var f=game.state_by_body[b]
	var buyer: Array=game.survival_bag.duplicate()
	var seller: Array=game.bot_bags.get(f,[]).duplicate()
	var index:=seller.find_custom(func(e):return is_same(e,wanted))
	if index<0: return false
	seller.remove_at(index)
	if barter:
		index=buyer.find_custom(func(e):return is_same(e,offered))
		if index<0 or Inv.value(game.catalog,offered)<price: return false
		seller.append(Inv.loose(buyer.pop_at(index)))
	elif game.local.cash<price: return false
	buyer.append(Inv.loose(wanted))
	if not Inv.fits(game.catalog,buyer,game.local.pack_perks) or not Inv.fits(game.catalog,seller,f.pack_perks): return false
	if not barter:
		game.local.cash-=price
		f.cash+=price
	game.survival_bag.assign(buyer)
	game.bot_bags[f].assign(seller)
	var story=game.survival.story
	story.review.add(game,"交易",game.player,b,("换取 " if barter else "支付 $%d 购入 "%price)+game.bag_view.item_name(game,wanted))
	if barter: story.judgment.acquired(game,b,offered.id,"换入")
	story.memory(game,b,"以物换物" if barter else "购买物资",2,1)
	if game.bag_panel.visible: game._refresh_bag()
	return true
