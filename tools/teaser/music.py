import numpy as np,wave
sr=44100;T=30.0;N=int(sr*T);L=np.zeros(N);R=np.zeros(N);rg=np.random.default_rng(3)
def add(x,t,g=1,pan=0,fx=None):
    i=int(t*sr);x=x[:max(0,N-i)];(fx if fx is not None else None)
    L[i:i+len(x)]+=x*g*np.sqrt((1-pan)/2)*1.2;R[i:i+len(x)]+=x*g*np.sqrt((1+pan)/2)*1.2
tt=lambda d:np.arange(int(d*sr))/sr
def fft_f(x,lo=0,hi=2e4,s=.2):
    X=np.fft.rfft(x);f=np.fft.rfftfreq(len(x),1/sr)+1e-3;X*=1/(1+(f/hi)**6)*(1/(1+(lo/f)**6) if lo else 1);return np.fft.irfft(X,len(x))
def saw(f,d,det=(0,)):
    t=tt(d);return sum(2*((f*2**(c/1200)*t+k*.37)%1)-1 for k,c in enumerate(det))/len(det)
def kick(d=.38):t=tt(d);return np.sin(2*np.pi*(48*t+ (150-48)/28*(1-np.exp(-28*t))))*np.exp(-t*8)+.25*rg.normal(size=len(t))*np.exp(-t*260)
def snare():t=tt(.26);return fft_f(rg.normal(size=len(t)),900,9000)*np.exp(-t*17)*1.1+np.sin(2*np.pi*190*t)*np.exp(-t*26)*.5
def hat(d=.05):t=tt(d+.03);return fft_f(rg.normal(size=len(t)),7500)*np.exp(-t/d*3.2)
def boom():t=tt(2.6);return np.sin(2*np.pi*(34*t+70/9*(1-np.exp(-9*t))))*np.exp(-t*1.7)+fft_f(rg.normal(size=len(t)),0,700)*np.exp(-t*5)*.6
def riser(d):
    t=tt(d);n=rg.normal(size=len(t));o=np.zeros(len(t));B=2048
    for k in range(0,len(t),B):
        q=k/len(t);seg=n[max(0,k-B):k+2*B];s=fft_f(seg,200+3500*q*q,900+9000*q*q);j=min(k,B);o[k:k+B]+=s[j:j+B][:len(o[k:k+B])]
    f=110*2**(2*(t/d)**2);return (o*.7+.25*np.sin(2*np.pi*np.cumsum(f)/sr))*(t/d)**2.2
def crowd(d,f=lambda q:1):
    t=tt(d);n=fft_f(rg.normal(size=len(t)),350,1700)*3;m=1+.35*np.interp(t,np.arange(0,d+.2,.13),rg.normal(size=len(np.arange(0,d+.2,.13))));return n*m*np.vectorize(f)(t/d)*.4
def wood(p=1):t=tt(.12);return fft_f(rg.normal(size=len(t)),700,3800)*np.exp(-t*60)*1.6+np.sin(2*np.pi*620*t)*np.exp(-t*55)*.7*p+np.sin(2*np.pi*170*t)*np.exp(-t*28)*.8*p
def skate(d):
    t=tt(d);return fft_f(rg.normal(size=len(t)),250,1500)*(.5+.5*np.sin(2*np.pi*1.7*t)**2)*np.minimum(1,np.minimum(t*5,(d-t)*5))
def horn():t=tt(1.5);x=saw(196,1.5,(-8,0,7))+saw(247,1.5,(-6,5))+saw(294,1.5,(0,));return fft_f(x,120,2600)*np.minimum(1,t*30)*np.minimum(1,(1.5-t)*6)*.4
nt=lambda s:55*2**(s/12)
# intro 0-8 : tension
for b in range(4):
    d=2.0;t=tt(d+.4);x=fft_f(saw(nt([0,0,-4,-2][b]),d+.4,(-9,0,8)),0,240+130*b)*np.minimum(1,t*3)*np.minimum(1,(d+.4-t)*3);add(x,b*2,.30)
    for s in([0,7,12],[0,7,15],[3,8,12],[5,10,14])[b]:add(fft_f(saw(nt(s+24),d+.4,(-7,6)),200,900+500*b)*np.minimum(1,t*1.2)*np.minimum(1,(d+.4-t)*3),b*2,.05,rg.uniform(-.6,.6))
for t0 in(.33,.4,.53,.6,.73):add(fft_f(rg.normal(size=1800),1800,6000)*np.exp(-np.arange(1800)/300),t0,.16)   # néon qui s'allume
for k in range(4):add(boom(),k*2,[.45,.4,.45,.5][k])
for k in range(8):add(kick(.3),4+k*.5,.28+.03*k)
for k in range(8):add(snare(),7+k*.125,.05+.02*k) if k*.125<.8 else 0
add(skate(2.0),2.0,.30);add(skate(1.0),6.5,.15);add(riser(3.3),4.5,.28);add(wood(),7.30,1.0);add(crowd(8.2,lambda q:.10+.5*q*q),0,.28)
# morceau 8-24
P=[0,-4,3,-2]
for b in range(8):
    t0=8+b*2;r=P[b%4]
    for k in range(4):add(kick(),t0+k*.5,.62)
    for k in(1,3):add(snare(),t0+k*.5,.42)
    for k in range(16):
        if b>=1 or k%2==0:add(hat(.09 if k%4==2 else .035),t0+k*.125,.16 if k%4==2 else .09,.25*(-1)**k)
    for k in(0,3,6,8,11,14):
        t=tt(.24);x=fft_f(saw(nt(r),.24,(-10,0,9)),0,900+250*(b%4))*np.exp(-t*7);add(x,t0+k*.125,.55)
    t=tt(2);duck=np.minimum(1,((t%.5)/.22))**1.2
    for s in(0,3 if r in(0,)else 4,7,12):add(fft_f(saw(nt(r+s+24),2,(-12,-4,5,11)),180,3200)*duck*np.minimum(1,(2-t)*20),t0,.085,.5 if s%2 else -.4)
    if b>=2:
        for k,s in enumerate([12,15,19,15,22,19,15,12,12,15,19,24,22,19,15,19]):
            x=fft_f(saw(nt(s+36+(r if r in(-4,)else 0)*0),.13),300,4200)*np.exp(-tt(.13)*20);add(x,t0+k*.125,.075,.6*(-1)**k)
add(boom(),8,.75);add(boom(),16,.55);add(boom(),20,.45);add(riser(1.9),14.1,.16);add(riser(1.9),22.1,.24)
add(crowd(16.4,lambda q:.5+.3*np.sin(q*9)**2),8,.15)
for t0,p in((8.6,.3),(9.55,.7),(10.5,.6),(11.45,.7),(12.5,.35),(13.3,.4),(14.6,.7),(15.6,.6),(21.65,.9),(22.62,.8)):add(wood(p),t0,.5)
add(horn(),21.75,.42);add(crowd(4.5,lambda q:min(1,q*9)*(1-q)**.8),21.7,.6);add(crowd(1.8,lambda q:min(1,q*8)*(1-q)),9.9,.5)
# final 24-30 : impact, accord tenu, dernier coup
add(boom(),24,1.0);t=tt(5.6)
for s in(0,7,12,16,19,24):add(fft_f(saw(nt(s+12),5.6,(-10,-3,6,11)),60,2600)*np.exp(-t*.62)*np.minimum(1,t*60),24,.13,(s%5-2)/4)
add(boom(),26.5,.55);add(fft_f(rg.normal(size=int(2*sr)),40,900)*np.linspace(0,1,2*sr)**.5*np.linspace(1,0,2*sr),24.2,.35)
X=np.stack([L,R],1)
# réverbération simple
ir=rg.normal(size=(int(1.6*sr),2))*np.exp(-np.arange(int(1.6*sr))/sr*3.6)[:,None];n2=N+len(ir)
for c in(0,1):X[:,c]+=.045*np.fft.irfft(np.fft.rfft(X[:,c],n2)*np.fft.rfft(ir[:,c],n2),n2)[:N]*.35
X=np.tanh(X/np.percentile(np.abs(X),99.7)*.95);X[-int(.8*sr):]*=np.linspace(1,0,int(.8*sr))[:,None]
w=wave.open('music.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(sr);w.writeframes((X*.89*32767).astype('<i2').tobytes());w.close()
print([round(float(np.sqrt((X[int(a*sr):int(a*sr)+2*sr]**2).mean())),2) for a in range(0,30,2)],np.isnan(X).any())
