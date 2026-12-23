"""Review UAL motion on the field officer, in the isolated preview project."""
from math import atan2, degrees
from sentry import Officer, V, T, R, Matrix, Path, bpy, glove, seg, hinge, smooth, around

# Start frame, source, duration in frames, blend-in.
TAKE=[
 (0,'Pistol_Idle_Loop',30,0),(30,'Pistol_Aim_Down',10,9),
 (40,'Pistol_Aim_Neutral',16,10),(56,'Pistol_Shoot',19,2),
 (75,'Pistol_Aim_Neutral',6,4),(81,'Pistol_Shoot',19,2),
 (100,'Pistol_Reload',50,6),(150,'Pistol_Aim_Up',10,9),
 (160,'Pistol_Aim_Neutral',12,9),(172,'Pistol_Shoot',19,2),
 (191,'Crouch_Idle_Loop',17,15),(208,'Crouch_Fwd_Loop',60,7),
 (268,'Crouch_Idle_Loop',18,9),(286,'Idle_Loop',22,15),
 (308,'Punch_Jab',26,6),(334,'Punch_Cross',30,6),
 (364,'OverhandThrow',40,7),(404,'Hit_Head',13,3),
 (417,'Hit_Knockback',25,4),(442,'Idle_Loop',8,7)]

def sample():
    poses={}
    keys=['pelvis','Head','neck_01']+[b+'_'+s for s in 'lr' for b in ('thigh','calf','foot','ball','upperarm','lowerarm','hand')]
    for version in [1,2]:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        sc=bpy.context.scene
        sc.render.fps=30
        bpy.ops.import_scene.gltf(filepath=str(Path(f'UAL{version}_Standard.glb').resolve()))
        rig=next(o for o in sc.objects if o.type=='ARMATURE')
        for track in rig.animation_data.nla_tracks:track.mute=True
        for start,name,length,blend in TAKE:
            a=bpy.data.actions.get(name+'_Armature')
            if not a:continue
            print(start,name,length)
            rig.animation_data.action=a
            for i in range(length):
                tick=min(a.frame_range[1],i)
                sc.frame_set(int(tick),subframe=tick%1)
                def joint(b):
                    p=rig.matrix_world@rig.pose.bones[b].head
                    return V((-p.y+.05,p.x,p.z))*105
                c={key:joint(key) for key in keys}
                c['handrot']=(rig.matrix_world@rig.pose.bones['hand_r'].matrix).to_quaternion()
                poses[start+i]=c
    for start,name,length,blend in TAKE:
        for i in range(blend):
            a,b=poses[start-1],poses[start+i]
            for k in a:
                b[k]=(a[k].slerp if k=='handrot' else a[k].lerp)(b[k],smooth((i+1)/blend))
    assert len(poses)==450
    return poses

class Review(Officer):
    def geometry(self):
        self.uniform()
        self.link('weapon','spine',(0,0,0))
        self.pad((8,5.6,.5),(5,3.6,12),'Guard')
        self.bar((14,5.6,5.5),(21,4,2.8),'Underlay')
        self.bar((14,5.6,8.5),(22,4.3,3.4),'Oxide')
        for side in [-1,1]:
            for i in range(9):
                self.bar((4+i*.6,5.6+2.18*side,8.5),(.3,.3,2.9),'Guard')
            self.bar((5,5.6+1.4*side,10.7),(2,.9,1.1),'Underlay')
        self.bar((23,5.6,10.7),(1,.6,1.1),'Guard')
        self.bar((13,5.6,1.3),(6,.8,.8),'Guard')
        self.bar((16,5.6,2.8),(.8,.8,3),'Guard')
        self.tube((.24,.056,.085),(.261,.056,.085),.013,'Underlay')
        self.link('muzzle','weapon',(26,5.6,8.5))
        self.link('mag','weapon',(8,5.6,-5))
        self.pad((8,5.6,-1),(4,3,12),'Underlay')
        for l,pt in [('L',(42,7.7,-13)),('R',(13,-5.6,-18))]:
            self.link('palm'+l,'elbow'+l,pt)
            glove(self,l=='L',lambda *_:None)

    def pose(self,f):
        c=self.clips[f]
        hips=(c['thigh_l']+c['thigh_r'])*.5+V((0,0,1.6))
        line=c['Head']-c['pelvis']
        shoulders=c['upperarm_l']-c['upperarm_r']
        yaw=degrees(atan2(-shoulders.x,shoulders.y))
        roll=degrees(atan2(-line.y,line.z))
        lean=degrees(atan2(line.x,line.z))
        hip=T(hips-V((0,0,94)))
        body=hip@around((0,0,94),R(roll,lean,yaw*.83))
        head=body@around((0,0,153),R(0,-lean*.62,-yaw*.63))
        m=dict(root=Matrix.Identity(4),hips=hip,spine=body,head=head)
        rel=c['handrot']@self.clips[54]['handrot'].inverted()
        aim=R(z=90)@rel.to_matrix().to_4x4()@R(z=-90)
        for l,s in [('R',-1),('L',1)]:
            def j(name):return c[name+'_'+l.lower()]
            y=11*s
            a=hips+V((0,y,0))
            foot=j('foot').copy()
            toe=j('ball')-foot
            pitch=degrees(atan2(-toe.z,toe.x))-31
            foot.z=max(10,foot.z-1)
            knee=hinge(a,foot,j('calf')-(j('thigh')+j('foot'))*.5,44.8)
            m['thigh'+l]=seg((0,y,94),(0,y,52),a,knee)
            m['shin'+l]=seg((0,y,52),(0,y,10),knee,foot)
            m['boot'+l]=T(foot)@R(0,pitch,7*s)@T((0,-y,-10))
            y=21*s
            shoulder=body@V((0,y,146))
            hand=j('hand')
            if l=='L' and f<191:
                target=c['hand_r']+aim.to_3x3()@V((0,12,-6))
                weight=smooth((f-101)/6)*smooth((146-f)/7)
                hand=target.lerp(hand,weight)
            v=hand-shoulder
            wrist=shoulder+v.normalized()*min(v.length,61)
            elbow=hinge(shoulder,wrist,j('lowerarm')-(j('upperarm')+j('hand'))*.5,31)
            m['arm'+l]=seg((0,y,146),(0,y,114),shoulder,elbow)
            m['elbow'+l]=seg((0,y,114),(0,y,85),elbow,wrist)
            origin=V((42,7.7,-13) if s==1 else (13,-5.6,-18))
            rot=aim if f<191 else V((1,0,0)).rotation_difference(wrist-elbow).to_matrix().to_4x4()
            m['palm'+l]=T(wrist)@rot@T(-origin)
            if l=='R':
                gun=T(wrist)@rot if f<191 else T((0,0,-100))
                m.update(weapon=gun,muzzle=gun,mag=gun@T((0,0,-14*smooth((f-102)/5)*smooth((124-f)/6))))
        for k,(parent,_,_) in self.bones.items():
            b=self.rig.pose.bones[k]
            rest=self.rest[k]
            local=m[parent].inverted()@m[k] if parent else m[k]
            x=rest.inverted()@local@rest
            b.location=x.translation
            q=x.to_quaternion()
            if q.dot(b.rotation_quaternion)<0:q.negate()
            b.rotation_quaternion=q
            for key in ('location','rotation_quaternion'):b.keyframe_insert(key,frame=f,group=k)
