"""Ridge close-range asset build. Coordinates in metres, +X forward, +Y camera left."""
import bpy, math, numpy as np
from math import pi, cos, sin
from mathutils import Vector
from pathlib import Path
from PIL import Image, ImageFont, ImageDraw

def surfaces(mat,out):
    def save(a,name):
        Image.fromarray(np.uint8(np.clip(a,0,255))).save(out/(name+'.png'))
        return name+'.png'
    def tex(k):
        a=np.fromfile(k+'.rgba',np.uint8).reshape(-1,4)
        d=math.isqrt(len(a))
        return a[:,:3].reshape(d,d,3)
    # Preserve the authored UV atlas. Pack occlusion, roughness and metalness in RGB.
    col=tex('color').astype('f')
    orm=tex('orm').copy()
    mat('Patrol',diff=save(col,'PatrolColor'),normal=save(tex('normal'),'PatrolNormal'),
        roughmap=save(orm,'PatrolORM'),orm=True)
    for base,key,tint in [('brown_leather','Buckskin',[70,55,39]),
                          ('denim_fabric_05','CloseWeave',[54,50,35]),('metal_plate','Oxide',[53,54,51])]:
        def image(role):return Image.open(base+role+'.jpg').convert('RGB').resize((1024,1024))
        v=np.asarray(image('Diffuse').convert('L'),dtype='f')
        v=np.clip(1+(v-v.mean())/(v.std()+1)*(.042 if key=='Oxide' else .16),.55,1.5)
        n=np.asarray(image('nor_gl'),dtype='f')/127.5-1
        n[:,:,:2]*=.038 if key=='Oxide' else .7
        n/=np.maximum(.001,np.linalg.norm(n,axis=2,keepdims=True))
        r=np.asarray(image('Rough').convert('L'),dtype='f')
        r=(r-r.mean())*.6+(114 if key=='Oxide' else 190)
        mat(key,diff=save(v[:,:,None]*tint,key+'Base'),normal=save((n+1)*127.5,key+'Normal'),
            roughmap=save(r,key+'Rough'),metal=key=='Oxide')
    mat('Inlay',(.29,.275,.22),rough=.87)
    mat('Underlay',(.014,.013,.011),rough=.75)
    mat('Guard',(.025,.022,.016),rough=.58,normal='BuckskinNormal')
    mat('Thread',(.132,.091,.052),rough=.93)
    mat('GunOil',(.021,.023,.022),rough=.35,metal=True)
    mat('HardEdge',(.132,.13,.117),rough=.4,metal=True)
    mat('Cerakote',(.136,.094,.052),rough=.55,metal=True,normal='OxideNormal')
    mat('RubberLip',(.006,.007,.006),rough=.86)
    mat('BlueCoat',(.009,.048,.059),opacity=.063)
    mat('Live',(3.7,.022,.001),lit=True)
    im=Image.new('RGB',(1024,256),(37,37,33))
    dr=ImageDraw.Draw(im)
    font='/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf'
    for text,y,size in [('NORTH   /   1×',7,92),('R7   •   040-72316',135,72)]:
        dr.text((50,y),text,font=ImageFont.truetype(font,size),fill=(181,174,146))
    im.save(out/'NorthID.png')
    mat('NorthID',diff='NorthID.png',rough=.58)

def rifle(m,parts=None):
    bpy.ops.object.select_all(action='DESELECT')
    bpy.ops.import_scene.gltf(filepath=str(Path('model.gltf').resolve()))
    for o in bpy.context.selected_objects:
        if o.type!='MESH':continue
        if parts:parts(o.name)
        me=o.data
        coords=[o.matrix_world@p.co for p in me.vertices]
        pts=[(.238-y,x,z-.134) for x,y,z in coords]
        uv=me.uv_layers.active.data
        for f in me.polygons:
            # Remove the raised iron sights above the continuous upper rail.
            if min(coords[i].z for i in f.vertices)>.087:continue
            m.face([pts[i] for i in f.vertices],'Patrol',[uv[i].uv[:] for i in f.loop_indices],False)

def optic(m):
    # Recessed lens, stepped objective, dovetail, windage dial and knurled cap.
    def lathe(profile,y=0,z=0,count=72):
        for (x,r,k),(X,R,_) in zip(profile,profile[1:]):
            def pt(i,x,r):
                t=i*2*pi/count
                return (.001*x,y+.001*r*cos(t),z+.001*r*sin(t))
            for i in range(count):
                a=i/count;b=(i+1)/count
                m.face([pt(i,x,r),pt(i+1,x,r),pt(i+1,X,R),pt(i,X,R)],k,
                       [(a,x*.009),(b,x*.009),(b,X*.009),(a,X*.009)],r==R)
    a,b,c,d,e='Oxide','GunOil','RubberLip','HardEdge','Cerakote'
    lathe([(212,20,c),(212,24,b),(213,25,e),(217,25,e),(218,24,a),(222,24,d),
           (222.5,24.4,a),(226,24.4,b),(227,23,e),(235,23,b),(236,22,a),
           (267,22,b),(268,24,e),(277,24,b),(280,23,c),(280,19,c),(230,19,c),
           (230,20,b),(226,20,c),(226,19.5,c),(221,19.5,b),(220,20,c),(212,20,c)])
    for x in [214,217,221,224,228]:
        lathe([(x,20.1,b),(x+.45,19.7,c),(x+.85,20,b)])
    for i in range(72):
        a0=2*pi*i/72
        m.face([(.242,0,0),(.242,.020*cos(a0),.020*sin(a0)),
                (.242,.020*cos(a0+pi/36),.020*sin(a0+pi/36))],'BlueCoat')
    m.box((.246,0,-.035),(.068,.036,.029),b)
    for s in (1,-1):
        m.box((.246,s*.017,-.037),(.066,.007,.021),e,(s*.16,0,0))
        m.box((.246,s*.018,-.049),(.065,.009,.009),b)
        for x in (.224,.269):
            for r,w,k,n in [(.006,.024,b,32),(.0049,.025,d,24),(.004,.026,a,24),(.002,.0265,c,6)]:
                m.tube((x,s*.020,-.042),(x,s*w,-.042),r,k,n)
    m.face([(.2117,.015,-.037),(.2117,-.015,-.037),(.2117,-.015,-.029),(.2117,.015,-.029)],'NorthID')
    for v,radius in [(Vector((0,1,0)),.013),(Vector((0,0,1)),.010)]:
        p=Vector((.249,0,0)); w=Vector((1,0,0)); h=v.cross(w)
        for off,r,k in [(20,1.08,b),(23,1,e),(24,.93,c),(25,.99,a),(30,.99,a),(31,.94,b),(31.2,.71,a)]:
            m.tube(p+v*(off-5)*.001,p+v*off*.001,radius*r,k,48)
        for i in range(44):
            t=2*pi*i/44
            q=p+radius*(w*cos(t)+h*sin(t))
            m.tube(q+v*.025,q+v*.030,.00054,b,6)
            if i%4==0:m.tube(q+v*.022,q+v*.023,.00042,d,6)
        m.box(p+v*.0313,(.012,.0005,.001) if v.y else (.012,.001,.0005),c)
    # Paint index marks on the turret and add a ribbed fore-end cover.
    for i in range(16):
        t=2*pi*i/16
        y=.009*cos(t);z=.009*sin(t)
        m.tube((.249+z,.0313,y),(.249+z*.83,.0313,y*.83),.00022,'Inlay',6)
    for side in [-1,1]:
        m.box((.424,side*.021,-.071),(.172,.006,.025),'Underlay')
        for j in range(21):
            x=.345+j*.00785
            m.box((x,side*.024,-.071),(.0052,.002,.023),'Guard',(0,.16,0))
        for j in range(3):
            x=.351+j*.068
            m.tube((x,side*.024,-.072),(x,side*.026,-.072),.0036,b,16)
            m.tube((x,side*.026,-.072),(x,side*.0265,-.072),.0017,c,6)
    for s in [-1,1]:
        for r,x,k,n in [(.0022,.2111,c,24),(.0018,.2107,d,20),(.0014,.2103,b,18),(.0009,.2101,c,6)]:
            m.tube((.213,s*.014,-.023),(x,s*.014,-.023),r,k,n)
    for i in range(44):
        t=2*pi*i/44
        y=.0244*cos(t);z=.0244*sin(t)
        m.tube((.2228,y,z),(.2255,y,z),.00048,b,6)

def glove(m,left,skin=None):
    # Pose the Blender Studio hand along the transverse arch and finger joints.
    # Work in millimetres until export. x goes from the little finger to the index.
    with bpy.data.libraries.load(str(Path('human_base_meshes_bundle.blend').resolve())) as (_,data):
        data.objects=['Hand  - Realistic']
    ob=data.objects[0]
    bpy.context.collection.objects.link(ob)
    ob.modifiers.clear()
    mod=ob.modifiers.new('Rounded glove','SUBSURF');mod.levels=3
    deps=bpy.context.evaluated_depsgraph_get()
    mesh=ob.evaluated_get(deps).data
    def interp(t,keys):
        return np.array([np.interp(t,keys[:,0],col) for col in keys.T[1:]])
    palm=np.array([[-80,350,126,-171],[0,421,77,-129],[44,452,48,-110],
        [80,473,28,-118],[109,476,1,-124],[135,478,-23,-114],[157,478,-30,-95],
        [178,478,-30,-79],[205,478,-24,-67]])
    thumb=np.array([[25,449,59,-98],[54,470,46,-84],[80,491,37,-69],[115,518,21,-62]])
    def pose(p):
        x,y,z=p;t=-z
        if left:
            q=interp(t,palm)
            angle=np.interp(t,[-40,40,90,120,149,182,208],[-.42,-.25,0,.5,1.18,1.68,2.32])
            d=(y-max(0,t-115)*.15)*1.03
            q+=np.array([x*.87-.15*d,x*np.interp(t,[0,55,105,128],[.38,.15,.07,.025])-d*sin(angle),x*np.interp(t,[30,65,100,156],[.47,.305,.18,.05])+d*cos(angle)])
            # Curl shorter fingers earlier, retaining their pad thickness.
            curl=np.clip((t-111)/48,0,1)
            q[1]+=curl*(7+np.clip((-x-18)*.34,0,13))
            q[1]=max(q[1],-29+.23*(q[1]+29))
            # Thumb rides up the outside of the fore-end, independently of the curled fingers.
            mix=np.clip((x-32-max(t-90,0)*.80)/23,0,1)*np.clip((t-20)/30,0,1)
            u=x-np.interp(t,[24,50,75,105],[36,55,71,85])
            return ((1-mix)*q+mix*(interp(t,thumb)+[u*.48,(23-y)*.92,u*1.04]))*.001
        if skin:
            # Wrap around the measured sloping pistol grip. The index reaches
            # forward along the guard, while the other three pads curl back.
            w=np.clip((t-15)/70,0,1)
            d=np.clip((x-17)/12,0,1)
            arch=np.array([[-80,41,-117,-228],[0,130,-56,-181],[60,192,-36,-179],
                [93,228,-32,-178],[121,248,-15,-177],[141,248,9,-177],
                [162,230,23,-177],[188,202,24,-177],[207,194,21,-177]])
            q=interp(t,arch)
            a=np.interp(t,[0,90,117,136,158,185,207],[-.35,0,.68,1.55,2.68,3.12,3.44])
            q+=np.array([(.34*w-.10*(1-w))*x-y*sin(a),y*cos(a),x*.94])
            reach=interp(t,np.array([[90,221,-30,-145],[122,250,-20,-144],
                [150,269,-11,-142],[182,266,4,-139],[206,258,6,-140]]))
            q+=d*np.clip((t-91)/27,0,1)*(reach+[-.5*y,.78*y,(x-33)*.86]-q)
            right_thumb=interp(t,np.array([[20,141,-36,-161],[51,164,-8,-141],
                [76,183,21,-128],[117,218,26,-118]]))
            mix=np.clip((x-38-max(t-84,0)*.86)/19,0,1)*np.clip((t-15)/29,0,1)
            return ((1-mix)*q+mix*(right_thumb+[.37*y,-.66*y,(x-np.interp(t,[20,55,100],[40,64,86]))*.76]))*.001
        a=np.interp(t,[0,80,124,154,188],[-.35,0,.72,1.7,2.65])
        q=interp(t,np.array([[-80,41,-117,-228],[0,130,-56,-181],[90,207,-30,-166],
            [125,236,-12,-162],[155,231,17,-162],[190,194,21,-163]]))
        q+=np.array([-.18*x-y*sin(a),y*cos(a),x*.93])
        if x>43:q[1]+=(x-43)*.45
        return q*.001
    original=np.array([v.co[:] for v in mesh.vertices])*1000
    # Project the raised panels onto the deformed surface, including the side of
    # the thumb. Free-standing decoration would detach when the hand is flexed.
    def panel(x,y,t):
        belt=abs(t-18)-2
        plate=((x-10)/29)**4+((t-51)/23)**4
        pad=((x-66)/18)**2+((t-69)/23)**2
        knuckle=min(((x-x0)/9)**2+((t-88)/10)**2 for x0 in [-32,-11,10,31])
        if x>43 and t<113:
            if abs(t-87)<2 or abs(t-94)<2:return 'Underlay',.4
            if pad<.8:return 'Guard',2.4
            if pad<1.08:return 'Underlay',1.4
            if pad<1.22:return 'Thread',.5
            return 'CloseWeave',0.
        if t<19:return ('Guard' if belt>0 else 'Underlay'),1.0
        if y<-9:return 'Buckskin',0.
        if knuckle<1:return 'Underlay',3.6*(1-knuckle)
        if plate<.6:return ('Guard' if (t+3*x/8)%9>2 else 'Underlay'),2.6
        if plate<.93:return 'Underlay',1.4
        if plate<1.27:return 'Guard',.7
        if t>107:return 'Buckskin',0.
        return 'CloseWeave',0.
    coords=[]
    for x,y,z in original:
        k,lift=panel(x,y,-z)
        q=pose((x,y,z))
        if left and -z<110:
            q+=np.array([-.38,.7,.64])*lift*.001
        coords.append(q)
    if skin:skin(original,coords)
    uv=mesh.uv_layers.active.data
    for f in mesh.polygons:
        ids=f.vertices[:]
        x,y,z=original[list(ids)].mean(0)
        if z>12:continue
        key=panel(x,y,-z)[0]
        m.face([coords[i] for i in ids],key,[(uv[i].uv.x*2,uv[i].uv.y*2) for i in f.loop_indices],True)

def sleeve(m,left):
    wrist=Vector((.421,.077,-.129) if left else (.130,-.056,-.181))
    f=Vector((.81,-.52,.36) if left else (.81,.52,.36)).normalized()
    u=Vector((0,0,1)).cross(f).normalized()
    v=f.cross(u)
    def point(t,a,r,fold=0):
        ripple=fold*(.004*sin(89*t+1.6*cos(3*a))+.0025*sin(178*t-2*a)+.0018*cos(5*a+44*t))
        return wrist+f*t+(u*cos(a)+v*.86*sin(a))*(r+ripple)
    def layer(profile,key,fold=0):
        for (t,r),(T,R) in zip(profile,profile[1:]):
            for j in range(48):
                q=[(t,r,j),(t,r,j+1),(T,R,j+1),(T,R,j)]
                m.face([point(x,n*pi/24,r0,fold) for x,r0,n in q],key,
                       [(n/24,x*6) for x,_,n in q],True)
    layer([(t,.049-.084*t+.006*sin((t+.065)*32)*math.exp(-((t+.082)/.063)**2)) for t in np.linspace(-.47,-.05,100)],'CloseWeave',1)
    layer([(-.072,.046),(-.056,.052),(-.049,.055),(-.043,.052),(-.034,.045),(-.01,.041),(.013,.037),(.022,.031)],'Buckskin')
    layer([(-.041,.051),(-.038,.052),(-.013,.047),(-.01,.044)],'Underlay')
    for t in [-.039,-.014]:
        r=.047-(t+.014)*.2
        layer([(t-.001,r),(t,r+.001),(t+.001,r)],'Guard')
        for i in range(64):
            m.tube(point(t,i*pi/32,r+.001),point(t,(i+.53)*pi/32,r+.001),.00056,'Thread',6)
    for i in range(16):
        a=i*.056+1.17
        m.tube(point(-.035,a,.052),point(-.017,a,.049),.00136,'Guard',7)

    # Sewn keeper strap. Follow the curved cuff rather than attaching a flat patch.
    def panel(t,T,a,b,r,key):
        def pos(x,theta):
            return point(x,theta,r-.17*(x+.025))
        for i in range(28):
            j=a+(b-a)*i/28;k=a+(b-a)*(i+1)/28
            m.face([pos(t,j),pos(t,k),pos(T,k),pos(T,j)],key,
                   [(i/28,0),((i+1)/28,0),((i+1)/28,1),(i/28,1)],True)
    panel(-.040,-.011,.18,1.74,.0525,'Guard')
    panel(-.037,-.014,.22,1.70,.0529,'CloseWeave')
    panel(-.035,-.016,.49,1.38,.0534,'Underlay')
    for i in range(6):
        a=.56+i*.135
        panel(-.033,-.018,a,a+.064,.0539,'Guard')
    for t in [-.038,-.013]:
        for i in range(19):
            a=.22+i*.078;r=.0532-.17*(t+.025)
            m.tube(point(t,a,r),point(t,a+.047,r),.00044,'Thread',6)

def build(Model,mat,out):
    surfaces(mat,out)
    gun=Model()
    rifle(gun)
    optic(gun)
    glove(gun,False)
    sleeve(gun,False)
    gun.save('Carbine',True)
    support=Model()
    glove(support,True)
    sleeve(support,True)
    support.save('Support',True)
