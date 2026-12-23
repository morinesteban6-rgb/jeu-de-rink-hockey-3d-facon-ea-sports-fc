import sys,os,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from multiprocessing import Pool
W,H,PH=1920,1080,816;Y0=(H-PH)//2
F=lambda s,b=800:ImageFont.truetype(f'bc{b}.ttf',s)
# (image de départ, nombre, dossier/plan, première image du plan)
E=[(0,60,'r/A',0),(60,60,'r/B',6),(120,75,'r/C',0),(195,45,'r/D',0),(240,60,'f/g1_',0),(300,30,'f/g2_',0),(330,30,'f/g3_',0),(360,60,'f/g4_',0),(420,30,'f/g5_',0),(450,30,'f/g6_',0),(480,60,'mur',0),(540,60,'r/W',0),(600,60,'f/g7_',0),(660,30,'f/g8_',0),(690,30,'f/g9_',0),(720,180,'r/T',0)]
# début, fin, texte, taille, position
T=[(18,56,'UNE BALLE.',150,'g'),(66,116,'DIX JOUEURS.',120,'g'),(126,190,'UN SEUL GAGNANT.',150,'g'),(244,298,'LE RINK HOCKEY',170,'g'),(302,356,'COMME EN VRAI.',170,'g'),(362,418,'DRIBBLE.',190,'g'),(421,448,'ARRÊTE.',190,'g'),(451,478,'MARQUE.',190,'g'),(485,538,'126 CLUBS.',230,'c'),(545,598,'CARRIÈRE ET TOURNOIS.',150,'g'),(653,688,'BUT !',230,'c'),(775,900,'BIENTÔT SUR MOBILE',92,'b')]
def text(im,a,b,s,sz,pos,n):
    k=min(1,(n-a+1)/6);o=min(1,(b-n)/5) if b<900 else 1;e=1-(1-k)**3;f=F(int(sz*(1+.35*(1-e))));l=Image.new('RGBA',(W,H),(0,0,0,0));d=ImageDraw.Draw(l);w=d.textlength(s,font=f)
    if pos=='g':x,y=112+(n-a)*.35,Y0+PH-70;an='ls'
    elif pos=='b':x,y=W/2,H-52;an='ms'
    else:x,y=W/2,H/2+sz*.35;an='ms'
    sh=Image.new('RGBA',(W,H),(0,0,0,0));ImageDraw.Draw(sh).text((x,y+6),s,font=f,fill=(0,0,0,210),anchor=an);sh=sh.resize((W//4,H//4)).filter(ImageFilter.GaussianBlur(5)).resize((W,H));l=Image.alpha_composite(sh,l);d=ImageDraw.Draw(l)
    if pos=='g':d.rectangle((84,y-sz*.70,84+12,y-sz*.70+sz*.70*e),fill=(255,90,31,255))
    d.text((x,y),s,font=f,fill=(255,255,255,255),anchor=an);al=int(255*e*o);l.putalpha(l.getchannel('A').point(lambda v:v*al//255));return Image.alpha_composite(im,l)
def frame(n):
    s,c,p,f0=next(q for q in E if q[0]<=n<q[0]+q[1]);i=n-s;z=1
    if p=='r/T':j=min(i,74);z=1+max(0,i-74)*.00022
    else:j=min(i+f0,f0+c-1)
    fn=f'{p}{j:03d}.jpg'
    if not os.path.exists(fn):
        import glob;g=sorted(glob.glob(p+'*.jpg'));fn=g[-1] if g else None
    if p=='mur':fn='mur.png'
    im=Image.open(fn).convert('RGB') if fn else Image.new('RGB',(W,PH))
    if p=='mur':
        u=i/59;e=1-(1-u)**2.5;w=int(1500+(4000-1500)*e);h=w*PH//W;cx,cy=2070-60*u,920;im=im.crop((int(cx-w/2),int(cy-h/2),int(cx+w/2),int(cy+h/2))).resize((W,PH),Image.BICUBIC).point(lambda v:int(v*(1-.45*min(1,i/14))))
    else:im=im.resize((W,PH),Image.LANCZOS) if z==1 else im.resize((int(W*z),int(PH*z)),Image.LANCZOS).crop(((int(W*z)-W)//2,(int(PH*z)-PH)//2,(int(W*z)-W)//2+W,(int(PH*z)-PH)//2+PH))
    a=np.asarray(im,np.float32)/255;sm=Image.fromarray((np.clip((a-.72)/.28,0,1)*255).astype('uint8')).resize((W//4,PH//4),Image.BILINEAR);bl=sum(np.asarray(sm.filter(ImageFilter.GaussianBlur(r)).resize((W,PH),Image.BILINEAR),np.float32)/255*g for r,g in((3,.22),(12,.26)))
    if p[0]=='f':a=np.clip((a-.5)*1.10+.48,0,1);a*=np.array([1.02,1.0,1.0])
    a=1-(1-a)*(1-np.clip(bl,0,1))
    fl=max(0,1-i/5) if s in(240,480,600,720) else max(0,.35-i/8) if s>=240 else 0;a=a+(1-a)*fl*.85
    if n<12:a*=n/12
    if s in(60,120,195) and i<5:a*=(i+1)/6
    if n>884:a*=(899-n)/15
    a+=np.random.default_rng(n).normal(0,.010,a.shape[:2])[...,None]
    im=Image.new('RGBA',(W,H),(0,0,0,255));im.paste(Image.fromarray((np.clip(a,0,1)*255).astype('uint8')),(0,Y0))
    for t in T:
        if t[0]<=n<t[1]:im=text(im,*t,n)
    if n>=800:
        d=ImageDraw.Draw(im);v=int(150*min(1,(n-800)/15));d.text((W/2,40),'Jeu indépendant, sans lien officiel avec les clubs et les fédérations.',font=F(34,600),fill=(v,v,v,255),anchor='mt')
    if n>884:im=Image.blend(Image.new('RGB',(W,H)),im.convert('RGB'),(899-n)/15)
    im.convert('RGB').save(f'o/{n:04d}.jpg',quality=94,subsampling=0)
if __name__=='__main__':
    os.makedirs('o',exist_ok=True);L=eval(sys.argv[1])
    with Pool(4) as P:P.map(frame,L,chunksize=4)
