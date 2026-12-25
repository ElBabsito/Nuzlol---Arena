from PIL import Image,ImageDraw,ImageFilter
im=Image.open('p-tireur.png').convert('RGBA');W,H=im.size
f=im.crop((4,138,72,194)).rotate(-90,expand=True);f=f.crop(f.getbbox());f.save('p-plume.png')
o=im.copy();px=o.load();s=im.load()
for y in range(H):
    t=abs(y-168)/168;xb=int(192-62*max(0,(t-.12)/.88)**1.15)
    for x in range(W):
        if x<xb-17 and 40<y<296: px[x,y]=(0,0,0,0)
        if 141<=y<=190 and (x<174 or x>209): px[x,y]=(0,0,0,0)
for y in range(156,175):
    for x in range(174,210): px[x,y]=s[x,143+(y-156)*13//19]
# corde droite, peinte derrière le bois (dessin en 4x puis réduit)
c=Image.new('RGBA',(W*4,H*4));d=ImageDraw.Draw(c);d.line((145*4,42*4,145*4,294*4),fill=(38,28,20,255),width=22);d.line((145*4,42*4,145*4,294*4),fill=(196,180,146,255),width=11)
c=c.resize((W,H),Image.LANCZOS);c.alpha_composite(o);c=c.crop((120,0,212,H));c.save('p-arc.png');print(c.size,f.size)
S=Image.new('RGB',(700,720),(74,47,28));b=c.resize((c.width*2,H*2));S.paste(b,(20,20),b);S.save('/tmp/w/dbg.png')
