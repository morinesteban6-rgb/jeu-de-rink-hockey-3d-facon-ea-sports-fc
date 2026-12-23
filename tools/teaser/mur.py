import glob,random,os
from PIL import Image
L=sorted(glob.glob('/home/user/jeu-de-rink-hockey-3d-facon-ea-sports-fc/game/assets/logos/*.webp'));print(len(L));random.seed(5);random.shuffle(L)
top=[x for x in L if os.path.basename(x)[:-5] in('PLO','STO','DIN','VEN','BAR','POR','BEN','SCP','LIC','REU')];L=L+L[:18]
C=230;cols=18;rows=8;im=Image.new('RGB',(cols*C,rows*C),(8,12,26))
for i in range(cols*rows):
    l=Image.open(L[i]).convert('RGBA');l.thumbnail((160,160),Image.LANCZOS);x,y=(i%cols)*C,(i//cols)*C;t=Image.new('RGB',(C-16,C-16),(22,30,56) if (i%cols+i//cols)%2 else (17,24,46));im.paste(t,(x+8,y+8));im.paste(l,(x+(C-l.width)//2,y+(C-l.height)//2),l)
im.save('mur.png')
