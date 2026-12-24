"""Découpe un enregistrement de crosse et de balle en bruitages pour le jeu.
Lancer : python tools/crosse.py enregistrement.wav   (mono, 48 kHz, 16 bits) → game/assets/crosse.bin
Fichier produit : entiers 16 bits, 44,1 kHz ; cases de même longueur, d'abord NC claquements (du plus sourd au plus vif), puis NS chocs sourds."""
import sys,os,wave,numpy as np
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../game/assets/crosse.bin'); SR,NC,NS,DUR=44100,12,6,.30
w=wave.open(sys.argv[1]); sr=w.getframerate(); assert w.getnchannels()==1 and w.getsampwidth()==2
x=np.frombuffer(w.readframes(w.getnframes()),'<i2')/32768
def band(s,lo,hi):
    f=np.fft.rfftfreq(len(s),1/sr); g=1/(1+(lo/np.maximum(f,1e-3))**6)/(1+(f/hi)**8); return np.fft.irfft(np.fft.rfft(s)*g,len(s))
X=band(x,110,17000); G=band(x,140,3000); h=sr//200; n=len(x)//h
E=lambda s:np.sqrt((s[:n*h].reshape(n,h)**2).mean(1))
hi=E(band(x,1200,17000)); lo=E(band(x,140,800)); L=int(DUR*sr)
def coups(e,seuil,ecart):
    o=[];i=2
    while i<n-int(DUR*200)-2:
        if e[i]>seuil and e[i]>4*np.median(e[max(0,i-12):i-1]): o.append(i); i+=ecart
        else: i+=1
    return o
H=coups(hi,.03,30); T=[i for i in coups(lo,.012,14) if hi[i-2:i+12].max()<.012]
def prend(src,i,suite):
    """début calé sur l'attaque ; refusé si un autre choc tombe dans la queue"""
    a=max(0,(i-3)*h); s=src[a:a+L+8*h]; p=np.abs(s[:12*h]).max(); d=max(0,int(np.argmax(np.abs(s)>.16*p))-int(.0012*sr)); s=s[d:d+L].copy()
    q=lambda u,v:np.sqrt((s[int(u*sr):int(v*sr)]**2).mean()); return s,max(q(.07,.11),q(.11,.15),q(.15,.20),q(.20,.25))/q(0,.04)
def finir(s,rms,tau):
    t=np.arange(L)/sr; s=s*np.exp(-np.maximum(0,t-.05)/tau); s[:40]*=np.linspace(0,1,40); s[-600:]*=np.linspace(1,0,600); s/=np.abs(s).max(); m=int(.05*sr); a,b=1.,60.
    for _ in range(40):                                  # pointes arrondies jusqu'au corps de son voulu
        k=(a*b)**.5; y=np.tanh(s*k)/np.tanh(k); r=np.sqrt((y[:m]**2).mean()); a,b=(k,b) if r<rms else (a,k)
    y*=.95/np.abs(y).max(); u=np.arange(int(DUR*SR))/SR; return np.interp(u,t,y),k
c=[]
for i in H:
    s,q=prend(X,i,1); f=np.abs(np.fft.rfft(s))**2; fr=np.fft.rfftfreq(L,1/sr); c.append((q,(f*fr).sum()/f.sum(),i,s))
c.sort(key=lambda z:z[0]); c=sorted(c[:NC],key=lambda z:z[1])
d=sorted([(prend(G,i,0)[1],i,prend(G,i,0)[0]) for i in T],key=lambda z:z[0])[:NS]
print(len(H),'claquements,',len(T),'chocs sourds'); o=[]
for q,ce,i,s in c: y,k=finir(s,.22,.055); o.append(y); print(f'claquement {i/200:.2f}s centre {ce:.0f} Hz queue {q:.2f} arrondi {k:.1f}')
for q,i,s in d: y,k=finir(s,.22,.06); o.append(y); print(f'sourd {i/200:.2f}s queue {q:.2f} arrondi {k:.1f}')
assert len(o)==NC+NS; np.round(np.concatenate(o)*32767).astype('<i2').tofile(OUT); print(os.path.getsize(OUT),'octets')
