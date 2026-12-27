"""Original non-musical sound design. 24 kHz PCM16 mono."""
import numpy as np,sys,wave
from scipy.signal import butter,sosfilt,fftconvolve
from pathlib import Path
p=Path(sys.argv[1]);p.mkdir(exist_ok=True)
fs=24000
rng=np.random.default_rng(731)
def layer(name,d):
    global t,name0,s
    name0=name
    t=np.arange(fs*d)/fs;s=t*0
def noise(lo,hi):
    y=sosfilt(butter(3,[lo,hi],fs=fs,btype='bandpass',output='sos'),rng.standard_normal(len(t)))
    return y/y.std()
def env(x,w):return np.exp(-((t-x)/w)**2)
def wobble(h):return np.sin(np.cumsum(np.broadcast_to(h,t.shape))*2*np.pi/fs)
def hit(x,k):
    return (t>x)*np.exp(-k*np.maximum(t-x,0))
def write(loop=False):
    global s
    if loop:
        n=fs*2;f=np.linspace(0,1,n)
        s[:n]=s[:n]*f+s[-n:]*(1-f);s=s[:-n]
    else:
        impulse=rng.standard_normal(fs)*np.exp(-np.arange(fs)/3400)
        s+=.014*fftconvolve(s,impulse)[:len(s)]
        s*=np.clip(t*90,0,1)*np.clip((t[-1]-t)*4,0,1)
    s=s-s.mean()
    data=np.int16(s*(21000 if loop else 27800)/np.max(abs(s)))
    print(name0,len(data)/fs,np.std(data),abs(int(data[-1])-int(data[0])))
    assert np.std(data)>300 and abs(int(data[-1])-int(data[0]))<2000
    data.astype('<i2').tofile(p/(name0+'.pcm'))
    preview.append(data)
preview=[]
layer('HollowPines',16)
s=noise(52,156)*(.36+.18*np.sin(t*1.32))+.24*noise(265,340)*env(6,4)+.11*noise(840,2410)*(.7+.52*np.sin(t*3.5))
s+=.19*noise(480,492)*(env(3,1.1)+env(11,.86))
write(True)
layer('FlueDraft',15)
s=.41*noise(83,116)+.21*noise(310,650)*(.7+.23*np.cos(t*2.4))+.33*noise(183,190)*env(6,3)
s+=.15*noise(780,796)*env(9,1.4)
write(True)
for i in range(2):
    layer('Whisper'+str(i),4)
    # Exhalation through changing cavities, no dialogue.
    a=.42+.19*i
    s=(.4*noise(600,790)+.6*noise(1160,1540)+noise(2600,4500)*.31)*(env(a,.14)+env(a+.68,.32)+.55*env(a+1.54,.45))
    s+=noise(381,416)*env(1.6,.62)*.39
    write()
    layer('Clatter'+str(i),4)
    for k,x in enumerate([.07,.31+.19*i,.81,1.06,1.21,1.33,1.4]):
        s+=(.45*noise(1560,5600)*hit(x,85)+noise(80,413)*hit(x,25)*.66+wobble(711-32*k+i*173)*.39*hit(x,8))/(1+k*.32)
    write()
layer('RustHinge',5)
y=wobble(250+62*np.sin(4*t)+noise(18,27)*2)
s=(y**5+.24*noise(783,896)+.12*noise(1600,1820))*(env(.65,.36)+.7*env(2,.61))
s+=noise(68,236)*hit(3,16)*.92
write()
layer('GateKnock',4)
for x,g in [(.17,1),(.58,.6),(1.66,.73)]:
    s+=g*hit(x,16)*(noise(140,320)+.56*noise(790,1740))
write()
with wave.open(str(p/'foley.wav'),'wb') as f:
    f.setparams((1,2,fs,0,'NONE',''));f.writeframes(np.concatenate([v[:3*fs] for v in preview]).astype('<i2').tobytes())
