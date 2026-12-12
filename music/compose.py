"""灯影随潮 / Lanterns on the Tide, original short score for the Sydney scene.
Requires NumPy, SciPy and FFmpeg w/ libmp3lame. All sounds are synthesized here;
no recordings, plugins, MIDI files, samples or external assets. Standalone app
only needs the resulting MP3 payload. Two 0.5s circular handles protect the
46.0s interior from gapless metadata and MP3 priming differences across browsers.
"""
from pathlib import Path
from subprocess import run
import math, re
import numpy as np
from scipy import fft, signal

here = Path(__file__).resolve().parent
S, T = 32000, 46
N = S*T
bar, beat = T/16, T/64
rng = np.random.default_rng(735914)
tau = 2*math.pi
piano, air, throw = (np.zeros((N,2), dtype=np.float32) for _ in range(3))

def midi(name):
    if not isinstance(name,str): return name
    return (int(name[-1])+1)*12 + {'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11}[name[0]]+('#' in name)
def hz(note):
    return 440*2**((midi(note)-69)/12)
def env(t,delay,length):
    return (1-np.exp(-t/delay))*np.exp(-t/length)
def buf(seconds):
    return np.arange(round(S*seconds))/S
def pan(amount):
    return np.sqrt(np.array([1-amount,1+amount]))
def wrap(bus,sec,x):
    start=round(sec*S)%N
    l=min(N-start,len(x))
    bus[start:start+l]+=x[:l]
    if l<len(x): bus[:len(x)-l]+=x[l:]
def noise(seconds,frange):
    u=rng.standard_normal(round(S*seconds))
    u=signal.sosfilt(signal.butter(2,frange,'band',fs=S,output='sos'),u)
    return u/np.std(u)

# Gentle felt hammers: stretched partials, finite decays, paired imperfect strings,
# and a tiny filtered attack; higher registers give way to the sea air.
def key(pos,note,strength,where=0,kind='felt'):
    f=hz(note); high=f/440
    off=pos*beat + rng.normal(0,.009)
    if kind=='plink':
        t=buf(2.7)
        mod=0.11*np.sin(t*tau*f*1.997)*np.exp(-t/.16)
        z=np.sin(t*tau*f+mod)*env(t,.005,.38) + .14*np.sin(t*tau*f*3.011)*env(t,.002,.11)
        z+=.10*np.sin(t*tau*f*1.003)*env(t,.017,.72)
        z*=strength*.70
    elif kind=='bass':
        t=buf(4.7)
        p=t*tau*f
        z=(np.sin(p)+.38*np.sin(p*2.0005+.3)+.12*np.sin(p*3.001)+.025*np.sin(p*4.004))*env(t,.047,1.43)
        z*=np.clip((4.45-t)/1.44,0,1)**2*strength
    else:
        decay=min(1.5,.91/(high**.39))
        t=buf(min(6.9,6.7*decay))
        z=np.zeros_like(t)
        detune=rng.uniform(.00052,.00131)
        for order,weight in enumerate([1,.39,.19,.088,.061,.033,.019,.012],1):
            if f*order>8500: break
            p=tau*f*order*(1+(.000043+.000027*high)*order*order)*t
            unison=.72*np.sin(p) + .28*np.sin(p*(1+detune)+.27*(order%3))
            e=env(t,.008/(order**.55),decay/(order**.89))
            z+=weight*unison*e
        hit=noise(.13,(350,min(5600,1700+2*f)))
        z[:len(hit)]+=.022*hit*env(t[:len(hit)],.0019,.017)
        z*=strength*min(1.2,high**(-.24))
    z[-140:] *= np.linspace(1,0,140)
    wrap(piano, off, z[:,None]*pan(where))
    if kind!='bass':
        wrap(throw, off, z[:,None]*pan(-where))
def pad(pos,chord,volume=1):
    # Independently wandering stereo harmonics; overlap exactly one beat.
    t=buf(bar+1.66)
    shape=np.sin(.5*np.pi*np.minimum(t/1.12,1))**2
    shape*=np.sin(.5*np.pi*np.clip((bar+1.66-t)/1.75,0,1))**2
    for i,note in enumerate(chord):
        f=hz(note)
        where=(-.4,.42,-.2,.32,-.28)[i%5]
        z=np.zeros((len(t),2))
        for voice in (-1,1):
            q=rng.uniform(-np.pi,np.pi)
            p=tau*f*(1+voice*.0016)*t + .27*np.sin((1.4+voice*.23)*t+q) + q
            y=np.sin(p) + .24*np.sin(2*p+.7) + .107*np.sin(3*p+.45) + .048*np.sin(4*p+.7) + .019*np.sin(6*p+.5)
            a=1+.095*np.sin(2.4*t+q)
            z+=(a*y)[:,None]*pan(where+voice*.34)
        wrap(air,pos*beat-.74, z*(shape*volume*.057*min(1.1,(f/330)**(-.44)))[:,None])

# [bass, inner chord, moving top line]. Each phrase leaves room for the answer.
score=[
 ('D2','A2 D3 F#3 C#4 E4',[(.26,'F#4',.67),(1,'A4',.6),(2.47,'E5',.47),(3.02,'D5',.58)]),
 ('B2','D3 G3 A3 B3 F#4',[(.52,'B4',.57),(2.26,'A4',.45)]),
 ('E2','B2 D3 G3 B3 F#4',[(.06,'G4',.58),(.79,'E4',.44),(2.03,'B4',.55),(3.47,'F#5',.39)]),
 ('A2','E3 G3 B3 D4',[(.06,'E5',.55),(1.79,'C#5',.48),(2.54,'B4',.47)]),
 ('F#2','C#3 E3 A3 C#4',[(.47,'A4',.64),(1.01,'C#5',.5),(2.99,'E5',.5),(3.54,'A5',.34)]),
 ('B2','D3 F#3 A3 D4 E4',[(.54,'F#5',.55),(2.45,'E5',.43),(2.97,'D5',.52)]),
 ('G2','D3 F#3 A3 B3 D4',[(.11,'B4',.58),(1.00,'G4',.43),(1.74,'A4',.5),(3.00,'D5',.43)]),
 ('A2','E3 G3 B3 D4',[(1.44,'B4',.47),(2.48,'E5',.48),(3.45,'D5',.35)]),
 ('F#2','A2 D3 E3 A3 B3',[(.15,'D5',.6),(1.06,'A4',.5),(2.52,'B4',.61),(3.08,'F#4',.49)]),
 ('G2','D3 F#3 A3 B3 D4',[(.5,'G4',.54),(2.04,'B4',.42),(3.51,'D5',.46)]),
 ('C3','E3 G3 B3 D4 E4',[(.05,'E5',.54),(.80,'G5',.45),(1.55,'D5',.45),(3.01,'B4',.5)]),
 ('B2','D3 F#3 A3 B3 D4',[(.49,'F#4',.51),(1.97,'D5',.51),(2.72,'C#5',.44),(3.53,'B4',.49)]),
 ('E2','B2 D3 G3 B3 F#4',[(0,'G4',.57),(1.45,'B4',.53),(2.04,'E5',.51),(3.05,'F#5',.39)]),
 ('A2','E3 G3 B3 D4',[(.04,'A5',.48),(.78,'E5',.46),(1.50,'D5',.51),(2.52,'C#5',.53)]),
 ('D2','A2 D3 F#3 C#4 E4',[(.11,'D5',.63),(1.53,'A4',.41),(2.25,'F#4',.42)]),
 ('A2','D3 G3 B3 D4 F#4',[(.31,'E4',.4),(1.99,'A4',.45)])]
for i,(bass,notes,melody) in enumerate(score):
    pos=i*4
    chord=notes.split()
    pad(pos,chord,1.15 if i in (10,12,13,14) else 1)
    key(pos+.02,bass,.44 if i not in (3,7,15) else .36,0,'bass')
    # Left hand: staggered, never a block chord. A few low fifths breathe out late.
    places=[(.08,0,.28),(.86,2,.28),(1.59,1,.27),(2.78,3,.22)] if i%2==0 else [(.09,1,.27),(.67,2,.24),(1.78,0,.21),(3.28,2,.23)]
    for when,j,v in places[:3 if i in (3,4,7,11,14,15) else 4]:
        key(pos+when,chord[j],v*rng.uniform(.90,1.09),-.4+.19*j)
    if i in (3,13): key(pos+2.59,'C#4',.21,-.14)
    for when,note,v in melody:
        key(pos+when,note,v,(midi(note)-69)*.021+.055)
# Refracted pinpoints, not a beat; a short rise under the bridge lights.
for pos,note,vol in [(3.66,'A5',.14),(6.92,'F#5',.13),(7.43,'D5',.10),
    (13.26,'B5',.10),(17.58,'A5',.13),(22.14,'D6',.11),(23.77,'A5',.09),
    (27.57,'B5',.13),(28.42,'F#5',.10),(35.52,'E5',.15),(38.48,'A5',.11),
    (41.9,'D6',.10),(43.55,'B5',.09),(45.05,'F#5',.13),(50.66,'B5',.10),
    (51.34,'D6',.10),(51.75,'F#6',.085),(52.55,'A6',.075),(53.56,'E6',.08),
    (55.46,'A5',.11),(58.83,'E5',.11),(61.12,'B5',.10)]:
    key(pos,note,vol,rng.choice([-.51,.58]),'plink')

def circulate(x,h):
    y=signal.oaconvolve(x,h,mode='full')
    y[:len(y)-len(x)]+=y[len(x):]
    return y[:len(x)]
def reverb(x):
    t=buf(3.8)
    # Early reflections are pushed out of the attack; tail loses treble first.
    ir=noise(3.8,(140,4750))*np.exp(-t/.34)+noise(3.8,(175,1580))*np.exp(-t/.68)
    ir*=np.minimum(t/.07,1)**2
    ir*=.21/np.linalg.norm(ir)
    ir[int(.035*S)]+=.078
    ir[int(.053*S)]+=.044
    return circulate(x,ir)
for c in range(2):
    piano[:,c]+=reverb(throw[:,c]*.75+throw[:,1-c]*.25+air[:,1-c]*.79)
    piano[:,c]+=.095*np.roll(throw[:,c],round(beat*S*.755))+.042*np.roll(throw[:,1-c],round(beat*S*1.51))

# Water: slow stereo swells with an occasional glint. Circularly filter the noise.
def band(lo,hi):
    f=fft.rfftfreq(N,1/S)
    w=1/np.sqrt((1+(lo/(f+.1))**6)*(1+(f/hi)**6))
    z=fft.irfft(fft.rfft(rng.standard_normal(N))*w)
    return z/np.std(z)
t=buf(T)
swell=(.5+.5*np.sin(tau*t*8/T+.62*np.sin(tau*t*3/T)))**2
shared=band(105,590)
for c in range(2):
    wave=.4+.3*np.sin(tau*t*9/T+2*c)+.2*np.sin(tau*t*14/T+c)
    air[:,c]+=(shared*.58+band(190,790)*.77)*(.013+.007*swell)
    air[:,c]+=band(690,3400)*(.003+(.007+.006*wave)*swell)+band(3000,6300)*(.0009+.002*wave)
# One very light saturator. Time-invariant band limit and gain preserve wrap.
mix=(piano+air).astype(np.float64)
for c in range(2):
    f=fft.rfftfreq(N,1/S)
    weight=1/np.sqrt((1+(41/(f+.01))**8)*(1+(f/8600)**10))
    mix[:,c]=fft.irfft(fft.rfft(mix[:,c])*weight)
mix=np.tanh(.70*mix)
mix*=.145/np.sqrt(np.mean(mix**2))
mix*=min(1,.79/np.abs(mix).max())
print('peak',20*np.log10(abs(mix).max()),'rms',10*np.log10(np.mean(mix**2)), 'mono corr',np.corrcoef(mix.T)[0,1])
handles=np.concatenate([mix[-(S//2):],mix,mix[:S//2]]).astype('<f4')
dst=here/'harbour-bgm.mp3'
run(['ffmpeg','-y','-hide_banner','-loglevel','error','-f','f32le','-ar',str(S),'-ac','2','-i','pipe:0',
     '-map_metadata','-1','-codec:a','libmp3lame','-b:a','80k','-joint_stereo','1','-compression_level','1',
     '-metadata','title=Lanterns on the Tide','-write_xing','1',str(dst)],input=handles.tobytes(),check=True)
print(dst.name, dst.stat().st_size,'bytes')
