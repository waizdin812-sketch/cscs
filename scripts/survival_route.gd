extends Control

# Store JSON-friendly X/Z coordinates so a replay never needs the map loaded.
var record: Dictionary
var origin: Vector2
var factor: float

func point(p: Array) -> Vector2:
	return origin+Vector2(p[0],p[1])*factor

func _draw() -> void:
	draw_rect(Rect2(Vector2.ZERO,size),Color("#10222b"))
	var path: Array=record.points
	if path.is_empty(): return
	var bounds:=Rect2(Vector2(path[0][0],path[0][1]),Vector2.ONE)
	for p in path+record.marks: bounds=bounds.expand(Vector2(p[0],p[1]))
	factor=minf((size.x-130)/bounds.size.x,(size.y-60)/bounds.size.y)
	origin=(size-bounds.size*factor)*.5-bounds.position*factor
	for i in range(1,10):
		draw_line(Vector2(size.x*i/10,0),Vector2(size.x*i/10,size.y),Color("#1b333e"))
		draw_line(Vector2(0,size.y*i/10),Vector2(size.x,size.y*i/10),Color("#1b333e"))
	for i in range(1,path.size()):
		if path[i][2]==path[i-1][2]: draw_line(point(path[i-1]),point(path[i]),Color("#68dacb"),2,true)
	var labels:=[]
	for p in record.marks:
		var pos:=point(p)
		var c:=Color("#ffcc73") if p[2]!="撤离" else Color("#72ff83")
		draw_circle(pos,4,c)
		var at:=Vector2(clampf(pos.x+6,4,size.x-124),pos.y)
		for i in 16:
			if not labels.any(func(q):return absf(q.y-at.y)<18 and absf(q.x-at.x)<120): break
			at.y=wrapf(at.y+19,18,size.y-4)
		labels.append(at)
		draw_line(pos,at,Color(c,.5))
		draw_string(get_theme_default_font(),at,str(p[2]),HORIZONTAL_ALIGNMENT_LEFT,124,14,c)
