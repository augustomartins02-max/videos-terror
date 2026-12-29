
import numpy as np
from tex import F,note,noise
from PIL import Image,ImageDraw,ImageFilter
R=np.random.default_rng(8);n=1024
def cen(d,t,f,y,W,c):w=d.textlength(t,font=f);d.text(((W-w)/2,y),t,font=f,fill=c)
note(['SI SUENA','TRES VECES,','NO DIGAS','TU NOMBRE'],'tex/note4.png',150)
note(['SIEMPRE','TIENEN QUE','SER CUATRO'],'tex/note6.png',160)
for i,l in enumerate('LEO'):
    im=Image.new('RGB',(200,240),(236,232,220));d=ImageDraw.Draw(im);cen(d,l,F('Montserrat',210,900),-14,200,(24,26,40));im.save(f'tex/l{i}.png')
im=Image.new('RGB',(1024,205),(12,8,4));d=ImageDraw.Draw(im);cen(d,'N13  ÚLTIMO',F('Montserrat',140,800),14,1024,(255,170,30));im.save('tex/dbus.png')
im=Image.new('RGB',(600,950),(18,60,70));d=ImageDraw.Draw(im);d.rectangle([30,30,570,920],outline=(240,230,200),width=8);cen(d,'N13',F('Montserrat',210,900),110,600,(255,205,80));cen(d,'LÍNEA NOCTURNA',F('Montserrat',52,800),380,600,(240,236,220));cen(d,'ÚLTIMO: 03:00',F('Montserrat',56,800),560,600,(240,236,220));im.save('tex/ad.png')
im=Image.new('RGB',(1024,420),(196,186,160));d=ImageDraw.Draw(im);d.rectangle([20,20,1003,399],outline=(150,30,30),width=14);cen(d,'PISCINA',F('Montserrat',150,900),40,1024,(150,30,30));cen(d,'CERRADA',F('Montserrat',150,900),205,1024,(150,30,30));a=np.asarray(im,float)*(1+.3*noise(1024,90)[:420,:,None]);Image.fromarray(a.clip(0,255).astype('uint8')).save('tex/cerrada.png')
a=np.array([46,48,54.])*(1+.7*noise(n,2)[...,None]+.8*noise(n,200)[...,None]);Image.fromarray(a.clip(0,255).astype('uint8')).save('tex/asph.png')
def tiles(k,c,g,v,out,wear=.12):
    im=Image.new('RGB',(n,n),g);d=ImageDraw.Draw(im);s=n//k
    for i in range(k):
        for j in range(k):q=1+v*(R.random()-.5);d.rectangle([i*s+3,j*s+3,i*s+s-3,j*s+s-3],fill=tuple(int(min(255,x*q)) for x in c))
    a=np.asarray(im,float)*(1+wear*noise(n,120)[...,None]);Image.fromarray(a.clip(0,255).astype('uint8')).save(out)
tiles(8,(196,206,200),(120,130,126),.10,'tex/deck.png',.3);tiles(16,(110,196,204),(200,220,220),.3,'tex/ptile.png')
# tiling caustics: distance to second-nearest minus nearest random point
P=R.random((26,2));yy,xx=np.mgrid[0:512,0:512]/512
D=np.stack([np.hypot(np.minimum(abs(xx-p[0]),1-abs(xx-p[0])),np.minimum(abs(yy-p[1]),1-abs(yy-p[1]))) for p in P]);D.sort(0);c=np.exp(-(D[1]-D[0])*34)
def cau(base,hi,out,t=None):
    a=np.array(base,float)*(1-c[...,None])+np.array(hi,float)*c[...,None]
    if t:
        T=np.asarray(Image.open(t).resize((512,512)),float)/200;a=a*T
    Image.fromarray(a.clip(0,255).astype('uint8')).resize((1024,1024),3).save(out)
cau((18,120,140),(170,255,250),'tex/pfloor.png','tex/ptile.png');cau((6,30,38),(150,250,255),'tex/pceil.png')
