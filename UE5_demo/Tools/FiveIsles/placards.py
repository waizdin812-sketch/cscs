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


# Twelve thousand metres of map width but only fourteen long empty
# sign cells. Set a printer's case in each of these spaces, then compose
# each business name on its own physical fascia. The renderer still
# receives the same single sheet and the old UVs need no migration.
CASE=1830891
from forms import LAMP,MIST
def sort_type(words):
    actual=''.join(sorted(set(''.join(words)+'0123456789')))
    assert len(actual)<=len(SLOTS)*32,('sign capacity',len(actual))
    return {g:i for i,g in enumerate(actual)}

def issue(book,letters):
    line=''.join(letters)
    for i in range(0,len(line),32):
        book.tag(SLOTS[i//32],line[i:i+32],'字盘','fff2d5','182026',CASE)

def paint_case(ink,word,x,y,text,fg,bg):
    assert .0<len(text)<=32
    ink.rectangle((x,y,x+511,y+63),bg)
    for i,char in enumerate(text):
        # The whole cell is flipped after typesetting, once.
        u=x+512-16-32*(i%16)
        v=y+16+32*(i//16)
        word(char,u,v,26,26,fg)

def letter(g,i):
    a=Shape()
    cell=SLOTS[i//32]
    left=512*(cell%8)+32*(i%16)
    top=64*(cell//8)+32*((i%32)//16)
    u,x=(left+1.1)/4096.,(left+30.9)/4096.
    v,y=(top+1.1)/4096.,(top+30.9)/4096.
    a.face(-125,(1,1,1),[(-.5,0,-.5),(.5,0,-.5),(.5,0,.5),(-.5,0,.5)],
           [(u,y),(x,y),(x,v),(u,v)])
    return a

def type_line(plot,cases,text,size,x,y,z,tint=(1.,1.,1.),inside=False):
    for j,g in enumerate(text):
        index=cases[g]
        plot.model(('case',index),lambda:letter(g,index),x+((len(text)-1)*.5-j)*size,
                   y,z,.0,13 if inside else 10,size=(size,1.,size),tint=tint,hard=False,dry=inside)

SIGN_COATS=('863b29','b06c34','347172','38a0b5','b59348','71605a','964c2b','2d604e','523a33','704559')

def backing(n,shade,style):
    a=Shape()
    accent=srgb(SIGN_COATS[shade])
    w=n*.442+.398
    a.block(87 if style!=2 else 92,accent,.0,-.358,2.894,w,.498,.59)
    a.block(-91,srgb('182026'),.0,-.617,2.894,w-.115,.039,.502)
    for sign in (-1,1):
        t=(w*.5-.136)*sign
        a.block(-90,BRASS,t,-.636,2.899,.041,.066,.403)
        for z in (2.748,3.048):
            a.drum(-90,BRONZE,t,-.661,z,.032,.042,6)
        a.block(-91,BLACK,t,-.55,3.177,.107,.41,.043)
    if style==0:
        a.block(91,accent,.0,-.513,3.193,w+.234,.841,.063)
        for x in (-.351*w,.351*w):
            a.block(-91,BRONZE,x,-.809,3.135,.181,.186,.118)
            a.block(-123,LAMP,x,-.812,3.067,.131,.162,.029)
    elif style==1:
        for j in range(3):
            a.block(-87,accent,.0,-.451-.098*j,3.16+.035*(2-j),w+.209,.324,.072)
    elif style==2:
        a.block(-123,LAMP,.0,-.633,2.624,w-.034,.065,.024)
        a.block(-91,accent,.0,-.641,2.583,w+.073,.083,.067)
    else:
        a.block(87,BRONZE,.0,-.582,3.187,w+.077,.167,.074)
        a.block(-90,BRASS,.0,-.672,3.166,w-.075,.044,.052)
    return a

def nameplate(p,cases,house):
    name=house.sign
    if not name:return
    q=p.shift(house.entry)
    style=house.plan%4
    shade=house.theme%len(SIGN_COATS)
    q.model(('road.type',len(name),shade,style),lambda:backing(len(name),shade,style),k=10)
    type_line(q,cases,name,.441,.0,-.649,2.895,[(1.,1.,1.),(1.,.947,.713),(.81,1.,1.)][style%3])

