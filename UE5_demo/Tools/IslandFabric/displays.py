"""Original island intranet screens, instrument labels and key legends.
Six rows of four 16:9 panels plus a legend strip. Keep separate from house numbers.
"""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
from math import cos,sin,pi
import sys

room_signs=('制图室','项目评审','资料室','会议室','设备间','阅览室',
            '接待室','茶水间','业务厅','工作区','候车室','值班室')
goods=('本地鲜果','近岸海产','面包房','日用杂货','散装茶叶','维修配件')
def sticker(index):
    # Keep the keyboard glyphs and the signs in separate texel rectangles.
    if index<12:return 1638+index%2*204,1738+index//2*50,198,44
    return 1050+(index-12)*97,1738,91,44

# Keyboard layout shared with the cap geometry (key widths in 19 mm units).
def key_rows():
    return [
        [('Ctrl',1.5),('Fn',1),('Alt',1.5),('',6),('Alt',1.5),('Ctrl',1.5),('←',1),('↓',1),('→',1)],
        [('Shift',2.2)]+[(q,1) for q in 'ZXCVBNM,./']+[('Shift',1.8),('↑',1)],
        [('Caps',1.8)]+[(q,1) for q in "ASDFGHJKL;'"]+[('Enter',2.2)],
        [('Tab',1.5)]+[(q,1) for q in 'QWERTYUIOP[]']+[('\\',1.5)],
        [(q,1) for q in '\x601234567890-=']+[('Back',2)],
        [('Esc',1.5)]+[('F'+str(i),1) for i in range(1,13)]+[('Del',1.5)]]

def keyboard():
    for row,keys in enumerate(key_rows()):
        x=-sum(k for _,k in keys)*.5
        for j,(label,width) in enumerate(keys):
            yield row,j,x+width*.5,width,label
            x+=width

def atlas(path,font_path):
    out=Image.new('RGB',(2048,2048),'#0e171b')
    @lru_cache
    def font(size):return ImageFont.truetype(str(font_path),size)
    panels=[
        '渡轮班次','滨海工程','站点调度','访客登记','预约分诊','仓储盘点',
        '车间排班','信件','施工放样','每日账册','群岛航线','设备运行',
        '值班日历','街道档案','市政供水','客房管理','挂号窗口','销售清单',
        '海港潮汐','材料规格','林场分区','采购单','通行日志','休眠'
    ]
    places='黄莺 北铸 西岭 明湾 松岭 海峡 空港 鹭溪 竹梢 南风渡 乌桕 盐田'.split()
    actions='跟进 表单 归档 查询 报表 排序 打印 当前组'.split()
    for i,title in enumerate(panels):
        # Draw at twice the resolution so the actual game texture has legible edges.
        pic=Image.new('RGB',(1024,576))
        draw=ImageDraw.Draw(pic)
        def text(x,y,s,size=10,color=None,anchor='la'):
            draw.text((x*2,y*2),str(s),font=font(size*2),fill=color or ink,anchor=anchor)
        def box(x,y,w,h,color):
            draw.rectangle((x*2,y*2,(x+w)*2-1,(y+h)*2-1),color)
        def line(points,shade,width=1.):
            draw.line([(x*2,y*2) for x,y in points],shade,round(width*2),joint='curve')
        def dot(x,y,r,color):
            draw.ellipse(((x-r)*2,(y-r)*2,(x+r)*2,(y+r)*2),color)
        def place(j):return places[(j+3*i)%len(places)]
        dark=i in (1,2,6,8,10,11,14,18,20,23)
        bg,ink,cells,rule,muted=('#122333','#d6e9ea','#1d3346','#3c5263','#9fb7c6') if dark else (
            '#d7e0df','#142c42','#eef1eb','#c3cfcf','#536b79')
        accent=['#007777','#dc9755','#78cbbb','#1864a0','#147675','#956839'][i%6]
        if dark:accent=['#6fdfc7','#fcc777','#8abde0'][i%3]
        navy='#12293f'
        box(0,0,512,288,bg)
        if i==23:
            # Unused station in power save. No luminous desktop at an idle monitor.
            for j in range(288):
                v=int((1.-j/288)*15)
                box(0,j,512,1,(v+7,v+13,v+20))
        else:
            box(0,0,512,28,navy)
            line([(11,19),(17,9),(24,19),(30,9)],'#90d8d6',2)
            text(40,6,'澜湾  /  '+title,12,'#eef9fa')
            text(441,7,'LAN  •  '+str(1013+i),9,'#c4dbda')
            box(0,27,88,245,'#193447')
            text(10,37,'服务中心',10,'#afc9d3')
            for j,action in enumerate(actions):
                y=59+23*j
                if j==i%6:
                    box(3,y-3,85,19,'#315268')
                    box(3,y-3,3,19,'#a1e2d8')
                box(12,y+2,6,6,'#87afa9' if j!=i%6 else '#f6c87c')
                text(25,y,action,8,'#c7dade')
            box(0,270,512,18,'#0f202b')
            for j,c in enumerate(['#ddaa63','#70c49e','#95c5dd','#5479aa','#bb8c8a']):
                box(8+17*j,275,9,8,c)
            text(377,274,'澜湾内网       已连接',8,'#d8e8e7')
            text(100,37,title,15)
            text(331,43,place(0)+'分部       '+str(23+i*2)+'  项记录',9,muted)
            box(100,65,399,193,cells)
            if i in (1,2,8,10,14,19,20):
                if not dark:cells='#263e4b'
                box(100,65,399,193,cells)
                for s in range(17):
                    x=108+22*s
                    line([(x,70),(x,252)],rule,.5)
                for s in range(9):
                    y=73+21*s
                    line([(104,y),(494,y)],rule,.5)
                if i==8:
                    # A working plan laid out on the same stair and cross-aisle
                    # datum as the tower. Door swings are drawn in the clear.
                    def wall(x,y,X,Y):line([(x,y),(X,Y)],accent,2.5)
                    for y in (95,148,171,231):
                        wall(151,y,205,y)
                        wall(222,y,281,y)
                        wall(304,y,358,y)
                        wall(375,y,437,y)
                    for x in (151,252,328,437):
                        wall(x,95,x,148)
                        wall(x,171,x,231)
                    for x in (151,252,328,437):
                        for y in (95,148,171,231):box(x-2,y-2,5,5,'#e5edd5')
                    for s in (-1,1):
                        x=205 if s<0 else 375
                        for y,t in ((148,-1),(171,1)):
                            line([(x,y)]+[(x-s*16*cos(j*pi/24),y+t*16*sin(j*pi/24)) for j in range(13)]+[(x,y)],'#eceace',.8)
                    for y in (94,230):
                        for x in (163,229,261,303,339,407):wall(x,y,x+16,y)
                    for j in range(12):line([(273,114+2.6*j),(307,114+2.6*j)],muted,.55)
                    line([(290,141),(290,107),(277,107),(277,116)],'#e7af6b')
                    for x in (151,252,328,437):
                        line([(x,76),(x,92)],muted)
                        line([(x-4,87),(x+4,79)],muted)
                    line([(141,83),(447,83)],muted)
                    for x,label in ((189,'9 120'),(277,'6 720'),(368,'9 840')):text(x,69,label,9,ink)
                    for j,(x,y,s) in enumerate([(180,114,'工程制图'),(362,114,'项目评审'),(188,192,'设计室'),(367,192,'档案室')]):
                        text(x,y,s,10,ink)
                        text(x+5,y+12,'02-'+str(j+1).zfill(2),8,muted)
                    text(278,155,'疏散走道',8,muted)
                    text(295,240,'二层平面图    1 : 100',9,ink)
                elif i==19:
                    for j,t in enumerate(('龙骨','吸声板','栏杆','木饰面','压顶','铝边框')):
                        x=114+j%3*127
                        y=74+j//3*89
                        box(x,y,114,81,'#e1dfd7')
                        tone=('#8c877e','#b6b2a5','#527268','#b69361','#7b7e83','#87959a')[j]
                        box(x+5,y+5,104,45,tone)
                        for k in range(4+j):
                            line([(x+5+98*k/(4+j),y+5),(x+5+98*k/(4+j),y+50)],'#cec5b1',1.1)
                        text(x+6,y+55,t,10,'#163644')
                        text(x+7,y+68,'LW 0'+str(j+4),8,'#345162')
                elif i==1:
                    def iso(x,y,z):
                        return (277+(x-y)*1.64,153+(x+y)*.771-z*1.61)
                    for j in range(6):
                        u=j%3*32-44;v=j//3*30-27
                        h=[22,17,27,8,11,6][j]
                        for z in (0,h):
                            line([iso(u+x,v+y,z) for x,y in [(0,0),(28,0),(28,24),(0,24),(0,0)]],accent)
                        for x,y in [(0,0),(28,0),(28,24),(0,24)]:line([iso(u+x,v+y,0),iso(u+x,v+y,h)],accent)
                    for j in range(4):
                        box(415,88+j*22,59,14,navy)
                        text(421,90+j*22,str(112+j*6)+' mm',8,'#a1d1ca')
                else:
                    for j in range(4):
                        pts=[(126+k*47+7*sin(k*3+j),156+56*sin(k*.68+j+i)+7*cos(k*.91)) for k in range(8)]
                        line(pts,[accent,'#64adae','#b6cde1','#c5886f'][j],1.5)
                        for k,(x,y) in enumerate(pts):
                            dot(x,y,2.5,'#eefbd8')
                            if k%4==j:text(x+2,y-14,place(k+j*2),8,'#d6e9e2')
            elif i in (6,11,12,18):
                for j in range(3):
                    x=111+j*128
                    text(x,73,['平均','今日','较上期'][j],8,muted)
                    text(x,86,[str(35+i),str(132+i*3),'+8.2%'][j],16,accent)
                for j in range(5):
                    y=126+24*j
                    line([(137,y),(481,y)],rule)
                    text(110,y-5,str(100-j*25),8,muted)
                for j in range(16):
                    h=round(19+68*abs(sin(i+j*.743)))
                    box(146+21*j,221-h,12,h,rule)
                curve=[(142+k*5,168+23*sin(k*.18+i)+12*cos(.36*k)+5*sin(1.3*k)) for k in range(68)]
                line(curve,accent,2)
                for k in range(7):text(142+k*53,232,place(k),8,muted)
            else:
                # Records have content and units appropriate to the room.
                routes=i in (0,3,22)
                sale=i in (5,9,17,21)
                clinic=i in (4,16)
                heads=(['班次','码头','目的地','发船','状态'] if i==0 else
                       ['序号','入口','去向','登记','状态'] if routes else
                       ['编号','品名','规格','数量','小计'] if sale else
                       ['序号','楼层','诊室','预约','状态'] if clinic else
                       ['编号','部门','当前项目','组别','状态'])
                for j,l in enumerate(heads):
                    text(112+j*78,72,l,9,muted)
                for j in range(8):
                    y=92+j*20
                    if j==i%8:box(101,y-3,397,20,'#badad4')
                    line([(108,y-4),(489,y-4)],rule,.5)
                    values=[f'{44+i*3+j:04d}',place(j),panels[(i+2*j)%22],f'{chr(65+j//2)} - {6+j}','在办' if j%3 else '结清']
                    if routes:
                        values=[f'{chr(65+j%3)}{j+31}',str(j%4+1)+' 号',place(j),f'{8+j:02}:{(j*15)%60:02}','已离开' if j<3 else '候船' if i==0 else '在访']
                    if sale:
                        k=(3*j+i)%8
                        q=(k+1)*2
                        values=[f'L-{42+k}',('海盐','红茶','果酱','石斑鱼','鲜果','细面包','柚子','青梅')[k],
                                ('袋','盒','瓶','千克','筐','包','个','筐')[k],q,f'{q*(11.5+3*k):.2f}']
                    if clinic:
                        values=[f'B-{24+j}',str(j%3+1)+' 层',('门诊','检查室','问诊','复诊')[j%4],
                                f'{8+j//4:02}:{(j%4)*15:02}',('已到','已到','候诊','候诊','预约')[min(j,4)]]
                    for k,l in enumerate(values):
                        text(112+k*78,y,l,9,ink if k<4 else accent)
        out.paste(pic.resize((512,288),Image.Resampling.LANCZOS),((i%4)*512,i//4*288))
    draw=ImageDraw.Draw(out)
    for row,j,_,_,label in keyboard():
        assert (j+1)*116<=(sticker(12 if row==0 else 0)[0]-4)
        x,y=j*116,1736+row*50
        draw.rectangle((x,y,x+115,y+49),'#222c33')
        if label:
            draw.text((x+58,y+24),label,font=font(24 if len(label)>1 else 26),fill='#d9d9c9',anchor='mm')
    for k,s in enumerate(room_signs+goods):
        x,y,w,h=sticker(k)
        if k<12:
            draw.rectangle((x,y,x+w,y+h),'#e9e3cc')
            draw.rectangle((x+6,y+4,x+41,y+h-4),'#255157')
            draw.text((x+23,y+21),chr(65+k),font=font(22),fill='#f0edda',anchor='mm')
            draw.text((x+119,y+20),' '.join(s),font=font(26),fill='#143442',anchor='mm')
        else:
            tint=['#793921','#285467','#855627','#225247','#36512c','#363542'][k-12]
            draw.rectangle((x,y,x+w,y+h),tint)
            draw.text((x+w/2,y+20),s,font=font(19),fill='#fff8df',anchor='mm')
    out.save(path,optimize=True)
if __name__=='__main__':
    atlas(*map(Path,sys.argv[1:]))
