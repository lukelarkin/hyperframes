"""Temp music for draft reels. Synthesized locally, placeholder only.
Usage: python3 temp_music.py out.wav --bpm 120 --secs 13 --drop 2.0 --key 57
Kick on every beat, snaps on 2 and 4, a minor bass line, bell arpeggio after the drop,
filtered intro before the drop, clean stop on the last bar."""
import argparse, numpy as np, wave
p=argparse.ArgumentParser(); p.add_argument('out'); p.add_argument('--bpm',type=float,default=120)
p.add_argument('--secs',type=float,default=13); p.add_argument('--drop',type=float,default=2.0); p.add_argument('--key',type=int,default=57)
a=p.parse_args(); SR=44100; n=int(a.secs*SR); mix=np.zeros(n); beat=60/a.bpm
rng=np.random.default_rng(7)
f=lambda m:440*2**((m-69)/12)
def add(sig,t):
    i=int(t*SR); j=min(n,i+len(sig))
    if i<n: mix[i:j]+=sig[:j-i]
def env(L,a_=0.005,d=0.2):
    t=np.arange(int(L*SR))/SR; return np.minimum(t/a_,1)*np.exp(-t/d)
def kick():
    t=np.arange(int(.35*SR))/SR; fr=50+90*np.exp(-t*30); return np.sin(2*np.pi*np.cumsum(fr)/SR)*np.exp(-t*9)*0.9
def snap():
    L=.12; s=rng.standard_normal(int(L*SR)); s=np.diff(s,prepend=0); return s*env(L,.001,.03)*0.35
def tone(m,L,wav='saw',vol=.2,d=.25):
    t=np.arange(int(L*SR))/SR; ph=f(m)*t
    s=2*(ph%1)-1 if wav=='saw' else np.sin(2*np.pi*ph)+0.3*np.sin(4*np.pi*ph)
    return s*env(L,.005,d)*vol
bass=[0,0,3,5,7,7,5,3]; arp=[12,15,19,22,24,22,19,15]
k=0; t=0.0
while t<a.secs-beat*0.5:
    post=t>=a.drop
    add(kick()*(1 if post else .45),t)
    if post and k%2==1: add(snap(),t)
    add(tone(a.key-24+bass[k%8],beat*0.9,'saw',.22 if post else .1,.3),t)
    if post:
        for h in (0,beat/2): add(tone(a.key+arp[(2*k+int(h>0))%8],beat/2,'sin',.09,.18),t+h)
        add(rng.standard_normal(int(.05*SR))*env(.05,.001,.01)*.08,t+beat/2)
    t+=beat; k+=1
# lowpass the intro
i=int(a.drop*SR); y=mix.copy(); al=.06
for x in range(1,i): y[x]=y[x-1]+al*(mix[x]-y[x-1])
mix[:i]=y[:i]
r_in=np.sqrt(np.mean(mix[:i]**2))+1e-9; r_post=np.sqrt(np.mean(mix[i:]**2))+1e-9
mix[:i]*=0.55*r_post/r_in
fade=int(.15*SR); mix[-fade:]*=np.linspace(1,0,fade)
mix=np.tanh(mix*1.2); mix/=np.max(np.abs(mix))+1e-9; mix*=.89
st=np.stack([mix,mix],1); pcm=(st*32767).astype('<i2')
w=wave.open(a.out,'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes()); w.close()
print('wrote',a.out,a.secs,'s at',a.bpm,'BPM')
