"""Plis de tissu : carte de normales calée sur l'atlas des tenues (RG de characters.py).
Utilisé par characters.py (DETAIL : pentes par texel, ajoutées aux plis simulés)."""
import numpy as np, os
from PIL import Image
S=1024; r=np.random.default_rng(11); HERE=os.path.dirname(os.path.abspath(__file__))
def aniso(h,w,ang,lo,sh):
    """bruit étiré : longueur lo le long de l'angle, sh en travers (pixels)"""
    fy=np.fft.fftfreq(h)[:,None]; fx=np.fft.fftfreq(w)[None]; c,s=np.cos(ang),np.sin(ang); u=fx*c+fy*s; v=-fx*s+fy*c
    n=np.fft.ifft2(np.fft.fft2(r.standard_normal((h,w)))*np.exp(-2*np.pi**2*((u*lo)**2+(v*sh)**2))).real; return n/n.std()
def folds(h,w,ang,lo,sh):
    n=aniso(h,w,ang,lo,sh); return 1.15-np.sqrt(n*n+.12)                      # crêtes nettes, creux doux
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
H=np.zeros((S,S)); G=np.zeros((S,S))
def put(x,y,w,h,f):
    X,Y=int(x*S),int(y*S); W,Hh=int(round(w*S)),int(round(h*S)); v,u=np.meshgrid((np.arange(Hh)+.5)/Hh,(np.arange(W)+.5)/W,indexing='ij'); H[Y:Y+Hh,X:X+W]=f(Hh,W,u,v)
def torso(back):
    def f(h,w,u,v):
        side=np.abs(u-.5)*2; d1=folds(h,w,.95,60,9); d2=folds(h,w,np.pi-.95,60,9); d=np.where(u<.5,d2,d1); m=ss(.4,.6,u); d=d2*(1-m)+d1*m
        arm=ss(.12,.42,v)*ss(.98,.55,v)*ss(.15,.62,side); hem=ss(.55,.95,v); bl=folds(h,w,.10,75,11)
        return 2.4*arm*d+2.6*hem*bl+1.0*folds(h,w,np.pi/2-.1,90,16)*ss(.3,.7,v)*(1-hem*.5)+.5*aniso(h,w,.3,40,18)
    return f
put(0,0,.5,.56,torso(0)); put(.5,0,.5,.56,torso(1))
sl=lambda h,w,u,v:2.0*folds(h,w,.22,40,8)*ss(.05,.5,v)+1.2*folds(h,w,-.5,36,9)
put(0,.56,.25,.21,sl); put(.25,.56,.25,.21,sl)
leg=lambda h,w,u,v:2.2*folds(h,w,np.where(1,.55,0),44,9)*ss(.0,.35,u)*ss(.75,.4,u)+2.2*folds(h,w,-.55,44,9)*ss(1,.65,u)*ss(.25,.6,u)+1.5*folds(h,w,np.pi/2,60,12)*ss(.35,1,v)
put(.5,.56,.25,.44,leg); put(.75,.56,.25,.44,leg)
sock=lambda h,w,u,v:1.6*folds(h,w,.06,46,7)*(ss(.3,0,v)+ss(.62,.95,v))+.42*np.sin(u*w*2*np.pi/7)
put(0,.78,.5,.22,sock)
# maille du tissu, très fine
yy,xx=np.mgrid[0:S,0:S]; H[:int(.78*S)]*=.30; H[int(.56*S):,S//2:]*=.30; H[int(.78*S):,:S//2]*=.45; COTES=(slice(int(.82*S),int(.88*S)),slice(S//2,S)); H[COTES]=.45*np.sin(xx[COTES]*2*np.pi/7); H+=.05*np.sin(xx*np.pi/2)*np.sin(yy*np.pi/2)*(yy<.78*S)
# les grands plis viennent maintenant de la simulation (tenues.py) ; ici : maille, côtes, petits froissements
gx=(np.roll(H,-1,1)-np.roll(H,1,1))/2; gy=(np.roll(H,-1,0)-np.roll(H,1,0))/2; k=2.1; gx=np.clip(gx*k,-1.4,1.4); gy=np.clip(gy*k,-1.4,1.4)
DETAIL=np.stack([-gx,-gy],-1)
