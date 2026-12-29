import sys,json,subprocess,glob,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import eps,eps2;eps.EPS.update({4:eps2.ep4,5:eps2.ep5,6:eps2.ep6})
from script import EP
W,H,FPS=1080,1920,30
def font(s,w=900):
    f=ImageFont.truetype('fonts/Montserrat.ttf',s);f.set_variation_by_axes([w]);return f
FC=font(84);FT=font(34,800);FM=ImageFont.truetype('fonts/ShareTechMono.ttf',52)
words=json.load(open('words.json'))
R=np.random.default_rng(2)
GR=[np.repeat(np.repeat(R.normal(0,1,(H//2,W//2)).astype('float32'),2,0),2,1) for _ in range(9)]
yy,xx=np.mgrid[0:H,0:W];VG=(1-.42*np.clip((((xx-W/2)/(W*.72))**2+((yy-H*.47)/(H*.66))**2),0,1.4)**1.5).astype('float32')[...,None]
def rainlay(n,ln,w,seed,al):
    q=np.random.default_rng(seed);im=Image.new('L',(W,H+400),0);d=ImageDraw.Draw(im)
    for _ in range(n):x,y=q.integers(-40,W),q.integers(0,H+400-ln);l=int(ln*q.uniform(.6,1));d.line([(x+l*.10,y),(x,y+l)],fill=int(q.integers(90,220)),width=w)
    return np.asarray(im.filter(ImageFilter.GaussianBlur(.9 if w<4 else 2.4)),'float32')
RN=[(rainlay(420,70,2,1,0),2600,.24),(rainlay(120,150,4,2,0),3900,.20)]
def chunks(e,T):
    out=[]
    for i,(s,t,p) in enumerate(EP[e]):
        cur=[]
        ws=[(w,T[i][0]+a,T[i][0]+b) for w,a,b in words[f'{e}_{i:02d}']]
        for w in ws:
            cur.append(w)
            if len(cur)==3 or w[0][-1] in '.,?!:' or sum(len(x[0]) for x in cur)>13:out.append((s,cur));cur=[]
        if cur:out.append((s,cur))
    r=[]
    for j,(s,c) in enumerate(out):
        nx=out[j+1][1][0][1] if j+1<len(out) else 1e9
        r.append((s,c[0][1],min(nx,c[-1][2]+.35),c))
    return r
def caption(im,s,c,t,t0):
    d=ImageDraw.Draw(im);lines=[[]];w=0;sp=d.textlength(' ',font=FC)
    for x in c:
        l=d.textlength(x[0],font=FC)
        if lines[-1] and w+l>900:lines.append([]);w=0
        lines[-1].append((x,l));w+=l+sp
    hi={'leo':(255,196,46),'eco':(255,70,60),'nino':(110,220,255),'tel':(255,70,60)}[s]
    pop=int(14*max(0,1-(t-t0)/.1));y=1290+pop
    for ln in lines:
        x=(W-sum(l for _,l in ln)-sp*(len(ln)-1))/2
        for (wd,a,b),l in ln:
            on=a<=t+.03 and (t<b+.03 or wd is ln[-1][0][0]);d.text((x,y+5),wd,font=FC,fill=(0,0,0),stroke_width=11,stroke_fill=(0,0,0));d.text((x,y),wd,font=FC,fill=hi if on else (255,255,255),stroke_width=8,stroke_fill=(8,6,10));x+=l+sp
        y+=100
def n1(t,k):return np.sin(t*1.9+k)*.5+np.sin(t*3.7+k*2.3)*.3+np.sin(t*6.1+k*.7)*.2
def run(e,frames=None):
    shots,end=eps.EPS[e]();T,_=eps.timing(e);CH=chunks(e,T);N=int(end*FPS);cache={};out=[]
    ff=None
    if frames is None:ff=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {FPS} -i - -i mix{e}.wav -map 0:v -map 1:a -af loudnorm=I=-14:TP=-1.2:LRA=9,aresample=48000 -c:v libx264 -preset medium -crf 19 -maxrate 10M -bufsize 20M -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart -shortest ep{e}.tmp.mp4'.split(),stdin=subprocess.PIPE)
    for n in (frames if frames is not None else range(N)):
        t=n/FPS;i=next((k for k,s in enumerate(shots) if s[0]<=t<s[1]),len(shots)-1);a,b,fps,_,fx=shots[i];nf=max(1,round((b-a)*fps));j=min(nf-1,int((t-a)*fps+1e-6))
        if cache.get('k')!=(i,j):
            im=Image.open(f'fr/{e}_{i:02d}/{j:04d}.jpg').convert('RGB').resize((1150,2044),Image.LANCZOS).filter(ImageFilter.UnsharpMask(2.2,70,2));cache={'k':(i,j),'im':im}
        im=cache['im'];amp=1.0 if fx!='cctv' else 0
        loud=1.0;dx=35+n1(t,1+i)*11*amp;dy=62+n1(t,5+i)*14*amp
        im=im.transform((W,H),Image.AFFINE,(1,0,dx,0,1,dy),Image.BILINEAR)
        A=np.asarray(im,'float32')
        if fx=='cctv':
            g=A.mean(2,keepdims=True);A=(g*.72+A*.28)*np.array([.86,1.1,1.0],'float32');A=255*(A/255)**.72;A[::4]*=.72;A[1::4]*=.86
            A+=GR[n%9][...,None]*13;by=int((t*420)%(H+300))-300;A[max(0,by):max(0,by+140)]*=1.13
            if t-a<.13 or (n%53 in(0,1)):
                for _ in range(5):y=int(R.integers(0,H-90));A[y:y+80]=np.roll(A[y:y+80],int(R.integers(-120,120)),1)
        else:
            A=255*(np.clip(A,0,255)/255)**.90;A+=GR[n%9][...,None]*5.0
        if fx=='rain':
            for (q,sp,g) in RN:
                o=int(t*sp)%q.shape[0];A+=np.concatenate([q[-o:],q[:-o]] if o else [q])[:H][...,None]*np.array([.75,.9,1.0],'float32')*g
        if fx=='under':
            g=A.mean(2,keepdims=True);A=A*np.array([.72,1.0,1.08],'float32')*.9+np.array([0,10,14],'float32');s_=(np.sin(yy[:,0]/95+t*3.1)*9).astype(int);A=A[np.arange(H)[:,None],np.clip(xx+s_[:,None],0,W-1)]
        A*=VG;im=Image.fromarray(np.clip(A,0,255).astype('uint8'));d=ImageDraw.Draw(im)
        if fx=='cctv':
            d.text((70,250),'CAM 4',font=FM,fill=(235,255,238));d.text((70,310),f'03:{int(t):02d}:{int(t*30)%30:02d}',font=FM,fill=(235,255,238))
            if int(t*2)%2:d.ellipse([930,262,960,292],fill=(255,50,40))
        if t<2.6:
            s=f'TURNO DE NOCHE  ·  REGLA {e}';l=d.textlength(s,font=FT);d.rounded_rectangle([(W-l)/2-26,1196,(W+l)/2+26,1258],14,fill=(12,10,14));d.text(((W-l)/2,1206),s,font=FT,fill=(255,214,90))
        for s,x0,x1,c in CH:
            if x0-.03<=t<x1:caption(im,s,c,t,x0);break
        if ff:ff.stdin.write(im.tobytes())
        else:out.append(im)
    if ff:ff.stdin.close();assert ff.wait()==0
    return out
if __name__=='__main__':run(int(sys.argv[1]))
