"""Local wayfinding and artwork printed on the underground notice boards."""
import numpy as np
from math import sin,cos,pi
from coast_line import STOPS

def posters(atlas):
    d=atlas.draw;face=atlas.font
    def label(x,y,t,size,col):d.text((x,y),t,font=face(size),fill=col,anchor='mm')
    bg='#e8efe7';dark='#193241';light='#e9efda';green='#078479';amber='#ba4b2e'
    y=3104
    d.rectangle((0,y,1439,y+957),bg)
    d.rectangle((0,y,1439,y+112),dark)
    d.rounded_rectangle((33,y+16,194,y+96),radius=39,fill=green)
    label(113,y+54,'M1',57,'#f7ffff')
    label(453,y+53,'澜湾地铁     /     环岛线',45,'#f5faf3')
    label(1147,y+54,'LANWAN   •   ISLAND LOOP',33,'#e7dbc0')
    points=[]
    for j in range(8):points.append((183+153*j,y+233))
    for j in range(4):points.append((1301,y+302+j*145))
    for j in range(8):points.append((1254-j*153,y+825))
    for j in range(3):points.append((142,y+734-j*200))
    d.rounded_rectangle((142,y+233,1301,y+825),radius=53,outline=green,width=14)
    d.rounded_rectangle((161,y+252,1282,y+806),radius=39,outline=amber,width=8)
    for j,(x,v) in enumerate(points):
        d.ellipse((x-23,v-23,x+23,v+23),fill=dark,outline=bg,width=2)
        label(x,v,f'{j+1:02}',22,'#f6f1de')
        if j<8:tx,ty=x,v-65
        elif j<12:tx,ty=x-129,v
        elif j<20:tx,ty=x,v+61
        else:tx,ty=x+126,v
        label(tx,ty,STOPS[j][0],24 if len(STOPS[j][0])>4 else 28,dark)
    for j,c in enumerate([green,amber]):
        a=558+j*320
        d.ellipse((a-64,y+361,a+64,y+489),fill=c)
        label(a,y+416,str(j+1),79,'#fff6df')
        label(a,y+557,'内环   顺时针' if j==0 else '外环   逆时针',36,c)
        label(a,y+611,'CLOCKWISE' if j==0 else 'COUNTERCLOCKWISE',22,dark)
    label(720,y+711,'请先下后上     /     留意车门与站台间隙',27,dark)
    for k,(bg,sea,sun,ink,title,sub) in enumerate([
        ('#bbdacd','#215768','#f86b40','#0f3648','搭地铁，去看海','NORTH PIER    /    06'),
        ('#f8c27f','#ad4a28','#f7dfaa','#322d39','新港街的夜色','BAY STREET    /    07'),
        ('#edf0cb','#477861','#d68852','#124441','去往山风深处','WEST RIDGE    /    22')]):
        x=1448*(k+1)
        d.rectangle((x,y,x+1440,y+958),fill=bg)
        d.ellipse((x+921,y+106,x+1234,y+419),fill=sun)
        for j,co in enumerate((sea,ink)):
            start=602+j*101
            pts=[(x+w,y+start-62*sin(3.14*(w+j*77)/314)-95*cos((w+279)/162)-79*cos((w+j*57)/95.46)) for w in range(0,1441,10)]
            d.polygon(pts+[(x+1440,y+957),(x,y+957)],fill=co)
        if k==1:
            for i in range(18):
                r=x+80*i;v=y+216+int(241*abs(sin(i*531.)))
                d.rectangle((r,v,r+82,y+789),ink)
                for m in range(5):
                    if (m+i)%3:d.rectangle((r+23,v+33+m*44,r+46,v+51+m*44),sun)
        if k==0:
            for i in (0,1,2):
                q=x+205+i*281;v=y+578+i*81
                d.polygon([(q,v),(q+169,v),(q+154,v+29),(q+20,v+29)],fill=bg)
                d.polygon([(q+18,v-9),(q+109,v-125),(q+108,v-10)],fill=bg)
        if k==2:
            for i in range(43):
                q=x+23+33*i;v=y+565+int(75*cos(i*.3))
                d.polygon([(q-43,v+163),(q,v-13-i%4*39),(q+43,v+163)],fill=ink)
        label(x+422,y+112,title,81,ink)
        label(x+422,y+224,sub,42,ink)
        d.rectangle((x+5,y+836,x+1435,y+952),ink)
        label(x+720,y+891,'M1     /     澜湾地铁      •      LANWAN   METRO',46,light)
    atlas.posters=True

def print_at(g,key,at,width,normal=(0,-1,0)):
    n=np.array(normal);u=np.array([n[1],-n[0],0])
    t=width/2.
    ring=[(-1,-1),(1,-1),(1,1),(-1,1)]
    g.face(63,(1,1,1),[at+u*(t*i)+[0,0,t*.666*j] for i,j in ring],
           [((720+1448*key+712*i)/8192.,(3583-j*472)/4096.) for i,j in ring],n)

