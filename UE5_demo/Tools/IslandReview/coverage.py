"""Build district, entrance and room ledgers from the data actually fed into Pack.write."""
from pathlib import Path
import ast,csv,json,sys
from collections import defaultdict,Counter
from functools import lru_cache
from math import cos,sin,pi,hypot
from PIL import Image,ImageDraw,ImageFont

use={
 'entry':'居民入口','foyer':'门厅','flat':'楼梯两侧住宅','hotel':'酒店客房','high_flat':'大厦住宅',
 'office':'办公层','conference':'会议层','studio':'工作室','lounge':'休息阅读','exhibit':'展厅',
 'clinic':'诊疗','books':'书店与阅览','food':'餐饮','store':'街坊零售','salon':'理发',
 'workshop':'工坊','dispatch':'调度','screens':'机房','lodge':'林地住宿','vacant':'空置宅',
 'retail':'商业展售','transit':'乘客服务','departures':'候机','spa':'浴场更衣','cloister':'礼堂',
}
objects={
 'flatfile':'平铺图档柜与卷图架',
 'suite_front':'套房入口','office_front':'玻璃分隔与门厅','reading_front':'半墙采光隔间',
 'desk':'双排工作台','pair':'两人工位','library':'阅览桌与书架','bookcase':'书架','shop':'双面货架',
 'kitchen':'厨房吧台','crates':'周转箱','suite':'大厦套间','screened':'隔断办公室',
 'dorm':'床头与收纳','machine':'钳工工作台','vanity':'盥洗台','reception':'接待台',
 'parlour':'沙发与茶几','sofa':'沙发','gallery':'展柜','pew':'长椅','lockers':'更衣柜',
 'bench':'候车连椅','cafe':'餐桌','huddle':'洽谈桌','boxroom':'储物架','conference':'玻璃会议室',
 'unit0':'餐区、横床卧室','unit1':'书桌、纵床卧室','unit2':'书桌、横床卧室','unit3':'餐区、纵床卧室',
 'unit4':'临街次卧、主卧','unit5':'独立书房、主卧',
 'cad':'双屏制图台','project':'带隔间的设计室','files':'档案室','printer':'复印室','pods':'隔音工位',
 'scale_model':'沙盘展示','training':'培训室','session':'协作会议桌','engineering':'隔屏工作岛','server':'机房',
 'security':'警务值班','brief':'简报室','radar':'雷达室','shift':'轮值室','equipment':'装备室',
 'consult':'问诊与检查室','supply':'供应室','physio':'康复室','catalogue':'典藏室',
 'draft_bay':'图纸墙与吊顶','sales_bay':'客户服务隔间','code_bay':'开发室屏墙','review_bay':'评审室',
 'welcome_bay':'接待背墙与衣柜','waiting_bay':'等候区格栅','refectory':'餐具间',
 'mission':'调度室','radio':'通讯室','pharmacy':'药房','ward':'病房','nurse':'护士站','triage':'分诊',
 'suite_front':'套间移门','office_front':'办公区玻璃门','reading_front':'阅览或档案区入口',
 'folio':'档案边柜','buffet':'会议茶水台','checkbench':'图纸校对架','flatfile':'平面图纸柜',
 'client':'客户接待','draft':'制图室','quiet':'安静工作间','study':'自习室','diner':'小餐厅','tea':'茶室'
}
names={
 'bank_bush':'坡脚灌木','bank_rock':'风化露岩','bank_tuft':'路边草丛','understorey':'墓地林下植被',
 'suite_front':'套房通道门洞','office_front':'办公通道门洞','reading_front':'半隔间通道门洞',
 'partition_panel':'走道分隔扇','room_sign':'门牌组','row_shallot':'葱畦行','row_greens':'叶菜行',
 'grate':'雨水篦子','central_plant':'屋面空调机组','roof_pump':'屋面热泵','roof_tank':'屋面储水罐',
 'plant_detail':'屋面设备格栅与接头',
 'recessed_wall':'窗墙模块','sill':'外挑窗台组','inner_sash':'内窗套组','gallery':'木廊与检修平台',
 'balcony':'低窗阳台','entry':'门廊','tower':'幕墙层','roof':'挑檐组','pine_shop':'松岭店面',
 'cabinet':'柜体','trestle':'原桌架组','chair':'原座椅组','table':'桌下连接件','workstation':'原工作台',
 'streetlight':'街灯','container':'货柜','avenue':'大道路缘段组','street':'聚落路缘段组',
 'verge':'野外路肩段组','pass':'山路段组','pine':'松岭街段组','village_market':'乡镇公建',
 'village_shop':'商住楼','village_home':'乡村住宅','village_farm':'农棚','yard':'院界组',
 'yard_detail':'院界细部','approach':'门前接道','porch':'门廊细部','spindles':'栏杆组','windbreak':'遮阳棚',
 'courtyard':'庭院布置','lattice':'开口格栅','task_lights':'村镇灯组','village_interior':'乡镇室内底层',
 'residential_unit':'独立住宅单元','interior_detail':'室内近景构件组','country_home':'村屋布置',
 'farm_tools':'农棚工具组','upstairs':'店铺楼上布置','burial':'乱葬岗构件组','kiln':'窑场构件组'
}
names.update({'trade_'+str(i):s for i,s in enumerate('山货柜区 海产洗售区 客运座椅 木作台 面包柜台 日用货架 茶座 维修台'.split())})
names.update({'public_'+k:v+'侧间' for k,v in {**use,**objects}.items()})
names.update({'room_'+k:v+'组' for k,v in {**use,**objects}.items()})
names.update({'room_return':'双面隔墙','department_corner':'隔墙转角柱','door_controls':'门禁和开关',
              'mullion':'玻璃竖梃','weather_door':'门口挡雨板','department_wing':'分翼隔断'})
def write(file,fields,rows):
    with file.open('w',encoding='utf-8-sig',newline='') as stream:
        w=csv.writer(stream)
        w.writerow(fields)
        w.writerows(rows)
def coverage(bundle,data,out,font):
    out.mkdir(parents=True,exist_ok=True)
    def read(fn):
        return list(csv.DictReader((bundle/fn).open(encoding='utf-8-sig'),delimiter='\t'))
    instances=read('instances.tsv')
    rooms=read('rooms.tsv')
    lots=read('parcels.tsv')
    towns=read('villages.tsv')
    if (bundle/'boroughs.tsv').exists():
        survey=read('boroughs.tsv')
        sentries=read('duty.tsv')
        fittings=read('streets.tsv')
        addresses={int(r['district']):r['name'] for r in survey if r['role']=='4'}
        addresses[0]='北铸总局'
        street_rows=[]
        for place in [dict(door='44',name=addresses[0],district=0)]+survey:
            key=place['door']
            crew=Counter(q['role'] for q in sentries if q['door']==key)
            equipment=Counter(q['asset'] for q in fittings if q['door']==key)
            parking='总局原车位 2' if key=='44' else '专用车场 3' if key=='2311' else '路侧 1' if crew['0'] else ''
            street_rows.append([addresses[int(place['district'])],key,place['name'],
              *[place.get(k,'') for k in ('x','y','z','yaw')], '原门' if key=='44' else equipment['entrance_leaf'],
              crew['1'],crew['2'],crew['3'],crew['4'],parking,equipment['evergreen'],equipment['gate_fence'],equipment['duty_booth']])
        write(out/'警务和生活街.csv','所属警局 门牌 地点 楼心X米 楼心Y米 标高米 正门朝向度 活动门 门岗 值班台 过路人 上机顾客 警车 常绿灌木组 门前围栏段 岗亭'.split(),street_rows)
        bysite=defaultdict(list)
        for person in read('roster.tsv'):
            bysite[int(person['door']),int(person['level'])].append(person)
        labels=dict(zip('type mouse drawing receive listen discuss read break present file copy review'.split(),
                        '录入 校对 制图 接待 旁听 会议 阅读 休息 讲解 归档 复印 评图'.split()))
        groups=[]
        for job in json.loads((bundle/'jobs.json').read_text()):
            assigned=bysite[job['door'],job['level']]
            walls=Counter(q[0] for q in job['plan'])
            duties=Counter(labels[p['job']] for p in assigned)
            groups.append([job['door'],job['building'],job['level'],use[job['programme']],len(assigned),
                         *[walls[k] for k in ['corner','side','wing','front']],
                         '，'.join(k+' '+str(n) for k,n in duties.items())])
        write(out/'办公室分层表.csv','门牌 地址 楼层 用途 人数 双面围合 侧厅 分翼 局部分隔 岗位配置'.split(),groups)
    totals=Counter(r['family'] for r in instances)
    districts=defaultdict(Counter)
    addresses=defaultdict(Counter)
    for r in instances:districts[r['nearest_district']][r['family']]+=1
    records=[]
    for r in rooms:
        tags=ast.literal_eval(r['modules'])
        text=[]
        for item,x,y,a in tags:
            loc='右' if x>0 else '左'
            loc+=('前' if y<0 else '后') if abs(y)>.25 else ''
            text.append(loc+' '+objects.get(item,use.get(item,item)))
        n=r['name'].split('区')[0]+'区'
        count=addresses[n]
        count['楼层']+=1
        count['有新增布置']+=bool(tags)
        count['楼梯两侧单元']+=sum(q[0].startswith('unit') for q in tags)
        count['单址楼宇']+=int(r['level']==str(1))
        records.append([r['door'],r['name'],r['level'],use[r['use']],*map(lambda s:r[s],('x','y','z','replaced_records','placement_count')),
                        '  /  '.join(text) if text else '沿用原有布置'])
    write(out/'楼层清单.csv','门牌编号 地址 楼层 用途 楼心X米 楼心Y米 楼面Z米 撤下的原记录条数 布置组数 从入口看向室内'.split(),records)
    columns=[k for k in names if totals[k]]+sorted(totals.keys()-names.keys())
    head=['单址楼宇','楼层','有新增布置','楼梯两侧单元']
    table=[]
    for zone in sorted(districts.keys()|addresses.keys()):
        table.append([zone,*[addresses[zone][k] for k in head],*[districts[zone][k] for k in columns]])
    write(out/'按街区与资产族.csv',['门牌归属及就近统计',*head,*[names.get(k,k) for k in columns]],
          table+[['合计',*[sum(c) for c in list(zip(*table))[1:]]]])
    print('districts',len(table),'unused labels',totals.keys()-names.keys(),flush=True)
    byTown=defaultdict(list)
    for r in lots:byTown[int(r['town'])].append(r)
    rows=[]
    for serial,town in enumerate(towns,1):
        parcels=byTown[serial]
        c=Counter(r['type'] for r in parcels)
        z=[float(lot['z']) for lot in parcels]
        assert len(parcels)==int(town['建筑数'])
        rows.append([serial,town['地名'],town['横坐标（米）'],town['纵坐标（米）'],len(parcels),
                     *[c[k] for k in ('market','shop','home','farm')],round(min(z),2),round(max(z),2)])
    write(out/'聚落清单.csv','编号 村名 可达标记X米 可达标记Y米 栋数 公建 商住 住宅 农用 最低楼面米 最高楼面米'.split(),rows)
    write(out/'地块清单.csv','序号 村名 用途 X米 Y米 室内标高米 入口X米 入口Y米'.split(),
          [[i,towns[int(r['town'])-1]['地名'],{'market':'公建','home':'村屋','shop':'两层街屋','farm':'农棚'}[r['type']],
            *[round(float(r[k]),3) for k in ('x','y','z')],
            round(float(r['x'])+float(r['c'])*float(r['door'])+4*float(r['s']),3),
            round(float(r['y'])+float(r['s'])*float(r['door'])-4*float(r['c']),3)]
           for i,r in enumerate(lots,1)])
    raw={'total':totals,'districts':districts,'doors':addresses,'towns':rows,
         'programmes':Counter(r['use'] for r in rooms),
         'preserved':[[r['door'],r['level']] for r in rooms if not int(r['placement_count'])]}
    (out/'布置统计.json').write_text(json.dumps(raw,indent=1,ensure_ascii=False)+'\n')
    print('totals',totals,'doors',addresses,'preserved',raw['preserved'])
    siteplan(bundle,data,out,font,rows,lots)

def siteplan(bundle,data,out,font,rows,lots):
    @lru_cache
    def face(px):return ImageFont.truetype(str(font),px)
    margin=90
    size=1952
    canvas=Image.new('RGB',(size+180,size+418),'#0f2028')
    chart=Image.open(bundle/'Chart.png').convert('RGB').resize((size,size),Image.Resampling.LANCZOS)
    canvas.paste(chart,(margin,204))
    paint=ImageDraw.Draw(canvas,'RGBA')
    def label(x,y,s,h,c='#ebf4f1',anchor='la'):
        paint.text((x,y),s,font=face(h),fill=c,anchor=anchor)
    def point(x,y):return margin+(float(x)+1024)*size/4096,204+(float(y)+1024)*size/4096
    label(margin,42,'澜湾群岛    /    门牌、聚落与遗址',51)
    label(margin,120,f'{len(rows)} 处聚落     {len(lots)} 个扩建地块     数字对应聚落清单，使用游戏内可达标记的位置',26,'#acc8ca')
    doors=(data/'Lanwan/Doors.tsv').read_text(encoding='utf-8-sig').splitlines()[:243]
    for r in doors:
        x,y=point(*r.split('\t')[2:4])
        paint.rectangle((x-3,y-3,x+3,y+3),'#77c8f7')
    for lot in lots:
        x,y=point(lot['x'],lot['y'])
        paint.ellipse((x-3,y-3,x+3,y+3),'#f6bf6c')
    manifest=[(r[0],*point(r[2],r[3])) for r in rows]+[('甲',*point(-460,1322)),('乙',*point(2834,692))]
    used=[]
    for n,x,y in manifest[::-1]:
        def options():
            for radius in (34,56,78,104,127):
                for j in range(16):
                    u=x+cos((j+1)*pi/8)*radius;v=y+sin((j+1)*pi/8)*radius
                    if min(u-margin,margin+size-u,v-204,204+size-v)<21:continue
                    if any(hypot(u-i,v-j)<26 for _,i,j in manifest):continue
                    if not any(hypot(u-i,v-j)<52 for i,j in used):yield u,v
        u,v=next(options())
        used.append((u,v))
        col='#fcce81' if isinstance(n,int) else '#ff9f88'
        paint.line([x,y,u,v],col,3)
        paint.ellipse((u-19,v-19,u+19,v+19),'#17333e',col,2)
        label(u,v,str(n),20,col,'mm')
    for i in range(5):
        val=str(i*1024-1024)
        label(margin+i*size/4.,186,val,18,'#abc5c4','mm')
        label(47,204+i*size/4.,val,18,'#abc5c4','mm')
    for i,c,name in [(0,'#77c8f7','原有门牌'),(1,'#fcce81','扩建地块'),(2,'#ff9f88','甲 · 松鸦岭乱葬岗'),(3.67,'#ff9f88','乙 · 东岸窑场废墟')]:
        x=margin+244*i
        paint.rectangle((x,size+268,x+21,size+289),c)
        label(x+36,size+257,name,26)
    label(margin,size+322,'游戏坐标以米计　X 向右，Y 向下。聚落标记取首栋建筑门外可通行点，与地块中心有偏移。',24,'#b7ceca')
    x=margin+size-500*size/4096
    paint.line((x,size+282,x+500*size/4096,size+282),'#edf5e9',5)
    label(x+115,size+248,'500 m',24,'#e8f0e8','mm')
    canvas.save(out/'聚落总图.jpg',quality=93,subsampling=0)
if __name__=='__main__':
    coverage(*map(Path,sys.argv[1:]))
