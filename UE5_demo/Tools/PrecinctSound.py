"""Render mono 24 kHz signed 16-bit island cues in a staging directory."""
from pathlib import Path
import sys
import numpy as np
from scipy.signal import butter, sosfilt

out=Path(sys.argv[1])
out.mkdir(exist_ok=False,parents=True)
rng=np.random.default_rng(135)
hz=24000
tau=2*np.pi

def clock(seconds):
    return np.arange(round(seconds*hz))/hz

def save(name,x,peak=.8,loop=False):
    y=x-x.mean()
    if not loop:
        y*=np.clip(np.minimum(np.arange(len(y)),np.arange(len(y))[::-1])/80,0,1)
    pcm=np.rint(y*(32767*peak/np.max(np.abs(y)))).astype('<i2')
    level=np.sqrt(np.mean((pcm/32768.)**2))
    assert .01<level<.5 and np.max(np.abs(pcm.astype(float)))<31130
    if loop:
        assert abs(int(pcm[0])-int(pcm[-1]))<=np.max(np.abs(np.diff(pcm.astype(float))))+1
    pcm.tofile(out/(name+'.pcm'))
    print(name,len(pcm)/hz,'s RMS',round(20*np.log10(level),2),'dBFS')

def noise(t,lo,hi):
    y=sosfilt(butter(3,[lo,hi],fs=hz,btype='bandpass',output='sos'),rng.normal(size=t.shape))
    return y/y.std()

def impact(t,when,decay,lo,hi):
    d=np.maximum(0,t-when)
    return np.minimum(1,d*1200)*np.exp(-d/decay)*noise(t,lo,hi)

# Smooth pitch ramps. Enforce integer cycles at the seam for each harmonic.
for name,cycles,centre,span in [('SirenVan',2,940,305),('SirenCar',6,1080,345)]:
    t=clock(4.8)
    angle=tau*t*cycles/4.8
    freq=centre-span*np.cos(angle)+32*np.sin(2*angle)
    phase=np.cumsum(freq)/hz
    phase=tau*phase*round(phase[-1])/phase[-1]
    horn=np.sin(phase)+.33*np.sin(2*phase+.36)+.18*np.sin(3*phase)+.054*np.sin(5*phase)
    y=np.tanh(1.4*horn)*(.85-.15*np.cos(angle))
    save(name,y+.12*np.roll(y,341)+.062*np.roll(y,851),.56,loop=True)

t=clock(1.05)
# Short radio squelch with a double call alert.
ptt=.17*impact(t,0,.075,480,3600)+.21*impact(t,.83,.032,480,4000)
for start in (.108,.36):
    ramp=np.minimum(t-start,start+.18-t)
    ptt+=np.clip(ramp/.009,0,1)*(.61*np.sin(tau*1030*t)+.12*np.sin(tau*2060*t))
save('Dispatch',ptt,.57)
t=clock(1.72)
pulse=(t%0.51)
alert=np.clip(np.minimum(pulse,.345-pulse)*60,0,1)
save('Outbreak',alert*(np.sin(tau*(810*t-9*np.cos(tau*t/.17)))+.25*np.sin(tau*1620*t)),.53)
t=clock(.64)
slam=impact(t,.016,.027,870,6310)+1.7*impact(t,.095,.07,52,254)+.47*impact(t,.108,.04,550,3470)
save('CruiserDoor',slam+.48*impact(t,.133,.11,104,145))
t=clock(1.82)
magazine=np.zeros(len(t))
for at,gain in [(.045,.6),(.118,.86),(.264,.52),(.935,.4),(1.,1.),(1.317,.68),(1.393,.91)]:
    magazine+=gain*(impact(t,at,.015,1470,9170)+impact(t,at+.007,.033,440,1100))
save('UspMagazine',magazine)
t=clock(.96)
# Layer the report, mechanical return and early outdoor reflections.
shot=impact(t,.009,.011,980,9600)+1.3*impact(t,.01,.039,86,520)+.65*impact(t,.018,.061,360,3300)
shot+=.31*impact(t,.089,.016,1860,6900)+.18*impact(t,.097,.023,720,1760)
shot=np.tanh(1.6*shot)
save('UspReport',shot+.23*np.roll(shot,2636)+.14*np.roll(shot,3810)+.11*impact(t,.09,.19,230,1950),.93)
t=clock(.55)
save('Arcade',sum(np.exp(-np.maximum(t-s,0)*19)*np.clip((t-s)*900,0,1)*
    np.tanh(2.4*np.sin(tau*(f*t-900*np.maximum(t-s,0)**2))) for s,f in [(.02,964),(.163,727)]),.56)
t=clock(2.1)
# Intermittent projector mechanism and film transport.
save('Projector',np.sin(np.pi*t/2.1)**2*(.24*noise(t,120,720)+
     (1+np.cos(tau*24*t))**3*.07*noise(t,1610,5650)+.23*np.sin(tau*96*t)))
t=clock(1.28)
save('Register',impact(t,.025,.058,750,6700)+.5*impact(t,.1,.18,90,260)+
     1.08*np.sin(tau*2158*t)*np.exp(-5.6*t)+.52*np.sin(tau*3403*t)*np.exp(-8*t))
