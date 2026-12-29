from scipy.ndimage import uniform_filter1d
import json,numpy as np,soundfile as sf,sys
from scipy.signal import butter,sosfilt,fftconvolve,resample_poly
sr=44100;D=json.load(open('dur.json'));W=json.load(open('words.json'));SH=json.load(open('sh.json'));T=D['T'];END=D['end'];N=int((END+.05)*sr);R=np.random.default_rng(5)
w=lambda i,j:T[i][0]+W[i][j][1]
tt=np.arange(N)/sr
def bp(x,a,b,o=2):return sosfilt(butter(o,[a,b],'band',fs=sr,output='sos'),x)
def lp(x,a,o=2):return sosfilt(butter(o,a,'low',fs=sr,output='sos'),x)
def hp(x,a,o=2):return sosfilt(butter(o,a,'high',fs=sr,output='sos'),x)
nz=lambda n:R.standard_normal(n)
mus=np.zeros((N,2));fx=np.zeros((N,2));vo=np.zeros((N,2))
def put(b,x,t,g=1,p=0):
    i=int(t*sr)
    if i>=N or i<0:return
    x=x[:N-i];l,r=np.cos((p+1)*np.pi/4),np.sin((p+1)*np.pi/4)
    b[i:i+len(x)]+=(x[:,None]*[l,r] if x.ndim==1 else x)*g*(1.41 if x.ndim==1 else 1)
def rir(d,br=3000):
    n=int(d*sr);e=np.exp(-6.9*np.arange(n)/n)[:,None];h=R.standard_normal((n,2))*e;h=sosfilt(butter(1,br,'low',fs=sr,output='sos'),h,axis=0);return h/np.sqrt((h**2).sum(0))
def rev(x,h,k):
    return np.stack([fftconvolve(x[:,c],h[:,c])[:len(x)] for c in(0,1)],1)*k
def env(pts):p=np.array(pts,float);return np.interp(tt,p[:,0],p[:,1])
# voices
for i,(a,b) in enumerate(T):
    import os
    if not os.path.exists(f'vt/{i:02d}.wav'):print('falta',i);continue
    x,s=sf.read(f'vt/{i:02d}.wav');x=resample_poly(x,147,80);x=hp(x,75)
    rms=np.sqrt((x**2)[np.abs(x)>.02].mean());x=x*.125/rms;x=np.tanh(x*1.4)/1.4
    if D['sp'][i]=='n':
        put(vo,x+.25*lp(x,220),a)
    else:
        put(vo,x+.10*hp(x,4500),a,.95);n=int(.021*sr);put(vo,x,a+.021,.22,-.8);put(vo,x,a+.034,.22,.8)
dry=vo.copy();yk=np.zeros(N)
for i,(a,b) in enumerate(T):
    if D['sp'][i]!='n':yk[int(a*sr):int((b+.1)*sr)]=1
H1=rir(.7,3500);H2=rir(2.6,4500);vo=dry+rev(dry,H1,.045)+rev(dry*yk[:,None],H2,.26)
I={s[2]:(s[0],s[1]) for s in SH if len(s)>2 and s[2]}
LN=lambda i:T[i][0]
def cut(l,base,q=.25):
    e=np.full(N,float(base))
    for i,v in l.items():
        a,b=I[i] if isinstance(i,str) else SH[i][:2];e[int(a*sr):int(b*sr)]=v
    return uniform_filter1d(e,int(q*sr),mode='nearest')

wind=np.stack([bp(nz(N),150,520)*(.55+.45*np.sin(tt*.7+p)*np.sin(tt*.31+1))+.5*bp(nz(N),420,900)*np.clip(np.sin(tt*.5+p),0,1)**2 for p in(0,1.3)],1)
g=np.full(N,.12)
def sp(a,b,v,q=.3):
    global g
    m=np.zeros(N);m[int(max(0,a)*sr):int(b*sr)]=1;m=uniform_filter1d(m,int(q*sr));g=g*(1-m)+v*m
sp(0,LN(1),.55);sp(LN(5),LN(13),.5);sp(*I['viento'],1.5);sp(*I['vuelo'],1.2);sp(LN(24),LN(25),.5);sp(LN(28),END,.5)
fx+=wind*g[:,None]*.42
# rustling leaves and night insects outdoors
o=np.zeros(N)
for a,b in((0,LN(1)),(LN(5),LN(13)),(LN(24),LN(25)),(w(28,4),END)):o[int(a*sr):int(b*sr)]=1
o=uniform_filter1d(o,int(.3*sr));fx+=np.stack([hp(nz(N),3500)*np.clip(np.sin(tt*.8+p)*np.sin(tt*.37),0,1)**2 for p in(0,2)],1)*o[:,None]*.022
fx+=(np.sin(2*np.pi*4300*tt)*(np.sin(2*np.pi*22*tt)>.2)*(np.sin(2*np.pi*.8*tt)>.3)*o*.0035)[:,None]
# fire
cr=np.zeros(N);f=np.zeros(N)
for a,b,v in((LN(1),LN(3),.8),(LN(3),LN(4),.4),(LN(13),LN(24),.9)):f[int(a*sr):int(b*sr)]=v
for t in np.sort(R.uniform(0,END,900)):
    i=int(t*sr);n=int(R.uniform(.002,.012)*sr)
    if i+n<N:cr[i:i+n]+=nz(n)*np.exp(-np.linspace(0,5,n))*R.uniform(.1,1)**2
fx+=((hp(cr,900)*.30+lp(nz(N),160)*.10)*f)[:,None]
def crunch(k=1):
    n=int(.17*sr);e=np.linspace(0,1,n);x=bp(nz(n),500,5200)*np.exp(-e*6)*(.4+.6*(R.random(n)>.6))+lp(nz(n),180)*np.exp(-e*9)*1.5;return x*k
wood=lambda:lp(nz(int(.12*sr)),300)*np.exp(-np.linspace(0,9,int(.12*sr)))*2.2
def tone(fr,d,dec,h=((1,1),)):
    t=np.arange(int(d*sr))/sr;return sum(a*np.sin(2*np.pi*fr*k*t+R.uniform(0,6))*np.exp(-t*dec*(1+.4*(k-1))) for k,a in h)
def boom(d=2.2,f=46):
    t=np.arange(int(d*sr))/sr;return np.sin(2*np.pi*(f*t+14*(1-np.exp(-t*9))/9*2))*np.exp(-t*2.3)+.25*lp(nz(len(t)),200)*np.exp(-t*7)
def riser(d,a=300,b=2500):
    n=int(d*sr);x=nz(n);k=np.linspace(0,1,n);return (bp(x,a,a*2)*(1-k)+bp(x,b/2,b)*k)*k**2.2
def sting(d=2.6):
    t=np.arange(int(d*sr))/sr;x=0
    for fr in(587,622,659,932,988):
        x=x+np.sin(2*np.pi*fr*t+5*np.sin(2*np.pi*6.1*t)*.06*fr/600)*np.exp(-t*1.7)
    return x/5*np.minimum(1,t/.012)
def creak(d=.9):
    t=np.arange(int(d*sr))/sr;fr=90+70*np.sin(t*4)+30*np.sin(t*19);x=np.sign(np.sin(2*np.pi*np.cumsum(fr)/sr))*np.sin(np.pi*t/d)**.6;return bp(x,350,1900)*.5+lp(nz(len(t)),500)*.4*np.sin(np.pi*t/d)
def ice(n=1):
    x=np.zeros(int(.5*sr))
    for _ in range(9*n):
        i=int(R.uniform(0,.22)**1.3*sr);fr=R.uniform(2200,6500);t=np.arange(int(.12*sr))/sr;x[i:i+len(t)]+=np.sin(2*np.pi*fr*t)*np.exp(-t*60)*R.uniform(.2,1)
    return x
def breath(d):
    n=int(d*sr);k=np.linspace(0,1,n);return bp(nz(n),700,3200)*np.sin(np.pi*k)**1.3

def leaf(k=1):
    n=int(.16*sr);e=np.linspace(0,1,n);return (bp(nz(n),1500,7000)*(R.random(n)>.5)*np.exp(-e*5)*.8+lp(nz(n),160)*np.exp(-e*9)*1.3)*k
def steps(a,b,om,g=.2,p=0,fn=leaf):
    n=0
    while 1:
        t=a+np.pi*(n+.5)/om;n+=1
        if t>b-.03:break
        put(fx,fn(),t,g*R.uniform(.7,1.1),p)
def whoosh(d,a=250,b=1800):
    n=int(d*sr);k=np.linspace(0,1,n);return (bp(nz(n),a,a*2.5)+bp(nz(n),b*.5,b)*k)*np.sin(np.pi*k**1.6)**2
def crack():
    n=int(.35*sr);x=np.zeros(n)
    for _ in range(5):
        i=int(R.uniform(0,.15)*sr);m=int(.03*sr);x[i:i+m]+=nz(m)*np.exp(-np.linspace(0,7,m))
    return bp(x,300,3500)*1.6
def ignite():
    n=int(.9*sr);k=np.linspace(0,1,n);return (lp(nz(n),500)*2+bp(nz(n),500,3000)*.5)*np.minimum(1,k/.04)*np.exp(-k*5)
def twinkle(t0,n=8,g=.03,base=1318):
    for q in range(n):put(fx,tone(base*2**(R.choice([0,3,7,10,12,15])/12),2.2,2.6,((1,1),(2.76,.3))),t0+q*.13,g,R.uniform(-.7,.7))
# hook
a,b=I['gancho'];d=b-a
for q in np.arange(a+.4,a+3.0,.38):put(fx,wood(),q,.45,R.uniform(-.4,.4));put(fx,creak(.35),q,.05)
put(fx,creak(1.1),a+.35,.10);put(fx,boom(),a+2.8,.5);put(fx,ignite(),a+2.6,.12);put(fx,creak(1.0),a+d*.66,.13);put(fx,riser(1.1),a+d*.66,.22);put(fx,sting(1.8),a+d*.80,.10);put(fx,boom(),a+d*.80,.6)
# candles
a,b=I['velas'];D=b-a
for q in(.24,.46,.68):put(fx,whoosh(.35,500,2600),a+q*D-.22,.30,.2);put(fx,boom(.6,60),a+q*D+.03,.22)
put(fx,sting(2),a+.72*D,.05)
a,b=I['bosque'];steps(a,b-.4,4,.15);[put(fx,tone(fr,1.2,3,((1,1),(1.5,.3))),a+.9+.3*i,.02,R.uniform(-.8,.8)) for i,fr in enumerate((220,233,247,208,196))]
a,b=I['andar'];steps(a,b,5,.18);a,b=I['andar2'];steps(a,b,4,.16);[put(fx,ignite(),a+.12*i,.03,R.uniform(-.7,.7)) for i in range(8)]
a,b=I['calaveras'];put(fx,sting(2.5),a,.10);put(fx,boom(),a,.5)
a,b=I['cuencas'];put(fx,ignite(),a+.55,.45);put(fx,boom(3),a+.6,.7);put(fx,creak(.4),a+.5,.09)
a,b=I['patas'];[put(fx,crack(),a+q,.16,R.uniform(-.4,.4)) for q in(.2,.5,.9,1.4)];put(fx,creak(1.4),a+.1,.14)
a,b=I['giro'];d=b-a;put(fx,creak(1.3),a+.05,.16);put(fx,boom(1.2,40),a+.1,.4)
for q in np.arange(a+.24*d,a+.72*d,.314):put(fx,boom(.4,58),q,.42,R.uniform(-.4,.4));put(fx,leaf(),q,.25);put(fx,creak(.28),q,.06)
put(fx,ignite(),a+.74*d,.28);put(fx,boom(3),a+.76*d,.7);put(fx,sting(2.6),a+.76*d,.13)
a,b=I['viento'];[put(fx,crack(),a+q,.22,R.uniform(-.8,.8)) for q in np.arange(.2,b-a,.33)];put(fx,riser(b-a),a,.20)
a,b=I['vuelo'];put(fx,whoosh(b-a+.4,180,1500),a-.1,.55);[put(fx,whoosh(.5,300,1200),a+q,.22,(-1)**i*.5) for i,q in enumerate(np.arange(.2,b-a-.4,.62))];put(fx,boom(2.5),b-.25,.8);put(fx,sting(2),b-.25,.09)
a,b=I['huelo'];[put(fx,breath(.16),a+q-.12,.10) for q in(.02,)]
a,b=I['comere'];m=b-1.05;put(fx,riser(1.3),m-1.3,.32);put(fx,boom(3),m+.75,.7);put(fx,sting(2.5),m+.75,.12)
a,b=I['monton'];n=int((b-a)*sr);put(fx,hp(nz(n),3000)*(.6+.4*np.sin(np.arange(n)/sr*9))*np.minimum(1,np.linspace(8,0,n)),a,.035)
a,b=I['despierta'];m=a+.53*(b-a);put(fx,boom(),m,.45);twinkle(m,9,.045);put(fx,sting(1.6),m,.035)
a,b=I['magia'];twinkle(a+.1,14,.03,1046);n=int((b-a)*sr);put(fx,hp(nz(n),4000)*np.sin(np.linspace(0,np.pi,n)),a,.05);put(fx,whoosh(b-a),a,.08)
a,b=I['dientes'];m=a+.4*(b-a);put(fx,tone(2100,1.6,3.5,((1,1),(1.52,.6),(2.3,.5),(3.7,.3))),m,.06);put(fx,boom(),m,.5)
a,b=I['manos'];put(fx,whoosh(b-a,300,1400),a,.22);put(fx,sting(3),a+.3,.09);put(fx,boom(),a+.3,.5)
a,b=I['servir'];put(fx,tone(1500,.7,8,((1,1),(2.7,.6),(5.1,.3))),a+(b-a)*.74,.07);put(fx,wood(),a+(b-a)*.75,.5)
a,b=I['tiembla'];q0=a+.24*(b-a)
for q in np.arange(q0,b-.1,.075):put(fx,wood(),q,.16)
twinkle(q0,5,.03);put(fx,riser(b-q0),q0,.15)
a,b=I['silencio'];put(fx,boom(),a+.05,.45)
a,b=I['todas'];[(put(fx,whoosh(.5,400,1800),a+.05+.22*i,.22,R.uniform(-.8,.8)),put(fx,boom(.5,55),a+.35+.22*i,.25)) for i in range(7)];put(fx,sting(3.2),a+.2,.17);put(fx,boom(3),a+.2,.9);put(fx,riser(1.4),a+.3,.2)
a,b=I['regreso'];steps(a,b,6,.18)
a,b=I['mira'];m=a+.45*(b-a);put(fx,creak(.9),m,.13);put(fx,boom(),m+.5,.45);put(fx,sting(2),m+.5,.06)
a,b=I['corre'];steps(a,b,11,.40,0,wood);put(fx,creak(.7),a+.1,.10)
a,b=I['esconde'];put(fx,riser(b-a+.05),a,.62);put(fx,ignite(),b-.45,.7);put(fx,boom(3),b-.1,.9)
a,b=I['ceniza'];m=a+.73*(b-a);put(fx,ignite(),m,.10);put(fx,boom(1.5),m,.4)
a,b=I['entierra'];[put(fx,leaf(),a+q,.34) for q in np.arange(.2,b-a,.63)]
a,b=I['brilla'];D=b-a;put(fx,ignite(),a+.36*D,.16);put(fx,sting(3),a+.40*D,.05);put(fx,boom(),a+.40*D,.4);twinkle(a+.80*D,7,.045);put(fx,boom(),a+.80*D,.5)
a,b=I['final'];d=b-a;put(fx,creak(.9),a+.52*d,.12);put(fx,wood(),a+.64*d,.7)
for q in np.arange(a+.67*d,b-.1,.38):put(fx,boom(.4,55),q,.35);put(fx,leaf(),q,.2)
# music: plucked strings (gusli) in a dark minor scale + low men-choir-like drone
def pluck(fr,d=2.6,br=.5):
    n=int(d*sr);P=int(sr/fr);b=lp(nz(P),2500+5000*br,1);o=np.zeros(n);o[:P]=b/np.abs(b).max();y=o
    # block Karplus-Strong
    for s in range(P,n,P):
        q=y[s-P:s];e=min(P,n-s);q2=.5*(q+np.roll(q,1))*(.996 if fr<300 else .993);y[s:s+e]=q2[:e]
    t=np.arange(n)/sr;y=y*np.exp(-t*.9);return y*np.minimum(1,(d-t)/.1)
hz=lambda m:440*2**((m-69)/12)
MI=[45,48,50,52,53,57,59,60,64,65,69];YO=[45,52,57,59,60,64,65,69,71,72,76]
cache={}
def pk(m):
    if m not in cache:cache[m]=pluck(hz(m))
    return cache[m]
def phrase(a,b,sc,gap,g,lo=3):
    t=a;k=5
    while t<b-.4:
        k=int(np.clip(k+R.integers(-2,3),lo,10));put(mus,pk(sc[k]),t,g*R.uniform(.7,1),R.uniform(-.5,.5))
        if R.random()<.28:put(mus,pk(sc[max(0,k-1)]),t+.16,g*.6,.2)
        if R.random()<.35:put(mus,pk(sc[0]-12+12*(R.random()<.5)),t,g*.8,-.2)
        t+=gap*R.choice([.5,1,1,1.5,2])

phrase(.5,LN(1),MI,.9,.22);phrase(LN(1),LN(3),YO,.72,.20,4);phrase(LN(3),LN(6),MI,1.2,.2);phrase(LN(6),LN(10),MI,.85,.2);phrase(LN(13),LN(15),MI,1.1,.2);phrase(LN(16),LN(18),YO,.42,.24,5);phrase(LN(18),LN(20),MI,1.2,.18);phrase(LN(21),LN(23),MI,1.6,.14);phrase(LN(24),LN(26),YO,.7,.2,4);phrase(LN(27),END-.6,MI,1.0,.2)
dr=0
for m,a in((33,1),(40,.5),(45,.4),(48,.18),(52,.14)):
    ph=2*np.pi*hz(m)*tt
    for h,ah in((1,1),(2,.45),(3,.25),(4,.10)):dr=dr+a*ah*np.stack([np.sin(h*ph+.8*np.sin(tt*.3+m)),np.sin(h*ph*1.004+.8*np.sin(tt*.23+m))],1)
g=np.full(N,.55);sp(LN(1),LN(3),.2,1);sp(LN(7),LN(8),1.1,1);sp(LN(9),LN(13),1.35,1);sp(LN(16),LN(18),.25,1);sp(LN(18),LN(21),1.0,1);sp(LN(21),LN(23),.7,1);sp(LN(23),LN(24),1.6,.6);sp(LN(24),LN(25),.4,1);sp(LN(26),LN(27),1.7,.6);sp(w(28,4),LN(29),1.0,1)
mus+=dr*g[:,None]*.030
def beats(a,b,p,g):
    t=a
    while t<b-.2:put(mus,boom(.5,52),t,g);put(mus,boom(.5,48),t+.2,g*.6);t+=p

beats(I['huelo'][0],I['comere'][1]-.8,.95,.32);beats(LN(20),LN(21),.9,.32);beats(I['tiembla'][0],LN(23)-.2,.8,.30);beats(LN(26),LN(27)-.6,.62,.36)
mus=mus+rev(mus,rir(2.2,3000),.20);fx=fx+rev(fx,rir(1.8,4000),.12)
e=np.abs(dry).max(1);k=int(.18*sr);e=uniform_filter1d(e,k);duck=1-.45*np.clip(e/.05,0,1)
x=vo*1.15+(mus*.75+fx*.62)*duck[:,None]
fo=np.minimum(1,(END-tt)/.35).clip(0,1)[:,None];x=np.tanh(x*fo*1.1)/1.1
sf.write('mix_raw.wav',x/np.abs(x).max()*.9,sr);bg=(mus*.75+fx*.62)*duck[:,None];r=lambda q:20*np.log10(np.sqrt((q**2).mean())+1e-9)
print('voz',r(vo*1.15),'fondo',r(bg),'dur',N/sr)

b1=bp((vo*1.15).mean(1),300,4000);b2=bp(bg.mean(1),300,4000);fl=lambda q:20*np.log10(np.sqrt((q**2).mean())+1e-9)
print('SNR',[(i,round(float(fl(b1[int(a*sr):int(b*sr)])-fl(b2[int(a*sr):int(b*sr)])))) for i,(a,b) in enumerate(T)])
