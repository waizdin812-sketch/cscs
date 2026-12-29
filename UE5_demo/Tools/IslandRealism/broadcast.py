"""Prepare local MP4 television channels with independently playable files.

Pass a source directory explicitly. Never modify the originals. Keep source
ordering for episodes and part numbers. Force regular IDRs only during the
first encode. A second pass re-muxes on IDRs when a file exceeds the cap.
"""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import hashlib,json,math,os,re,shutil,subprocess,sys
from resources import MAX_ASSET_BYTES

def ff(*args):
    subprocess.run([os.environ.get('TV_FFMPEG','ffmpeg'),'-v','error','-nostdin',
                    '-xerror','-threads','3','-filter_threads','2',*map(str,args)],check=True)

def probe(path):
    return json.loads(subprocess.check_output([os.environ.get('TV_PROBE','ffprobe'),'-v','error',
          '-show_entries','stream=codec_type,codec_name,profile,width,height,r_frame_rate,nb_frames,duration,pix_fmt:stream_side_data=rotation:format=size,duration',
          '-of','json',str(path)],timeout=50))

def video(info):return next(f for f in info['streams'] if f['codec_type']=='video')
def sound(info):return any(f['codec_type']=='audio' for f in info['streams'])
def duration(info):return float(info['format']['duration'])
def rotation(v):return sum(s.get('rotation',0)for s in v.get('side_data_list',[]))%360
def sha(file):
    m=hashlib.sha256()
    with file.open('rb') as stream:
        for block in iter(lambda:stream.read(1024*1024),b''):m.update(block)
    return m.hexdigest()

def check(file,has_audio):
    desc=probe(file)
    v=video(desc)
    assert 0<file.stat().st_size<MAX_ASSET_BYTES,file
    assert v['codec_name']=='h264' and v['pix_fmt']=='yuv420p' and v['width']%2==v['height']%2==0
    assert rotation(v)==0 and sound(desc)==has_audio and duration(desc)>.12
    assert all(s['codec_name'] in ('aac','h264') for s in desc['streams'])
    ff('-i',file,'-map','0:v','-map','0:a?','-f','null','-')
    return dict(file=file.name,sha256=sha(file),size=file.stat().st_size,width=v['width'],
        height=v['height'],duration=duration(desc),frames=int(v['nb_frames']),sound=has_audio)

def deliver(movie,folder,stem,preserve):
    desc=probe(movie)
    if movie.stat().st_size<MAX_ASSET_BYTES:
        part=folder/(stem+'-01.mp4')
        assert not part.exists()
        shutil.copyfile(movie,part)
        parts=[part]
    else:
        groups=math.ceil(movie.stat().st_size/43_000_000)
        while True:
            stage=movie.parent/(stem+'-cut'+str(groups));stage.mkdir()
            ff('-i',movie,'-c','copy','-map','0:v:0','-map','0:a:0?','-f','segment',
               '-segment_time',duration(desc)/groups,'-reset_timestamps','1','-segment_start_number','1',
               '-segment_format_options','movflags=+faststart',stage/(stem+'-%02d.mp4'))
            cuts=sorted(stage.glob('*.mp4'))
            if max(f.stat().st_size for f in cuts)<MAX_ASSET_BYTES:break
            groups+=1
            if groups>150:raise ValueError('GOP too long: '+str(movie))
        parts=[]
        for f in cuts:
            part=folder/f.name
            assert not part.exists()
            shutil.copyfile(f,part)
            parts.append(part)
    result=[check(k,preserve)for k in parts]
    assert sum(s['frames']for s in result)==int(video(desc)['nb_frames'])
    assert abs(sum(d['duration']for d in result)-duration(desc))<.18*len(parts)
    return result

def home(job):
    j,path,stage,folder=job
    desc=probe(path)
    v=video(desc)
    # Autorotation first honours a display matrix if one exists. A landscape
    # clip tagged needshu and still horizontal afterwards was shot sideways.
    w,h=v['width'],v['height']
    if rotation(v)in (90,270):w,h=h,w
    turn='needshu' in path.stem.lower() and w>h
    if turn:w,h=h,w
    filters=['transpose=clock']if turn else []
    fps=min(30.,float(v['r_frame_rate'].split('/')[0])/max(1,float(v['r_frame_rate'].split('/')[1])))
    ratio=min(1.,1280/max(w,h),720/min(w,h))
    dw,dh=(int(round(k*ratio/2))*2 for k in (w,h))
    filters+=['fps=%.6f'%fps,'scale=%d:%d:flags=lanczos'%(dw,dh),'setsar=1']
    stem='Local-%03d'%j
    print('preparing',j,path.name,dw,dh,'clockwise',turn,flush=True)
    movie=stage/(stem+'.mp4')
    # Avoid a generation loss for small, correctly oriented H.264 masters.
    copy=(not turn and not rotation(v) and ratio==1. and v['codec_name']=='h264'
          and v['pix_fmt']=='yuv420p' and path.stat().st_size<MAX_ASSET_BYTES)
    encoding=['-c:v','copy'] if copy else ['-vf',','.join(filters),'-c:v','libx264',
       '-profile:v','high','-level:v','4.0','-preset','fast','-crf','20','-maxrate','3200k',
       '-bufsize','4500k','-pix_fmt','yuv420p','-g',str(max(1,int(round(fps*1.5)))),'-threads','5']
    audio=['-c:a','copy'] if all(s['codec_name']=='aac' for s in desc['streams'] if s['codec_type']=='audio') else ['-c:a','aac','-b:a','128k','-ac','2']
    ff('-i',path,'-map','0:v:0','-map','0:a:0?','-sn','-dn','-map_metadata','-1','-map_chapters','-1',
       *encoding,*audio,'-movflags','+faststart',movie)
    assert abs(duration(probe(movie))-duration(desc))<.32
    parts=deliver(movie,folder,stem,sound(desc))
    assert all(q['width']==dw and q['height']==dh for q in parts)
    print('checked',j,len(parts),[p['size'] for p in parts],flush=True)
    return dict(name=path.name,category='local',duration=duration(desc),original_size=path.stat().st_size,
         source_hash=sha(path),clockwise=turn,copied=copy,parts=parts)

def local(root,stage,folder):
    files=sorted([f for f in root.iterdir() if f.suffix.lower()=='.mp4'],
        key=lambda f:[int(x) if x.isdigit() else x.lower() for x in re.split('(\\d+)',f.name)])
    assert files
    folder.mkdir(exist_ok=False,parents=True)
    with ThreadPoolExecutor(max_workers=2) as pool:
        records=list(pool.map(home,[(j,f,stage,folder) for j,f in enumerate(files,1)]))
    (stage/'local.json').write_text(json.dumps(records,indent=1,ensure_ascii=False))
    parts=[part for r in records for part in r['parts']]
    print('local total',len(records),len(parts),sum(q['size']for q in parts),'largest',max(q['size']for q in parts))

if __name__=='__main__':local(*map(Path,sys.argv[1:]))

