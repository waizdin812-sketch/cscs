"""Local addresses for the four shores.

Two merchants whose goods belong on this street plus a group of households.
The shop, its workroom and the flat upstairs keep a single public address.
A counter and its employee each have their own non-public key. The military
island has a different directory and does not participate in this survey.
"""
from dataclasses import dataclass
from districts import DIST

@dataclass(frozen=True)
class Trade:
    title:str
    craft:str
    jacket:str
    levels:int
    opens:int
    closes:int

@dataclass(frozen=True)
class Quarter:
    main:Trade
    other:Trade
    skyline:str
    homes:tuple
    numbers:int
    gardens:str

def stall(title,craft,jacket,n=1,start=7,end=20):
    return Trade(title,craft,jacket,n,start,end)

# Each line is in district order. Storeys are counted above the pavement.
# Homes are specified with a roof profile / floor plan and a storey range.
blocks=[
# Jifeng. The pass has workshops; the back of the valley has very few doors.
(stall('松针面包房','bake','lodge',2,5,15),stall('初雪邮务所','post','slate',2,8,17),
 '村','pine:pine:2 brick:mill:2 lodge:loft:2 alpine:glen:1 pine:mill:2',7,'needle'),
(stall('雪线登山修配','climb','pine',2,6,19),stall('松关热汤屋','noodle','alpine',1,5,22),
 '驿','slate:loft:2 alpine:glen:1 brick:pine:2 lodge:pine:3',5,'needle'),
(stall('溪轮果酱铺','preserve','orchard',1,8,17),stall('细叶茶室','tea','lodge',2,7,19),
 '村','pine:mill:2 orchard:glen:1 slate:pine:2 alpine:mill:1',6,'brook'),
(stall('锯口五金','tool','timber',1,6,18),stall('火车头烤肉馆','grill','brick',2,11,23),
 '场','timber:mill:1 pine:glen:1 row:loft:2 brick:pine:3',5,'woodlot'),
(stall('镜湖相机行','camera','slate',2,8,18),stall('夜航咖啡','coffee','lodge',2,8,23),
 '湖','alpine:pine:2 lodge:loft:2 alpine:glen:1 pine:mill:2',4,'brook'),
(stall('岩庭绳具铺','climb','row',2,7,19),stall('矿工旧物店','salvage','timber',1,9,15),
 '场','rust:yard:1 row:pine:2 precast:loft:3 slate:glen:1',4,'stone'),
(stall('南天书店','book','alpine',2,10,23),stall('山顶热可可','coffee','pine',1,11,23),
 '驿','pine:glen:1 slate:loft:2 alpine:mill:1',3,'stone'),
(stall('最后一站补给所','provision','station',1,5,21),stall('风口炉火屋','soup','alpine',1,8,20),
 '岗','slate:glen:1 alpine:pine:1 station:yard:1',2,'stone'),
# Luzhou. Short farm lanes, mill yards, water towns and lower delta.
(stall('风语乳品店','dairy','orchard',2,6,17),stall('牧场皮具修补','sew','timber',1,7,16),
 '垄','ochre:farm:1 brick:mill:2 orchard:glen:1 timber:yard:1',6,'field'),
(stall('麦陇种子行','seed','ochre',1,5,18),stall('丰年烘焙坊','bake','brick',2,6,19),
 '垄','winery:farm:2 ochre:mill:1 brick:yard:1 orchard:pine:2',6,'grain'),
(stall('梨丘果酒行','cellar','winery',2,10,22),stall('青梨干果铺','preserve','orchard',1,7,18),
 '庄','orchard:farm:2 winery:mill:2 ochre:glen:1 brick:loft:2',6,'fruit'),
(stall('三河秤铺','scale','brick',2,6,18),stall('河埠鲜面铺','noodle','ochre',2,6,21),
 '埠','row:loft:3 pier:mill:2 brick:pine:3 winery:farm:2 ochre:glen:1',10,'canal'),
(stall('仓场机修','tool','precast',1,5,19),stall('货场小卖部','provision','brick',2,6,23),
 '场','precast:loft:3 row:mill:2 station:yard:1 brick:pine:2',7,'grain'),
(stall('柳岸药房','pharma','school',1,7,20),stall('田野花房','floral','orchard',1,8,17),
 '村','ochre:farm:1 orchard:pine:2 brick:glen:1 winery:mill:2',7,'brook'),
(stall('苇篓编作坊','basket','pier',1,6,16),stall('滩涂野外用品','camera','timber',1,7,17),
 '沼','shell:glen:1 stilt:mill:1 pier:farm:2',4,'lagoon'),
(stall('潮田粗盐行','scale','reef',1,5,16),stall('盐工海鲜锅','soup','rust',1,10,22),
 '滩','row:glen:1 rust:yard:1 pier:mill:2 brick:pine:2',6,'salt'),
# Longtide. The central districts are walkable city blocks. Nearer the
# freight line the building height falls and the yards become deeper.
(stall('潮心汇生鲜超市','fresh','modern',4,7,23),stall('末班车便当','noodle','pier',2,5,23),
 '桥','precast:pair:5 modern:terrace:6 row:loft:3 terra:pair:4 loft:studio:3 tower:lantern:8',15,'esplanade'),
(stall('云台家居馆','design','terra',5,10,21),stall('证券街花艺','floral','villa',3,8,19),
 '城','tower:lantern:10 modern:pair:7 villa:terrace:5 terra:studio:4 hall:pair:6 loft:loft:3',17,'plaza'),
(stall('学院旧书总店','book','brick',3,9,22),stall('暗房摄影行','camera','loft',2,10,20),
 '校','school:pair:4 brick:studio:3 loft:loft:3 row:pine:2 terra:terrace:4 precast:pair:5',14,'campus'),
(stall('榕庭玩具百货','toy','school',4,9,21),stall('小榕街面包铺','bake','tropic',2,6,19),
 '庭','modern:terrace:5 precast:pair:6 school:pine:3 terra:studio:4 reef:loft:3',15,'garden'),
(stall('幕间唱片店','record','loft',3,12,23),stall('灯街炭烤店','grill','row',2,16,24),
 '街','row:loft:2 brick:studio:3 terra:pair:4 modern:terrace:6 pier:mill:2',16,'night'),
(stall('银湾裁缝社','sew','villa',3,9,20),stall('帆港手冲店','coffee','modern',2,6,22),
 '湾','villa:terrace:3 modern:lantern:6 terra:pair:5 reef:studio:3 tropic:mill:2',12,'plaza'),
(stall('旧砖陶艺社','kiln','brick',2,9,18),stall('青砖旧家具行','design','loft',2,9,20),
 '坊','brick:studio:3 loft:loft:3 row:mill:2 precast:pair:4 rust:yard:1',12,'campus'),
(stall('东坞机电铺','tool','harbor',2,6,19),stall('老船台鱼馆','soup','pier',2,11,23),
 '坞','precast:pair:5 harbor:yard:1 loft:studio:3 row:loft:2 station:mill:1',10,'freight'),
(stall('轨岸劳保行','provision','station',2,5,22),stall('铁港杂货仓','salvage','rust',1,6,17),
 '场','brick:pair:4 precast:loft:3 station:yard:1 row:pine:3 harbor:yard:1',9,'freight'),
(stall('九街轮胎铺','tyre','rust',1,8,21),stall('炉湾寄件处','post','precast',2,7,19),
 '街','row:studio:2 brick:pair:4 loft:loft:3 rust:yard:1 precast:terrace:4',11,'freight'),
# Moonshoal. Keep the low skylines on the sandy spits and the volcanic
# settlements clustered behind windbreaks. The main ferry towns have flats.
(stall('椰渡清晨鱼行','fish','pier',1,4,14),stall('港口寄存与包裹','post','tropic',2,6,20),
 '埠','stilt:mill:1 shell:glen:1 pier:loft:2 tropic:pine:2',7,'esplanade'),
(stall('南珠银工房','pearl','tropic',2,9,19),stall('贝农渔具行','tackle','pier',1,5,16),
 '湾','pier:mill:2 shell:glen:1 stilt:farm:1 ochre:pine:2',6,'lagoon'),
(stall('榕港诊所','pharma','reef',2,7,21),stall('镇中杂货铺','fresh','school',2,6,20),
 '庭','tropic:pair:3 school:studio:2 pier:mill:2 reef:terrace:4 shell:glen:1',11,'garden'),
(stall('月湾帆具行','sail','tropic',2,7,18),stall('椰风茶座','tea','shell',1,8,22),
 '湾','villa:terrace:2 tropic:pine:2 shell:mill:1 pier:glen:1',5,'esplanade'),
(stall('白帆艇用机油行','tool','harbor',1,6,17),stall('帆影冰饮店','coffee','tropic',2,9,22),
 '坞','pier:farm:2 reef:studio:2 shell:glen:1 tropic:pine:2',5,'freight'),
(stall('青礁潜具行','dive','reef',1,6,18),stall('潮线海产铺','fish','stilt',1,5,15),
 '滩','palapa:glen:1 stilt:mill:1 pier:farm:1 shell:pine:2',5,'lagoon'),
(stall('守塔人邮局','post','slate',2,8,17),stall('海崖观景茶馆','tea','pier',1,7,19),
 '岗','reef:mill:2 slate:glen:1 tropic:pine:2',3,'stone'),
(stall('落潮熏鱼铺','smoke','stilt',1,5,16),stall('鸥沙竹篓行','basket','palapa',1,7,17),
 '滩','pier:farm:1 palapa:glen:1 stilt:mill:1',4,'lagoon'),
(stall('风针翼具修配','sail','timber',1,7,18),stall('望风小食店','coffee','shell',1,7,20),
 '营','timber:glen:1 stilt:mill:2 pier:pine:1',4,'stone'),
(stall('螺纹街潜水用品','dive','pier',1,6,18),stall('礁湖工艺店','pearl','palapa',1,8,19),
 '滩','stilt:mill:1 shell:glen:1 palapa:farm:1',3,'lagoon'),
(stall('绳港钩网行','tackle','timber',1,5,17),stall('椰纤织物铺','sew','stilt',1,8,16),
 '埠','pier:mill:2 timber:farm:1 stilt:glen:1 shell:pine:1',6,'canal'),
(stall('岬门海员用品','provision','reef',2,6,23),stall('货港补胎店','tyre','station',1,5,19),
 '坞','loft:studio:2 harbor:yard:1 reef:pair:3 stilt:mill:2 precast:pine:2',8,'freight'),
(stall('鲸脊望远镜行','camera','slate',1,6,15),stall('海鸟野外补给','provision','reef',1,8,17),
 '岗','reef:glen:1 slate:mill:1',2,'stone'),
(stall('热泉陶场','kiln','reef',1,8,19),stall('山庄茶寮','tea','tropic',2,7,21),
 '山','slate:mill:2 reef:pine:2 villa:terrace:2 shell:glen:1',5,'garden'),
(stall('流灯彩纸铺','basket','pier',2,12,23),stall('灯船巷烧烤','grill','stilt',1,14,24),
 '街','stilt:mill:2 shell:glen:1 pier:loft:2 tropic:pine:2',7,'night'),
# Detached northern shores. One settlement per navigable islet.
(stall('雁翎篷帆修补','sail','row',1,6,17),stall('芒草杂粮铺','seed','ochre',1,7,18),
 '滩','timber:mill:1 brick:pine:2 row:glen:1',4,'field'),
(stall('筛贝蚝行','fish','slate',1,5,15),stall('贝篓腌渍房','smoke','pier',1,7,16),
 '埠','row:loft:2 pier:glen:1 ochre:mill:1',5,'lagoon'),
(stall('暮角航海图书社','book','slate',2,8,17),stall('引水员渔具店','tackle','pine',1,6,16),
 '岗','pine:glen:1 alpine:mill:2 slate:pine:2',3,'stone'),
(stall('石砧旧机电行','salvage','station',1,6,17),stall('汽笛食堂','noodle','row',2,6,22),
 '场','precast:loft:3 row:mill:2 brick:pine:2 station:yard:1',6,'freight'),
(stall('海松石炉面包','bake','pine',1,6,17),stall('水獭补给所','provision','lodge',1,7,18),
 '湾','timber:mill:1 pine:glen:1 alpine:pine:2',3,'needle'),
(stall('浮灯街精密衡器','scale','station',1,7,18),stall('船工热饮铺','coffee','pier',2,6,21),
 '坞','pier:mill:2 precast:loft:2 loft:studio:3 harbor:yard:1',5,'canal'),
(stall('砾港速运','post','precast',2,6,19),stall('北门路便民店','fresh','row',2,6,23),
 '埠','row:loft:2 precast:pair:3 brick:studio:2 pier:glen:1',6,'freight'),
(stall('凫湾野外药房','pharma','alpine',1,8,17),stall('雾岬干货铺','smoke','timber',1,7,17),
 '岗','slate:pine:2 pine:mill:1 lodge:glen:1',3,'needle'),
(stall('星塔山地装备','climb','pine',1,6,20),stall('寒松热汤房','soup','lodge',1,11,22),
 '营','pine:glen:1 alpine:mill:2 slate:glen:1',3,'stone'),
]

QUARTERS={}
for k,(leading,companion,skyline,homes,count,leaf) in enumerate(blocks,15):
    kit=tuple((skin,purpose,int(rise)) for skin,purpose,rise in (spec.split(':') for spec in homes.split()))
    QUARTERS[k]=Quarter(leading,companion,skyline,kit,count,leaf)
assert set(QUARTERS)==set(range(15,65))
assert len({t.title for b in QUARTERS.values() for t in (b.main,b.other)})==100
assert all(b.numbers>=2 and DIST[key].name for key,b in QUARTERS.items())
