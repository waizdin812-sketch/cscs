"""Encode consecutive Unreal viewport frames and mix cues by their simulation frame."""
from pathlib import Path
import subprocess,sys,wave,re
import numpy as np
from PIL import Image
ff,project,log,output=sys.argv[1:]
project,output=Path(project),Path(output)
output.mkdir()
data=Path(log).read_text(errors='replace')
encounter='ENCOUNTER END' in data
patrol='PATROL END' in data or encounter
frames=project/'Saved'/('Encounter' if encounter else 'Patrol' if patrol else 'Reel')
fps=30 if patrol else 24
rate=48000
extended="ENCOUNTER END frames=345" in data
length=345 if extended else 315 if encounter else 216 if patrol else 696
assert (f'ENCOUNTER END frames={length} npc=0' if encounter else 'PATROL END 216' if patrol else 'REEL END 696') in data
assert all(int(a)==int(b) for a,b in re.findall(r'REC (\d+) (\d+) ',data))
if encounter:
    assert all('SENTRY '+a in data for a in ('patrol','chase','burst','low','reload','hurt','fall'))
elif patrol:
    assert 'PATROL ready=1' in data and 'POSE 144' in data
else:
    assert 'THROW ' in data and 'BURST ' in data
    assert all('slot='+str(i) in data for i in range(4))
mix=np.zeros((length*rate//fps,2),np.float32)
for frame,name in re.findall(r'CUE (\d+) (\w+)',data):
    clip='Report' if name=='Enemy' else name
    with wave.open(str(project/'Art'/(clip+'.wav')),'rb') as sound:
        assert sound.getframerate()==rate and sound.getnchannels()==1
        a=np.frombuffer(sound.readframes(sound.getnframes()),dtype='<i2').astype('f')/32768
    level={'Enemy':.32,'Boom':.97,'Report':.58,'Crack':.86,'DrawGear':.4,'Cycle':.46}.get(name,.62)
    for offset,gain in [(0,1),(.079,.21),(.173,.11),(.32,.043)]:
        for ch in range(2):
            start=int(frame)*rate//fps+int(rate*offset*(1+.09*ch))
            part=mix[start:start+len(a),ch]
            part+=level*gain*a[:len(part)]
mix[-rate//5:]*=np.linspace(1,0,rate//5)[:,None]
with wave.open('reel.wav','wb') as wav:
    wav.setparams((2,2,rate,0,'NONE',''))
    wav.writeframes(np.int16(30500*np.tanh(mix)).tobytes())
def run(*args):
    subprocess.run([ff,'-nostdin','-loglevel','error',*map(str,args)],check=True)
movie=output/('Encounter.mp4' if encounter else 'Patrol.mp4' if patrol else 'Ridge.mp4')
args=[ff,'-loglevel','error','-f','rawvideo','-pix_fmt','bgra','-s','1920x1080','-r',str(fps),'-i','pipe:0',
      '-i','reel.wav','-vf','scale=out_color_matrix=bt709,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
      '-c:v','libx264','-threads','10','-preset','fast','-crf','15','-g','24','-bf','0','-sc_threshold','0','-c:a','aac','-b:a','192k','-movflags','+faststart',str(movie)]
sheet=Image.new('RGB',(4*480,5*270))
samples=[20,28,69,78,148,154,193,199,266,277,312,318,392,406,411,435,517,534,568,590]
if patrol:samples=[10,22,49,66,88,95,98,101,105,108,111,114,118,122,125,130,136,140,148,180]
if encounter:samples=[6,22,40,50,58,66,80,90,99,112,128,141,162,182,200,230,259,279,301,339 if extended else 312]
with subprocess.Popen(args,stdin=subprocess.PIPE) as pipe:
    for i in range(length):
        buf=(frames/f'{i:05d}.bgra').read_bytes()
        assert len(buf)==1920*1080*4
        if i in samples:
            im=Image.frombytes('RGB',(1920,1080),buf,'raw','BGRX')
            j=samples.index(i)
            sheet.paste(im.resize((480,270)),(j%4*480,j//4*270))
        pipe.stdin.write(buf)
    pipe.stdin.close()
    assert pipe.wait()==0
sheet.save(output/'check.jpg',quality=94)
if patrol:
    run('-i',movie,'-map','0:v:0','-vf','scale=320:180','-f','framemd5',output/'patrol.md5')
    lines=[l for l in (output/'patrol.md5').read_text().splitlines() if l.startswith('0,')]
    assert len(lines)==length
    print(movie,movie.stat().st_size,len(lines),len(set(l.split(',')[-1] for l in lines)))
    sys.exit(0)
for i,name in enumerate(['rifle','pistol','sniper','knife','grenade']):
    file=output/(name+'.mp4')
    seconds=5 if i<4 else 9
    run('-ss',5*i,'-i',movie,'-t',seconds,'-c','copy','-movflags','+faststart',file)
    run('-i',file,'-vf','scale=240:136','-f','framemd5',name+'.md5')
    lines=[l for l in Path(name+'.md5').read_text().splitlines() if l.startswith('0,')]
    print(name,file.stat().st_size,len(lines),flush=True)
    assert len(lines)==seconds*fps
