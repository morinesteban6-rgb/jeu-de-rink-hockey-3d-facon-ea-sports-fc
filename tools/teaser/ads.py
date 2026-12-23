from PIL import Image,ImageDraw
W,H=4096,96;i=Image.new('RGB',(W,H),(5,6,9));d=ImageDraw.Draw(i);l=Image.open('/home/user/jeu-de-rink-hockey-3d-facon-ea-sports-fc/game/assets/hc27.png').convert('RGBA');l=l.crop(l.getchannel('A').getbbox());l=l.resize((round(l.width*62/l.height),62),Image.LANCZOS);w=Image.new('RGBA',l.size,'white');w.putalpha(l.getchannel('A'))
for k in range(8):
    x=k*512
    if k%2:d.rectangle((x,0,x+511,H),fill=(255,90,31))
    q=w if k%2 else l;i.paste(q,(x+256-q.width//2,17),q)
i.save('ads.png')
