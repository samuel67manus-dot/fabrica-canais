"""python3 som.py <id> <voz.wav> : trilha própria por capítulo + efeitos + voz -> tmpi/<id>.som.wav"""
import json,sys,subprocess,numpy as np,soundfile as sf
id,voz=sys.argv[1],sys.argv[2]; E=json.load(open(f'tmpi/{id}.ev.json')); SR=44100; D=E['dur']; n=int(SR*D); r=np.random.default_rng(sum(map(ord,id)))
y=np.zeros(n+SR*3); C={}
def nota(f,d,tipo):
    k=(round(f,1),round(d,2),tipo)
    if k in C: return C[k]
    m=int(SR*d); x=np.arange(m)/SR
    if tipo=='baixo': s=(np.sin(2*np.pi*f*x)+.4*np.sin(4*np.pi*f*x)+.12*np.sin(6*np.pi*f*x))*np.exp(-x*4.5)
    elif tipo=='pizz': s=sum(np.sin(2*np.pi*f*q*x)/q**1.5*np.exp(-x*(5+3*q)) for q in (1,2,3,4,5))
    elif tipo=='marimba': s=np.sin(2*np.pi*f*x)*np.exp(-x*7)+.3*np.sin(2*np.pi*f*3.9*x)*np.exp(-x*22)
    elif tipo=='almofada': s=sum(np.sin(2*np.pi*f*(1+dt)*x) for dt in (-.003,0,.004))/3*np.minimum(1,x*1.5)*np.minimum(1,(d-x)*2)
    elif tipo=='bumbo': s=np.sin(2*np.pi*(48*x+30*(1-np.exp(-x*28))/28*2))*np.exp(-x*9)
    elif tipo=='estalo': s=np.diff(r.normal(0,1,m),prepend=0)*np.exp(-x*45)*.6+np.sin(2*np.pi*1900*x)*np.exp(-x*70)*.3
    else: s=np.diff(r.normal(0,1,m),prepend=0)*np.exp(-x*85)
    s=s*np.minimum(1,x*400); C[k]=s; return s
def bota(t,s,a):
    i=int(t*SR); 
    if 0<=i<n: y[i:i+len(s)]+=a*s
hz=lambda m:440*2**((m-69)/12)
PR=[[(45,[57,60,64]),(41,[57,60,65]),(43,[55,59,62]),(40,[56,59,64])],[(38,[57,62,65]),(43,[55,59,62]),(36,[55,60,64]),(45,[57,60,64])],[(40,[55,59,64]),(36,[55,60,64]),(38,[54,57,62]),(47,[54,59,62])],[(43,[55,58,62]),(39,[55,58,63]),(46,[53,58,62]),(38,[54,57,62])]]
BP=[104,96,112,100]; cs=[0]+[c for c in E['cap'] if c>3]+[D]
for i,(a,b) in enumerate(zip(cs,cs[1:])):
    p=PR[i%4]; bt=60/BP[i%4]/2; est=i%3; t=a; k=0
    while t<b-.05:
        c=(k//8)%4; bx,ns=p[c]; q=k%8; fim=b-t<bt*4 and b<D
        if not fim:
            if q in ((0,3,6),(0,4),(0,2,5))[est]: bota(t,nota(hz(bx),.8,'baixo'),.5)
            if est!=1 and q in (1,2,4,5,7): bota(t,nota(hz(ns[(k*2)%3]+(12 if q==5 else 0)),.6,'pizz' if est==0 else 'marimba'),.22)
            if est==1 and q in (0,3,5): bota(t,nota(hz(ns[(k//2)%3]+12),.7,'marimba'),.25)
            if q==0: [bota(t,nota(hz(z),bt*8+.3,'almofada'),.05) for z in ns]
            if k>=16 or i: 
                if q in (0,4) : bota(t,nota(1,.3,'bumbo'),.42)
                if q in (2,6): bota(t,nota(1,.12,'estalo'),.12)
                if q%2: bota(t,nota(1,.06,'x'),.05)
        t+=bt; k+=1
y=y[:n]; f=int(SR*.35); y[-f:]*=np.linspace(1,0,f); y/=np.abs(y).max()+1e-9
S={}
fx=np.zeros(n+SR*3)
for q,nm,v in E['ev']:
    if nm not in S:
        subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f'public/{nm}.mp3','-ac','1','-ar',str(SR),f'tmpi/s_{nm}_{id}.wav'],check=True); S[nm]=sf.read(f'tmpi/s_{nm}_{id}.wav')[0][:int(1.3*SR)]
    i=int(q/30*SR); s=S[nm]; 
    if i<n: fx[i:i+len(s)]+=s*v*.8
v,sr=sf.read(voz); v=np.interp(np.arange(n)/SR,np.arange(len(v))/sr,v,right=0)
env=np.convolve(np.abs(v),np.ones(4410)/4410,'same')[:n]; duck=1-.45*np.clip(env/.05,0,1)
mix=v*.95+y*.17*duck+fx[:n]*.55; sf.write(f'tmpi/{id}.bruto.wav',mix/max(1,np.abs(mix).max()/.98),SR)
subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f'tmpi/{id}.bruto.wav','-af','loudnorm=I=-14:TP=-1.5:LRA=11','-ar','48000','-ac','2',f'tmpi/{id}.som.wav'],check=True); print(id,'som ok',round(D,1))
