import subprocess, numpy as np, wave, sys, json
WORK = sys.argv[2]
SR=48000
def load(n):
    raw=subprocess.run(["ffmpeg","-v","error","-i",f"{WORK}/{n}.mov","-ac","2","-ar",str(SR),"-f","s16le","-"],capture_output=True).stdout
    return np.frombuffer(raw,dtype=np.int16).astype(np.float32).reshape(-1,2)/32768
src={n:load(n) for n in "ABCD"}
def seg(n,t0,t1,gain_db=0,fi=0.03,fo=0.03):
    x=src[n][int(t0*SR):int(t1*SR)].copy()*10**(gain_db/20)
    a=int(fi*SR); b=int(fo*SR)
    if a: x[:a]*=np.linspace(0,1,a)[:,None]
    if b: x[-b:]*=np.linspace(1,0,b)[:,None]
    return x
def place(buf,x,t):
    i=int(t*SR); j=min(len(buf),i+len(x)); buf[i:j]+=x[:j-i]
def loop_to(x,dur,xf=0.15):
    n=int(dur*SR); out=np.zeros((n,2),np.float32); pos=0; k=int(xf*SR)
    while pos<n:
        y=x.copy(); y[:k]*=np.linspace(0,1,k)[:,None]; y[-k:]*=np.linspace(1,0,k)[:,None]
        j=min(n,pos+len(y)); out[pos:j]+=y[:j-pos]; pos+=len(y)-k
    return out
plan=json.load(open(sys.argv[1])); total=plan["frames"]/30
buf=np.zeros((int(total*SR),2),np.float32)
for it in plan["audio"]:
    if it.get("loop"):
        x=loop_to(seg(it["src"],it["t0"],it["t1"],it.get("gain",0),0,0),it["dur"])
        a=int(it.get("fi",0.05)*SR); b=int(it.get("fo",0.05)*SR); x[:a]*=np.linspace(0,1,a)[:,None]; x[-b:]*=np.linspace(1,0,b)[:,None]
    else:
        x=seg(it["src"],it["t0"],it["t1"],it.get("gain",0),it.get("fi",0.03),it.get("fo",0.03))
    place(buf,x,it["at"])
pk=np.abs(buf).max(); print("peak",pk)
if pk>0.89: buf*=0.89/pk
w=wave.open(sys.argv[3],"wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((buf*32767).astype(np.int16).tobytes()); w.close()
