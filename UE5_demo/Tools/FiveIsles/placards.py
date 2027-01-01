"""Small street plates for the yards behind the arterial roads.

Four independent engraved tiles fit the area of one long platform sign.
Existing long signs still occupy exactly the same pixels. The four cells
have separate borders and gutters, so their corner rivets can be sampled
at oblique angles without picking up text from the adjoining frontages.
"""
from forms import Shape,BRASS,BRONZE,BLACK,NUT,CREAM,srgb,tone

SLOTS=(*range(346,354),*range(376,382))
WARDS=tuple(k for k in range(15,65) if k!=32)
CLUSTERS=1830888
INK={
    'N':('f6eac2','294c40','bcc6b5'),
    'W':('473125','edd693','b46131'),
    'E':('eaddc9','273449','e88c58'),
    'S':('fff6dd','186979','ffb663'),
}

def ordinal(k):
    p=WARDS.index(k)
    return SLOTS[p//4],p%4

def register(plans,titles,coasts):
    for i in range(0,len(WARDS),4):
        names=[];palette=[]
        for k in WARDS[i:i+4]:
            label=titles.get(k,'')
            if label:assert 2<=len(label)<=5 and '|' not in label,label
            names.append(label)
            palette.append(coasts[k])
        if not any(names):continue
        plans.tag(SLOTS[i//4],'|'.join(names),''.join(palette),'ffffff','22272a',CLUSTERS)

def impress(ink,word,x,y,title,palette):
    names=title.split('|')
    assert 0<len(names)==len(palette)<=4,(names,palette)
    for i,(name,key) in enumerate(zip(names,palette)):
        if not name:continue
        # register.textimage mirrors the entire 512px cell once at the end.
        left=x+(3-i)*128
        fg,bg,line=('#'+n for n in INK[key])
        ink.rectangle((left,y,left+127,y+63),bg)
        ink.rounded_rectangle((left+4,y+4,left+123,y+59),radius=6 if key in ('N','S') else 2,
                              outline=line,width=1)
        word(name,left+64,y+31,111,35,fg)
        if key=='E':
            for yy in (8,55):
                ink.line((left+47,y+yy,left+80,y+yy),fill=line,width=2)
        if key=='W':
            for xx in (14,108):ink.line((left+xx,y+9,left+xx+6,y+9),fill=line,width=2)

def casting(k,coast):
    slot,cell=ordinal(k)
    m=Shape()
    post='N'==coast or 'W'==coast
    frame=BRONZE if coast=='E' else NUT if post else srgb('317b7c')
    rim=BRASS if coast!='S' else CREAM
    m.block(87 if post else 91,frame,0,.0,.0,1.563,.114,.789)
    for s in (-1,1):
        m.block(-91,rim,.0,-.063,s*.362,1.519,.023,.032)
        m.block(-91,rim,s*.736,-.061,0.,.034,.025,.714)
        # Two arms rest directly on the facing masonry.
        m.block(-92,tone(frame,.63),s*.546,.152,.0,.067,.254,.646)
        for t in (-1,1):
            m.strut(-91,BLACK,(s*.739,-.075,t*.339),(s*.739,-.098,t*.339),.028,.028)
    x,y=slot%8*512+cell*128,slot//8*64
    a,b=(x+2)/4096,(x+126)/4096
    c,d=(y+2)/4096,(y+62)/4096
    m.face(-125,(1.,1.,1.),[(-.709,-.058,-.338),(.709,-.058,-.338),
            (.709,-.058,.338),(-.709,-.058,.338)],[(a,d),(b,d),(b,c),(a,c)])
    return m

