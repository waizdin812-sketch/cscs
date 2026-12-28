"""Household foley. Print dry mono 24 kHz PCM for FLanwan::CueAt."""
from pathlib import Path
import sys
import numpy as np
from scipy import signal

rate=24000
rng=np.random.default_rng(32568)
u=rng.uniform
def emit(path):
    path.mkdir(exist_ok=True,parents=True)
    def clip(name,length):
        x=np.zeros(round(rate*length),float)
        def mix(start,amp,duration,low,high=0,tail=.22,attack=.008,slide=0.):
            i=int(start*rate)
            n=min(round(rate*duration),len(x)-i)
            if n<8:return
            t=np.arange(n)/rate
            env=np.minimum(t/max(attack,1e-5),1.)*np.exp(-np.maximum(t-attack,0)/tail)*np.clip((duration-t)*128.,0,1)
            if high:
                taps=signal.butter(2,[low,high],btype='bandpass',output='sos',fs=rate)
                w=signal.sosfilt(taps,rng.standard_normal(n))
                w=w/max(.001,w.std())
            else:w=np.sin(2*np.pi*t*(low+slide*t))
            x[i:i+n]+=amp*env*w
        def write(gain=.8):
            y=signal.sosfilt(signal.butter(2,39,btype='highpass',fs=rate,output='sos'),x)
            y=np.tanh(y/(np.std(y)*7.+1.e-6))
            y[-240:]*=np.linspace(1.,0.,240)
            assert np.isfinite(y).all() and np.abs(y).max()>.02
            samples=np.rint(y*(gain*32760/np.abs(y).max())).astype('<i2')
            print(name,len(samples),np.percentile(np.abs(samples),95))
            (path/(name+'.pcm')).write_bytes(samples.tobytes())
        return mix,write
    for k,name in enumerate(('Stride0','Stride1','Stride2','StairFoot','HomeFoot')):
        step,save=clip(name,.39)
        f=(121,138,116,174,97)[k]
        step(0,.62,.203,61,f*2,.035,.008)
        step(.014,.34,.236,f,tail=.026,slide=-99.)
        step(.069,.45,.214,74,361,.037,.009)
        step(.087,.08,.233,401,1764,.037,.007)
        step(.023,.22 if k!=4 else .037,.14,1200,4850,.021)
        if k==3:
            step(.062,.093,.29,722,tail=.079)
            step(.077,.22,.23,356,tail=.06)
        save(.43 if k==4 else .61)
    rustle,save=clip('Bedding',1.49)
    for start,scale in [(.016,.51),(.431,.34),(.886,.29)]:
        for j in range(34):
            when=start+u(0,.296)
            rustle(when,scale*u(.38,.91),u(.08,.3),u(66,190),u(228,515),.052,.027)
            rustle(when,scale*.29,.13,u(450,1300),u(1301,3700),.05,.039)
    save(.45)
    spring,save=clip('SpringSeat',1.12)
    spring(0,.52,.562,67,260,.197,.086)
    spring(.076,.55,.406,54,tail=.171,slide=-42)
    for i in range(12):
        spring(.138+i*.015,.09,.103,430-11*i,tail=.018,slide=-61)
    spring(.271,.09,.612,175,224,.142,.015)
    save(.48)
    breath,save=clip('SleepAir',4.32)
    for start,b in [(0.,.56),(1.87,.82)]:
        breath(start,.15,1.68,132,443,.63,b)
        breath(start,.126,1.97,641,1123,.468,b)
        breath(start+.13,.061,1.376,1381,3855,.47,b)
    save(.19)
    bell,save=clip('RiseBeep',1.46)
    for n in (0,.705):
        for j in range(3):
            for k,amp in enumerate((.84,.23,.08)):
                bell(n+j*.112,amp,.098,1048.*(k+1),tail=.038,attack=.003)
    save(.245)
    for name,cls in [('PaperSlide',0),('ZipBag',1),('BagDrop',2),('Caster',3)]:
        mix,save=clip(name,1.026)
        if cls==0:
            mix(.073,.23,.543,642,2913,.11,.073)
            for j in range(39):
                mix(.03+j*.009,.18*u(.2,1.),.083,333,1890,.011)
            mix(.395,.45,.3,106,481,.045,.003)
        if cls==1:
            for j in range(52):
                mix(.047+j*.01+j*j*.000041,.213,.065,u(400,1500),u(1623,6983),.012,.002)
            mix(.672,.36,.11,923,4139,.033)
            mix(.772,.32,.073,2034,tail=.022)
        if cls==2:
            mix(.02,1.,.51,63,188,.064)
            mix(.034,.572,.42,120,660,.051)
            mix(.16,.24,.47,1484,4965,.037)
            mix(.222,.092,.21,2144,tail=.05)
        if cls==3:
            for j in range(6):
                mix(u(.01,.46),.25,.287,63,499,.064,.012)
            mix(.047,.19,.492,243,tail=.172,slide=-129)
            mix(.58,.761,.43,47,173,.083)
        save(.57)
    for name,n in [('Bite',31),('Crumbs',15)]:
        mix,save=clip(name,.49 if n>20 else .935)
        for i in range(n):
            v=u(0,.23) if n>20 else u(.04,.742)
            mix(v,u(.08,.39),.069,u(610,2034),u(2406,7441),u(.002,.016),.0014)
            mix(v,.278,.065,u(130,284),u(435,1149),.014)
        save(.65 if n>20 else .28)
    for name,n in [('HomeType',28),('Click',1)]:
        key,save=clip(name,4.12 if n>1 else .191)
        when=.023
        for k in range(n):
            key(when,.55,.159,185,609,.02,.002)
            key(when,.44,.071,1765,6438,.008,.0007)
            key(when+.055,.32,.089,1216,4718,.012,.0014)
            key(when+.004,.37,.102,u(641,820),tail=.021,slide=-187)
            when+=u(.073,.155)+(.235 if k in (7,17,20) else 0)
        save(.59)
    road,save=clip('CoastDrive',5.193)
    t=np.arange(int(rate*5.193))/rate
    f=102+18*np.sin(2.75*t)+34*np.sin(.8*t)+15*(t%1.8)
    for k in range(1,8):
        # Valve train formants and tyre noise without a music track.
        for i in range(48):
            road(i*.106,.22/(1.+k*.67),.21,f[i*rate//10]*k,tail=.106,attack=.061,slide=25*k)
    road(.09,.21,5.009,74,472,.95,.411)
    road(2.713,.107,.81,2214,3497,.193,.138)
    save(.42)
if __name__=='__main__':emit(Path(sys.argv[1]))
