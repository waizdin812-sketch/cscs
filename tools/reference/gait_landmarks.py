"""Track reference points on the original 1280x720 frames from the sustained walk."""
import csv
import math
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

d=Path("cscs/tmp/phase2/reference-gait")
frames=list(csv.DictReader((d/"original-gait-frames.csv").open()))
rows=list(csv.DictReader((d/"cscs-trace.csv").open()))
font=ImageFont.truetype("/usr/share/fonts/dejavu/DejaVuSans.ttf",16)
output=[]
cv2.setNumThreads(1)
for role,tool,wrist in (("gsg9",(791,487),(808,609)),("yuri2",(843,414),(967,623))):
    group=[r for r in frames if r["role"]==role]
    photos=[cv2.imread(str(d/("original-"+r["frame"]+".png")),cv2.IMREAD_GRAYSCALE) for r in group]
    mask=np.zeros_like(photos[0]);mask[220:335,480:780]=255
    wall=cv2.goodFeaturesToTrack(photos[0],30,.015,10,mask=mask)
    pts=np.concatenate([np.float32([tool,wrist]).reshape(-1,1,2),wall])
    coords=[pts.copy()]
    max_err=np.zeros(len(pts))
    for a,b in zip(photos,photos[1:]):
        moving,ok,_=cv2.calcOpticalFlowPyrLK(a,b,pts,None,winSize=(31,31),maxLevel=4)
        back,rok,_=cv2.calcOpticalFlowPyrLK(b,a,moving,None,winSize=(31,31),maxLevel=4)
        error=np.linalg.norm(pts[:,0]-back[:,0],axis=1)
        error[(ok[:,0]==0)|(rok[:,0]==0)]=np.inf
        max_err=np.maximum(max_err,error)
        coords.append(moving.copy());pts=moving
    chosen=2+np.argmin(max_err[2:])
    assert all(np.isfinite(max_err[[0,1,chosen]]))
    sheet=Image.new("RGB",(4*320,5*204),(26,32,37));draw=ImageDraw.Draw(sheet)
    for i,(meta,point) in enumerate(zip(group,coords)):
        t=float(meta["actual_t"])
        trace=min((r for r in rows if r["run"]==meta["run"]),key=lambda r:abs(float(r["t"])-t))
        speed=math.hypot(float(trace["vx"]),float(trace["vy"]))
        marks=point[[0,1,chosen],0,:]
        output.append([role,i,t,speed,int(trace["ground"]),*marks.ravel().tolist(),*max_err[[0,1,chosen]].tolist()])
        with Image.open(d/("original-"+meta["frame"]+".png")) as f:photo=f.convert("RGB")
        paint=ImageDraw.Draw(photo)
        for (x,y),color in zip(marks,("#ffb845","#fa5197","#75daee")):
            paint.ellipse((x-9,y-9,x+9,y+9),outline=color,width=3)
        xx=i%4*320; yy=i//4*204
        draw.text((xx+6,yy+1),f"{i:02d}   {t:.3f} s",font=font,fill="white")
        sheet.paste(photo.resize((320,180),Image.Resampling.LANCZOS),(xx,yy+22))
    sheet.save(d/f"cycle-{role}.jpg",quality=91)
    print(role, "max round-trip errors (px)",max_err[[0,1,chosen]],"wall first",coords[0][chosen])
with (d/"landmarks.csv").open("w") as f:
    writer=csv.writer(f);writer.writerow(("role","frame","server_t","speed_units_s","ground","weapon_x","weapon_y","wrist_x","wrist_y","wall_x","wall_y","weapon_max_fb_error_px","wrist_max_fb_error_px","wall_max_fb_error_px"))
    for row in output:writer.writerow([round(x,3) if isinstance(x,float) else x for x in row])

godot_rows={r["frame"]:r for r in csv.DictReader((d/"godot-gait-frames.csv").open())}
comparisons=[]
for role in ("gsg9","yuri2"):
    group=[r for r in frames if r["role"]==role]
    original=[r for r in output if r[0]==role]
    images=[cv2.imread(str(d/("godot-"+r["frame"]+".png")),cv2.IMREAD_GRAYSCALE) for r in group]
    reference=cv2.imread(str(d/("original-"+group[0]["frame"]+".png")),cv2.IMREAD_GRAYSCALE)
    starts=[]
    for x,y in np.array(original[0][5:11],dtype=int).reshape(3,2):
        patch=reference[y-13:y+14,x-13:x+14]
        search=images[0][y-68:y+69,x-68:x+69]
        scores=cv2.matchTemplate(search,patch,cv2.TM_CCOEFF_NORMED)
        _,score,_,(dx,dy)=cv2.minMaxLoc(scores)
        starts.append((x-55+dx,y-55+dy))
        assert score>.65, (role,score)
    trace=[]
    confidences=[]
    for meta,ref,image in zip(group,original,images):
        source=cv2.imread(str(d/("original-"+meta["frame"]+".png")),cv2.IMREAD_GRAYSCALE)
        found=[];scores=[]
        for j,(x,y) in enumerate(np.rint(np.array(ref[5:11]).reshape(3,2)).astype(int)):
            # Independently match each original patch. Fast vertical excursions in
            # the rebuilt view can move the wrist outside the frame for a sample.
            dx,dy=(52,60) if j==2 else (75,200)
            left,top=max(0,x-dx-13),max(0,y-dy-13)
            right,bottom=min(image.shape[1],x+dx+14),min(image.shape[0],y+dy+14)
            template=source[y-13:y+14,x-13:x+14]
            matches=cv2.matchTemplate(image[top:bottom,left:right],template,cv2.TM_CCOEFF_NORMED)
            _,score,_,(px,py)=cv2.minMaxLoc(matches)
            scores.append(score)
            found.append((left+px+13,top+py+13) if score>=.75 else (float("nan"),float("nan")))
        trace.append(np.array(found,dtype=float).reshape(-1,1,2))
        confidences.append(scores)
    sheet=Image.new("RGB",(1280,5*310),(24,31,35));draw=ImageDraw.Draw(sheet)
    for i,(ref,coords,meta) in enumerate(zip(original,trace,group)):
        game=godot_rows[meta["frame"]]
        xy=coords[:,0,:]
        comparisons.append([role,i,float(meta["actual_t"]),float(game["t"]),float(game["speed_units_s"]),*xy.ravel(),*confidences[i]])
        col,row=i%4,i//4
        xx,yy=col*320,row*310
        draw.text((xx+3,yy+1),f'{i:02d}  {float(meta["actual_t"]):.3f}s',font=font,fill="white")
        for j,(src,marks) in enumerate((("original",np.array(ref[5:11]).reshape(3,2)),("godot",xy))):
            with Image.open(d/(src+"-"+meta["frame"]+".png")) as f: photo=f.convert("RGB")
            pen=ImageDraw.Draw(photo)
            for (x,y),color in zip(marks,("#ffb845","#fa5197","#75daee")):
                if not math.isfinite(x): continue
                pen.ellipse((x-10,y-10,x+10,y+10),outline=color,width=5)
            sheet.paste(photo.resize((248,140),Image.Resampling.LANCZOS),(xx+67,yy+24+j*140))
            draw.text((xx+2,yy+77+j*140),"GoldSrc" if j==0 else "Godot",font=font,fill="white")
    sheet.save(d/f"compare-cycle-{role}.jpg",quality=91)
    print(role,"Godot first-frame seeds",starts,"lowest matching scores",np.min(confidences,axis=0))
with (d/"godot-landmarks.csv").open("w") as f:
    w=csv.writer(f);w.writerow(("role","frame","original_t","godot_t","speed_units_s","weapon_x","weapon_y","wrist_x","wrist_y","wall_x","wall_y","weapon_ncc","wrist_ncc","wall_ncc"))
    for row in comparisons:w.writerow([round(float(x),3) if isinstance(x,(float,np.floating)) else x for x in row])
