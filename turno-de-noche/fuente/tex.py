import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
R=np.random.default_rng(3)
def noise(n,s):
    a=R.random((max(2,n//s),)*2)*255
    return np.asarray(Image.fromarray(a.astype('uint8')).resize((n,n),Image.BICUBIC),float)/255-.5
def F(n,s,w=None):
    f=ImageFont.truetype(f'fonts/{n}.ttf',s)
    if w:
        try:f.set_variation_by_axes([w])
        except Exception:pass
    return f
n=1024
im=Image.new('RGB',(n,n),(206,178,84));d=ImageDraw.Draw(im)
for x in range(0,n,128):
    d.rectangle([x,0,x+10,n],fill=(186,157,66))
    for y in range(-64,n,64):
        d.line([(x+30,y+40),(x+69,y),(x+108,y+40)],fill=(190,160,68),width=7)
a=np.asarray(im,float)*(1+.16*noise(n,170)[...,None]+.10*noise(n,40)[...,None]+.05*noise(n,2)[...,None])
Image.fromarray(a.clip(0,255).astype('uint8')).save('tex/wall.png')
a=np.array([128,104,58.])*(1+.5*noise(n,2)[...,None]+.25*noise(n,120)[...,None]);Image.fromarray(a.clip(0,255).astype('uint8')).save('tex/carpet.png')
im=Image.new('RGB',(n,n),(205,198,170));d=ImageDraw.Draw(im)
for k in range(0,n,512):d.rectangle([k-6,0,k+6,n],fill=(130,124,104));d.rectangle([0,k-6,n,k+6],fill=(130,124,104))
for _ in range(5000):
    x,y=R.integers(0,n,2);d.ellipse([x,y,x+3,y+3],fill=(165,158,134))
im.save('tex/ceil.png')
im=Image.new('RGB',(n,n),(196,190,182));d=ImageDraw.Draw(im)
for i in range(2):
    for j in range(2):
        c=(190,184,176) if (i+j)%2 else (120,52,50);d.rectangle([i*512+3,j*512+3,i*512+508,j*512+508],fill=c)
a=np.asarray(im,float)*(1+.12*noise(n,60)[...,None]);Image.fromarray(a.clip(0,255).astype('uint8')).save('tex/tile.png')
def note(lines,out,size=92):
    im=Image.new('RGB',(900,900),(250,226,120));a=np.asarray(im,float)*(1+.07*noise(900,150)[...,None]);im=Image.fromarray(a.clip(0,255).astype('uint8'));d=ImageDraw.Draw(im)
    f=F('Marker',size);y=(900-len(lines)*size*1.15)/2
    for t in lines:
        w=d.textlength(t,font=f);d.text(((900-w)/2,y),t,font=f,fill=(35,25,30));y+=size*1.15
    im.save(out)
note(['NUNCA MIRES','LA CÁMARA','CUATRO'],'tex/note2.png',170)
note(['REGLA ÚNICA:','SI SE DETIENE','EN EL PISO 13,','NO SALGAS'],'tex/note1.png',140)
for t in ['12','11','13']:
    im=Image.new('RGB',(512,320),(10,2,2));d=ImageDraw.Draw(im);f=F('DSEG',230,800);w=d.textlength(t,font=f)
    d.text(((512-w)/2,20),t,font=f,fill=(255,40,20));g=im.filter(ImageFilter.GaussianBlur(14))
    Image.fromarray((np.asarray(im,float)+np.asarray(g,float)*.8).clip(0,255).astype('uint8')).save(f'tex/d{t}.png')
for k in range(1,13):
    im=Image.new('RGB',(200,200),(226,220,205));d=ImageDraw.Draw(im);f=F('Montserrat',110,700);w=d.textlength(str(k),font=f);d.text(((200-w)/2,28),str(k),font=f,fill=(40,35,35));im.save(f'tex/b{k}.png')
a=(R.random((240,320))*200).astype('uint8');Image.fromarray(a).resize((640,480),0).convert('RGB').save('tex/static.png')
for i,(t,c) in enumerate([('JUGUETES',(255,90,120)),('CINE',(90,200,255)),('HELADOS',(255,190,90)),('ARCADE',(150,120,255))]):
    im=Image.new('RGB',(1024,256),(14,12,20));d=ImageDraw.Draw(im);f=F('Montserrat',170,900);w=d.textlength(t,font=f);d.text(((1024-w)/2,20),t,font=f,fill=c);im.save(f'tex/s{i}.png')
