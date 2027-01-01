"""Businesses, building groups and civic uses on inter-district roads.

The original survey keeps ownership of site numbers below 11000. Within
the new stretch each apron has ten permanent address slots. No additional
eating place or shop can shadow the older mall desks or the pearl stall.
"""
from pathlib import Path
from collections import Counter,defaultdict,deque
import random,sys
from caravan import lots,record
from districts import DIST

# Visible local shop signs use a two-character maker name at the left,
# followed by the actual trade. Each register entry also indexes its ward.
DEPARTMENTS={
    # Counter code, painted text, category, interpretation, open/close
    'bake':('面包房','cafe','baker',5,18),
    'noodle':('面馆','restaurant','cook',6,21),
    'tea':('茶室','cafe','coffee',8,19),
    'coffee':('咖啡','cafe','coffee',6,20),
    'soup':('汤铺','restaurant','cook',6,22),
    'grill':('烤肉','restaurant','grill',11,23),
    'meal':('小食堂','restaurant','cook',6,21),
    'fresh':('果蔬店','market','fresh',6,19),
    'fish':('鱼市','market','fish',5,17),
    'smoke':('鱼干铺','market','fish',7,19),
    'dairy':('乳品站','store','milk',5,17),
    'preserve':('果酱店','store','fresh',8,18),
    'provision':('杂货铺','shop','grocer',6,23),
    'supplies':('补给站','store','grocer',0,24),
    'repair':('维修行','shop','iron',7,19),
    'salvage':('旧货栈','shop','parts',9,18),
    'tool':('五金店','store','iron',7,18),
    'tyre':('轮胎行','shop','wheel',7,22),
    'seed':('种子铺','store','plant',7,17),
    'floral':('花室','shop','plant',8,20),
    'book':('旧书屋','library','book',9,20),
    'record':('唱片行','shop','music',11,22),
    'design':('画材店','shop','studio',9,19),
    'sew':('裁缝店','shop','loom',9,18),
    'basket':('藤编社','shop','basket',8,18),
    'post':('邮站','station','post',7,19),
    'medical':('急救站','clinic','aid',0,24),
    'pharma':('药房','clinic','aid',7,21),
    'toy':('玩具屋','shop','toy',9,20),
    'camera':('相机店','shop','camera',9,18),
    'climb':('登山行','shop','climb',6,18),
    'tackle':('钓具店','shop','tackle',5,19),
    'oars':('艇具店','shop','boat',7,18),
    'dive':('潜水店','shop','dive',8,18),
    'sail':('帆布行','shop','loom',7,18),
    'pearl':('珠饰铺','shop','jewel',9,19),
    'kiln':('陶器行','shop','kiln',10,18),
}
SUPPORT={
    # No invisible point of sale. Every other house has a local use.
    'watch':('值守屋 轮班房 巡护所 守望室','station'),
    'tanks':('泵房 水务间 管线所 机务站','utility'),
    'forge':('钣金间 工具房 车架厂 联合机修间','factory'),
    'cargo':('转运库 理货间 货站 周转仓','warehouse'),
    'store':('杂物间 工具库 储备房 堆栈','warehouse'),
    'timber':('小木场 木作间 门窗厂 刨料坊','factory'),
    'boats':('船板工坊 修艇间 划桨作坊 船具间','factory'),
    'nets':('织网间 补帆工坊 缆索坊 染布间','workshop'),
    'garden':('苗圃 花房 育种室 绿植工坊','workshop'),
    'packer':('装箱间 收货棚 分拣间 包装作坊','warehouse'),
    'grain':('麦仓 种粮库 粮行 磨谷间','warehouse'),
    'office':('测绘所 调度楼 核算室 驻地办事处','office'),
    'radio':('电台 讯号所 气象哨 中继站','station'),
    'archive':('资料室 公路档案室 读书室 地图室','library'),
    'artist':('画室 制图间 陶绘工坊 写生室','workshop'),
    'sleep':('轮班宿舍 值班公寓 工班寝室 守夜人家','home'),
    'loft':('阁楼寓所 阶梯公寓 合居楼 叠院','home'),
    'villa':('庭院别墅 坡地小筑 花园宅 望景宅','home'),
    'home':('人家 宅院 新居 小院 老宅 小筑 苑 里 寓所 庭院','home'),
    'family':('宅邸 家园 里弄 合院 庭居 宅院 大院 院落','home'),
    'cottage':('小屋 平房 板屋 边屋 守林屋 隐舍 民居','home'),
    'music':('乐器工房 小录音室 排练室 乐社','workshop'),
}
# Different economies in the mountain corridors, lowland farms, port,
# commercial approaches and the succession of small tropical settlements.
CHOICES={
    'alpine':('bake climb soup camera medical provision coffee meal post repair tea supplies',
              'watch timber radio archive tanks sleep store artist forge office'),
    'ridge':('climb climb tool medical supplies soup bake coffee post tea provision repair',
             'watch radio watch store timber sleep sleep tanks archive office'),
    'timber':('tool repair preserve fresh bake coffee soup climb post tyre medical',
              'timber forge timber cargo packer garden watch sleep'),
    'polder':('dairy seed bake fresh floral coffee tea preserve tool basket meal pharma tyre provision',
              'grain garden packer cargo tanks grain garden timber nets'),
    'flats':('tool tyre repair meal basket fresh post provision soup preserve dairy medical',
             'grain cargo forge timber packer garden tanks store'),
    'reed':('basket tackle fish fresh medical noodle tea seed pharma oars bake floral smoke',
            'nets packer tanks boats garden watch store timber'),
    'city':('book coffee bake record design toy camera post pharma floral noodle coffee sew grill tea',
            'office archive artist music garden office artist tanks'),
    'port':('tyre tool repair meal coffee soup salvage provision grill post supplies medical tackle',
            'forge cargo office tanks boats cargo watch radio nets sleep'),
    'seaside':('oars tackle dive coffee grill fish medical sail provision post pearl bake smoke',
               'boats nets packer garden watch nets boats artist radio'),
    'garden':('floral fresh basket preserve tea bake coffee provision seed kiln pharma book',
              'garden packer tanks timber artist archive garden nets'),
    'lagoon':('dive tackle pearl sail smoke basket coffee fish repair fresh tea kiln',
              'boats nets nets watch artist garden cargo radio packer'),
    'headland':('tackle oars tool supplies sail smoke tea medical post book coffee camera',
                'watch nets radio boats artist tanks archive store'),
    'northpier':('tackle sail post supplies coffee repair soup fish tool bake camera',
                 'watch radio boats nets office timber cargo forge'),
}
ECONOMY={
    15:'alpine',16:'alpine',17:'timber',18:'timber',19:'alpine',20:'ridge',21:'ridge',22:'ridge',
    23:'polder',24:'flats',25:'polder',26:'flats',27:'flats',28:'polder',29:'reed',30:'reed',
    31:'city',32:'city',33:'city',34:'city',35:'city',36:'city',37:'port',38:'port',39:'port',40:'port',
    41:'seaside',42:'lagoon',43:'garden',44:'seaside',45:'seaside',46:'lagoon',47:'headland',
    48:'lagoon',49:'headland',50:'lagoon',51:'garden',52:'seaside',53:'headland',54:'headland',55:'garden',
    **{q:'northpier' for q in range(56,65)}
}
SCENES={
    '18_22':('ridge','climb medical soup camera coffee supplies post tea'),
    '17_20':('timber','repair climb tool bake tea'),
    '19_21':('alpine','coffee camera book climb medical'),
    '27_30':('flats','dairy tyre bake seed medical tool meal post fresh basket'),
    '28_30':('reed','seed coffee fish tackle medical'),
    'oyster':('seaside','supplies fresh coffee post tackle oars grill dive'),
    'basalt':('garden','provision basket tea repair fresh kiln'),
    '36_32':('city','coffee tyre record design bake pharma book'),
    '31_38':('port','repair coffee tyre post soup tool meal'),
    '38_39':('port','salvage supplies tyre tool medical grill'),
    '32_40':('city','tyre record coffee camera book'),
    '53_54':('headland','camera tackle supplies sail post coffee medical book dive'),
    'whaletip':('headland','camera tea medical book coffee'),
}
# The building skin and interior brief are independent. A group shares
# regional materials without repeating a complete house on the next lot.
RESIDENTIAL={
 'N':'pine alpine lodge slate brick timber row weather',
 'W':'ochre orchard brick winery timber school row slate',
 'E':'brick row loft modern terra school villa hall precast tower reef',
 'S':'pier tropic shell stilt villa palapa reef modern orchard hut',
}
RETAIL={
 'N':'pine timber kiosk alpine brick weather lodge',
 'W':'winery kiosk orchard brick timber ochre',
 'E':'terra shop brick loft hall modern reef row',
 'S':'pier shell tropic shop kiosk palapa reef stilt',
}
OUTBUILDINGS={
 'N':'timber alpine station slate weather pine',
 'W':'rust brick timber orchard harbor precast',
 'E':'loft precast station brick harbor rust row',
 'S':'rust pier reef timber stilt harbor',
}
LABELS={
    'N':'林泉 雪松 岩桥 白岭 赤杉 松溪 风哨 石泉 林场 云阶 山脚 木门 山脊 星火 鹿角 桂坡 雾灯 松塔 北泉 山雀 暖炉 石路 峡口 山雨 青崖 山窗 风谷 清溪 松林 山亭',
    'W':'柳堤 麦田 青石 谷仓 梨花 风车 金穗 白苇 水湾 丰谷 果园 稻田 桥头 南坡 双柳 杏林 河口 绿洲 青田 荷塘 金风 西园 风井 泥岸 水桥 蜂房 苗圃 溪田 田舍 丰收',
    'E':'砖厂 银湾 桥头 晚灯 金桥 旧港 帆楼 电车 夜市 白塔 金帆 蓝湾 半岛 南街 海灯 晴窗 白楼 书院 仓桥 星港 东门 榕荫 茶街 红砖 南园 风帆 旧街 码头 新潮 长堤',
    'S':'蓝湾 月沙 望海 榕荫 珍珠 礁石 岛西 金椰 贝壳 椰林 海风 椰港 灯塔 白帆 海星 鸥湾 红树林 银沙 珊瑚 日光 海螺 花岛 青礁 海月 榕湾 远帆 海门 浅滩 天涯 白浪 暖沙 海鸟 灯船 叶帆 南风 沙洲 鱼港 潮口 岩岸 绿岛 海岛 青岬',
}
COTTAGES={
    'N':'松梁 雪线 灰岩 木栅 伐木场 旧坡 岩脊 松叶 北坡 流溪 雪原 星光 粗石 溪上 白桦 鹿径 石阶 落雪 旧道 清泉 山谷 冬栖 山腰 棕梁',
    'W':'牧歌 磨坊 排涝渠 堤上 水塘 谷场 藤架 农场 车站 枣树 田埂 石磨 土墙 铁犁 香草 苗田 风场 网棚 蒲草 渠口 岸边 牛铃 苇岸 西坡',
    'E':'门廊 电厂 东巷 窑口 高架 旧轨 滨道 印刷厂 铁路 轮渡 渔灯 长窗 梧桐 油画街 石墙 外港 南堤 旧桥 西郊 船台 风廊 白墙 雨廊 堤岸',
    'S':'木棉 海风 潮间 茅草 晚潮 风廊 风铃 夕照 落日 珊瑚礁 潟湖 东岬 芭蕉 贝滩 泉湾 板桥 海柳 芒果 椰壳 海藻 西岬 南岬 石湾 候鸟 观潮 鱼篓 月光 浪花 帆影 向阳 南坡 蛇湾',
}
HOME={j for j,(_,k) in SUPPORT.items() if k=='home'}

def serve(sequence):
    # First pick one or several stops on each road. Give preference to
    # the approach to a town, passing loops and the larger aprons. Keep a
    # few isolated huts available for weather, medicine and refreshments.
    links=defaultdict(list)
    for plot in sequence:links[plot.lot.link].append(plot)
    services={}
    for key,group in links.items():
        rng=random.Random(group[0].seed+903)
        economy=ECONOMY[group[0].ward]
        known=SCENES.get(key,('', ''))[1].split()
        density=.72 if economy=='city' else .526 if economy in ('port','seaside') else .423
        total=max(1,min(len(group),round((len(group)+.4)*density+rng.uniform(-.236,.413))))
        for j in range(total):
            lo,hi=[round(i*len(group)/total) for i in (j,j+1)]
            candidate=max(group[lo:hi],key=lambda c:
                .27*min(len(c.doors),3)+rng.random()+.33*(c.lot.use in ('works','market','high','block','fold')))
            first=[q for q in candidate.doors if q.side==0]
            if len(candidate.doors)>3 and rng.random()<.41:first=candidate.doors
            addr=max(first,key=lambda q: rng.random()-.438*(q.module=='S')+.421*(q.module=='M'))
            services[addr.key]=known[j] if j<len(known) else ''
            if candidate.lot.use in ('block','avenue','market','works') and rng.random()<.567:
                other=[b for b in candidate.doors if abs(b.x-addr.x)>13. and b.key!=addr.key]
                if other:services[rng.choice(other).key]=''
    return services

def assign(courts):
    jobs=serve(courts)
    recent=defaultdict(lambda:deque(maxlen=6))
    themes=defaultdict(lambda:deque(maxlen=4))
    names=set()
    kernels=defaultdict(lambda:deque(maxlen=12))
    shopjobs=defaultdict(lambda:deque(maxlen=5))
    for plot in courts:
        rng=random.Random(plot.seed+537)
        k=plot.ward
        coast=plot.coast
        link=plot.lot.link
        palette=SCENES.get(link,(ECONOMY[k],''))[0]
        trades,tools=[s.split() for s in CHOICES[palette]]
        app=plot.lot.use
        preferred=(['cottage','sleep','home'] if coast=='N' else ['cottage','home','home'] if coast=='W' else
                   ['loft','home','family'] if coast=='E' else ['home','cottage','cottage'])
        preferred+=['villa'] if k in (25,32,34,36,44,45,54) else ['family']
        if plot.lot.elevated:preferred+=['sleep','cottage']
        inside=set()
        # Select a common activity in this yard. Wings, residents' houses
        # and the pavement have a reason to be adjacent to one another.
        theme_jobs={
            'works':['forge','cargo','office'],'barn':['grain','packer','timber','forge'],
            'field':['garden','packer','grain'],'block':['office','artist','music','archive'],
            'lodge':['sleep','radio','watch'],'market':['packer','cargo','artist','nets'],
            'fish':['nets','boats','packer'] if coast=='S' else ['garden','timber','packer'],
            'high':['loft','family','office'],'avenue':['music','archive','office']}
        uses=theme_jobs.get(app,[])
        active=any(q.key in jobs for q in plot.doors)
        plot.tone=rng.choice(uses or (preferred if not active and rng.random()<.428 else tools))
        force=rng.choice(plot.doors).key
        for q in plot.doors:
            selling=q.key in jobs
            if selling:
                pool=[z for z in trades if z not in shopjobs[coast] and z not in inside]
                q.job=jobs[q.key] or rng.choice(pool or [z for z in trades if z not in inside])
                shopjobs[coast].append(q.job)
            else:
                tags=[t for t in tools if t not in inside]
                if q.key==force and plot.tone not in inside and plot.tone not in recent[coast]:
                    q.job=plot.tone
                else:
                    if q.module in 'ABC' and not q.side and coast=='E':preferred+=['loft']
                    support=rng.random()<(.7 if not active and len(plot.doors)==1 else .47 if q.side else .32)
                    pool=tags if support and tags else preferred
                    choices=[t for t in pool if t not in inside and t not in list(recent[coast])[-2:]]
                    q.job=rng.choice(choices or [t for t in pool if t not in inside] or tags or pool)
                if q.module in 'SHM' and q.job in ('loft','villa','family'):
                    q.job='home' if coast=='E' else 'cottage'
            inside.add(q.job)
            recent[coast].append(q.job)
            home=q.job in HOME
            outer=RESIDENTIAL if home else RETAIL if selling else OUTBUILDINGS
            fabrics=outer[coast].split()
            if q.job=='villa':fabrics=['villa','lodge','tropic'] if coast=='S' else ['modern','villa','orchard']
            if q.job in ('forge','boats','cargo','tanks','tyre'):
                fabrics=['precast','rust','harbor','timber','loft','station'] if coast!='N' else ['station','slate','timber','weather']
            if q.job in ('medical','pharma'):fabrics=['weather','hall','school']
            q.coat=rng.choice([v for v in fabrics if v not in themes[coast]] or fabrics)
            themes[coast].append(q.coat)
            q.plan=rng.randrange(24)
            q.theme=rng.randrange(9)
            if not q.side and q.module in 'ABCL':
                if home or q.job in ('office','archive','artist','watch','music'):
                    q.floors=rng.choice((2,2,3,4) if coast=='E' else (1,2,2,3))
                    if q.job=='loft':q.floors=max(2,q.floors)
                elif selling:q.floors=rng.choice((1,1,2,3) if coast=='E' else (1,1,1,2))
                elif q.job in ('cargo','timber','forge','boats','grain','nets'):q.floors=1+(rng.random()<.26)
            stems=LABELS[coast].split()
            if not selling:stems+=COTTAGES[coast].split()
            rng.shuffle(stems)
            options=[s for s in stems if s not in kernels[coast]]+stems
            endings=[DEPARTMENTS[q.job][0]] if selling else SUPPORT[q.job][0].split()
            rng.shuffle(endings)
            choices=[(stem,suffix) for stem in options for suffix in endings if
                     stem[-1]!=suffix[0] and stem+suffix not in names and not set(stem)&set(suffix)]
            if not choices:
                choices=[(stem,suffix) for stem in options for suffix in endings if
                         stem+suffix not in names and stem[-1]!=suffix[0]]
            assert choices,(plot.label,q.job)
            root,text=choices[0]
            kernels[coast].append(root)
            q.title=root+text
            q.sign=q.title if selling else ''
            names.add(q.title)
            q.circuit=palette
    # Keep identical plans out of the same drive, even for two cottages
    # with different paint. Resolve ties without rerolling the programme,
    # changing the address ledger or disturbing subsequent service names.
    configurations=set()
    recent_layouts=defaultdict(lambda:deque(maxlen=9))
    for plot in courts:
        run=recent_layouts[plot.lot.link]
        for h in plot.doors:
            use='cabin' if h.job in HOME and h.module in 'SHM' else 'family' if h.job in HOME else h.job
            for delta in range(216):
                plan=(h.plan+7*delta)%24
                hue=(h.theme+delta//24)%9
                shell=(h.module,h.floors,h.entry,h.coat,plan,hue,h.job)
                pattern=(use,h.module,h.floors,h.entry,plan%4,plan%3,hue%2)
                if shell not in configurations and pattern not in run:
                    configurations.add(shell)
                    run.append(pattern)
                    h.plan=plan;h.theme=hue
                    break
            else:raise ValueError(('no distinct plan',plot.label,h.key))
    return courts

def schedule(selection,out):
    courts=assign(lots(selection))
    homes=[b for village in courts for b in village.doors]
    record(courts,out)
    with (out/'register.tsv').open('w',encoding='utf8') as f:
        for a in homes:
            print(a.key,a.lot.slug,a.region.name,a.module,a.circuit,a.job,a.coat,a.title,a.floors,
                  a.plan,a.theme,int(bool(a.sign)),sep='\t',file=f)
    lit=[a for a in homes if a.job in DEPARTMENTS]
    print('active',len(lit),'links',len({a.lot.link for a in lit}),'print',len(set(''.join(a.sign for a in homes))))
    print('trade',Counter(a.job for a in lit))
    print('others',Counter(a.job for a in homes if not a.sign))
    print('levels',sum(a.floors for a in homes),Counter(a.floors for a in homes))
    print('distinct',len({(a.module,a.coat,a.job,a.plan,a.theme,a.entry,a.floors) for a in homes}))

if __name__=='__main__':schedule(*map(Path,sys.argv[1:]))
