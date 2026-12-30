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

g=np.zeros(N)
def sp(a,b,v,q=.3):
    global g
    m=np.zeros(N);m[int(max(0,a)*sr):int(b*sr)]=1;m=uniform_filter1d(m,int(q*sr));g=g*(1-m)+v*m
S=lambda k:I[k]
g=np.zeros(N);sp(0,S('nofui')[0],.8,.1);sp(*S('toca'),.8,.1);rn=np.stack([hp(nz(N),1800)*.5+bp(nz(N),500,1500)*.6 for _ in(0,1)],1);fx+=rn*g[:,None]*.09
# inside the pipes: hollow resonance and slow water
g=np.zeros(N)
for k in('nofui','desagueYo','cae','despierta','ojos','reales','gritan','mamasale','decide','gatea','final'):sp(*S(k),1,.15)
res=np.stack([bp(nz(N),88+p,104+p)*3+bp(nz(N),176+p,200+p)*1.2+.25*bp(nz(N),300,900)*(.5+.5*np.sin(tt*1.9+p)) for p in(0,3)],1);fx+=res*g[:,None]*.11
pip=g.copy()
g=np.zeros(N);sp(*S('agujeros'),1,.15);sp(*S('nooye'),.9,.15);sp(*S('aprende'),.35,.2);fx+=np.stack([bp(nz(N),900,7000)+.8*bp(nz(N),300,900) for _ in(0,1)],1)*g[:,None]*.065
hum=sum(a*np.sin(2*np.pi*f*tt) for f,a in((60,1),(120,.5),(180,.2)));g=np.zeros(N);sp(LN(11),LN(17),1);sp(LN(19),LN(21),1);fx+=(hum*g*.012)[:,None]
def drop(f0=900,k=1):
    n=int(.16*sr);t=np.arange(n)/sr;f=f0*(1+1.3*t/.16);return np.sin(2*np.pi*np.cumsum(f)/sr)*np.exp(-t*34)*np.minimum(1,t/.002)*k
def drips(a,b,g,rate=2.4):
    t=a+.1
    while t<b-.1:put(fx,drop(R.uniform(650,1500)),t,g*R.uniform(.5,1),R.uniform(-.7,.7));t+=R.exponential(1/rate)+.05
def squish():
    n=int(.2*sr);k=np.linspace(0,1,n);return bp(nz(n),500,3500)*np.sin(np.pi*k**.6)**2*(.6+.4*np.sin(k*60))+lp(nz(n),160)*np.exp(-k*9)*1.4
def buzz(d=.38):
    n=int(d*sr);t=np.arange(n)/sr;return np.tanh(3*np.sin(2*np.pi*158*t))*np.minimum(1,np.minimum(t,d-t)/.02).clip(0,1)
def bubble(a,b,g,rate=9):
    t=a
    while t<b:put(fx,drop(R.uniform(180,520)),t,g*R.uniform(.4,1),R.uniform(-.4,.4));t+=R.exponential(1/rate)+.02

def dryer(a,b,g):
    n=int((b-a)*sr);t=np.arange(n)/sr;f=np.minimum(1,t/.35);ph=2*np.pi*np.cumsum(120+260*f)/sr;x=bp(nz(n),500,6500)*.8+.35*np.sin(ph)+.2*np.sin(2*ph)+.12*np.sin(5*ph);put(fx,x*f*np.minimum(1,(b-a-t)/.25).clip(0,1),a,g)
def moan(f0,f1,d):
    n=int(d*sr);t=np.arange(n)/sr;f=np.linspace(f0,f1,n)*(1+.03*np.sin(2*np.pi*6*t));ph=2*np.pi*np.cumsum(f)/sr;x=sum(np.sin(h*ph)/h**.8 for h in range(1,9));return bp(x,350,2200)*np.sin(np.pi*np.linspace(0,1,n))**.5*.5
put(fx,boom(),.03,.55);drips(0,S('nofui')[0],.13,3)
a,b=S('nofui');put(fx,boom(3,40),a,.95);put(fx,sting(2.4),a,.11)
for k in('nofui','desagueYo','despierta','ojos','reales','decide','gatea'):drips(*S(k),.17,1.6)
a,b=S('desagueYo');q=w(1,4);put(fx,riser(q-a),a,.2);put(fx,boom(3,40),q+.1,.9);put(fx,tone(210,1.6,3,((1,1),(2.7,.5),(5.2,.3))),q+.35,.10)
a,b=S('toca');put(fx,drop(1000),a+.4,.5);put(fx,riser(b-a),a,.35)
a,b=S('cae');put(fx,whoosh(b-a+.2,250,1500),a,.6);bubble(a,b,.18,16)
a,b=S('despierta');put(fx,boom(1.2,60),a+.05,.7);bubble(a,a+.7,.15,14)
a,b=S('ojos');q=w(3,4);put(fx,boom(),q,.6);put(fx,sting(2),q,.09);[put(fx,squish(),q+.08*i,.05,R.uniform(-.7,.7)) for i in range(10)]
a,b=S('reales');put(fx,boom(3,42),a,.7)
a,b=S('gritan');[put(fx,moan(f,f*.8,b-a+.3),a,.09,p) for f,p in((300,-.6),(390,.6),(520,0),(230,.2))];put(fx,boom(),a,.6)
a,b=S('nooye');[put(fx,moan(f,f*.7,1.2),a+.2,.018,p) for f,p in((200,-.3),(260,.3))];bubble(w(4,19)-.1,b,.13,9)
a,b=S('aprende');bubble(a,b,.12,9);put(fx,sting(2.4),w(5,7),.10);put(fx,boom(),w(5,7),.6)
a,b=S('mamasale');steps(a,b,10,.3,0,squish)
a,b=S('gatea');steps(a,b,6,.3,0,squish);q=w(7,6);put(fx,tone(660,2.5,1.6,((1,1),(1.5,.5),(2,.4))),q,.035)
a,b=S('banera');put(fx,squish(),a+.4,.4);bubble(a,b,.14,10);put(fx,whoosh(.8,200,900),a+.1,.25)
a,b=S('sale');steps(a,b,7,.35,0,squish)
a,b=S('espejo');q=w(8,9);[put(fx,creak(.16),q+.22*i,.09) for i in range(8)]
for j in(2,3):put(fx,boom(2,44),w(9,j),.9);put(fx,sting(1.8),w(9,j),.05)
a,b=S('secador');put(fx,wood(),a+.3*(b-a),.6)
a,b=S('baja');steps(a,b,5,.30,0,wood)
drips(LN(11),LN(15),.13)
q=w(11,11);put(fx,boom(3,40),q,.9);put(fx,sting(2.6),q,.13)
a,b=S('goteas');put(fx,riser(b-a),a,.18)
a,b=S('levantan');put(fx,wood(),a+.3,.9);put(fx,creak(.5),a+.15,.14);q=w(13,6);put(fx,creak(.2),q,.2);put(fx,boom(2.6),q+.05,.95);put(fx,sting(2),q+.05,.13)
q=w(14,4);put(fx,tone(2400,.1,40),q-.04,.2);dryer(q,LN(16)-.1,.05)
for k,f in(('papa',150),('mama',420),('hermana',560)):
    a,b=S(k);d=b-a;put(fx,moan(f,f*.45,d),a,.09);bubble(a+.2*d,b,.16,12);put(fx,squish(),b-.12,.5);put(fx,boom(1.4,50),b-.1,.6)
a,b=S('doble');d=b-a;put(fx,moan(480,300,d*.98),a,.14);put(fx,moan(610,250,d*.9),a+.1,.08,.4);bubble(a+.2*d,b,.18,14);put(fx,riser(d-.4),a,.25);put(fx,squish(),b-.45,.7);put(fx,boom(3,40),b-.4,1.0)
a,b=S('charcos');drips(a+.6,b,.18,.9)
a,b=S('puerta');put(fx,creak(1.1),a+.05,.10);put(fx,tone(523,2.6,1.4,((1,1),(1.26,.7),(1.5,.7),(2,.4))),w(17,5),.035)
a,b=S('desayuno');steps(a,b,4,.12,0,wood);drips(a+.6*(b-a),LN(21),.16,2.6)
q=w(19,14);put(fx,riser(1.2),q-1.2,.2);put(fx,boom(3,40),q,.9);put(fx,sting(2.6),q,.13)
a,b=S('agua');put(fx,sting(2.6),b-1.0,.15);put(fx,boom(3,40),b-1.0,.9)
a,b=S('final');q=w(21,14);put(fx,tone(210,1.4,3,((1,1),(2.7,.5),(5.2,.3))),q-.5,.09);put(fx,boom(),q,.5);q=w(22,1);put(fx,boom(3,40),q,.8);put(fx,riser(END-q-.1),q,.32);drips(a,END,.16,2)
def pluck(fr,d=2.6,br=.5):
    n=int(d*sr);P=int(sr/fr);b=lp(nz(P),2500+5000*br,1);o=np.zeros(n);o[:P]=b/np.abs(b).max();y=o
    # block Karplus-Strong
    for s in range(P,n,P):
        q=y[s-P:s];e=min(P,n-s);q2=.5*(q+np.roll(q,1))*(.996 if fr<300 else .993);y[s:s+e]=q2[:e]
    t=np.arange(n)/sr;y=y*np.exp(-t*.9);return y*np.minimum(1,(d-t)/.1)
hz=lambda m:440*2**((m-69)/12)
MI=[45,48,50,52,53,57,59,60,64,65,69];YO=[48,55,60,64,67,69,72,76,79,81,84]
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


phrase(.3,S('nofui')[0],YO,.55,.18,4);phrase(LN(3),LN(4),MI,1.2,.17);phrase(LN(6),LN(8),MI,.75,.19);phrase(LN(8),LN(9),MI,1.0,.16);phrase(LN(10),LN(11),MI,.45,.22);phrase(LN(11),w(11,6),YO,.42,.22,4);phrase(LN(17),LN(19),YO,.6,.22,4);phrase(LN(19),w(19,10),YO,.42,.22,4);phrase(LN(21),END-.8,MI,1.1,.16)
dr=0
for m,a in((33,1),(40,.5),(45,.4),(46,.13),(52,.14)):
    ph=2*np.pi*hz(m)*tt
    for h,ah in((1,1),(2,.45),(3,.25),(4,.10)):dr=dr+a*ah*np.stack([np.sin(h*ph+.8*np.sin(tt*.3+m)),np.sin(h*ph*1.004+.8*np.sin(tt*.23+m))],1)
g=np.full(N,1.0);sp(0,S('nofui')[0],.5,.2);sp(LN(6),LN(7),.4,1);sp(LN(9),LN(10),1.6,.3);sp(LN(11),w(11,6),.05,.4);sp(w(11,6),LN(16),1.5,.3);sp(LN(16),LN(17),.4,.5);sp(LN(17),w(19,10),.05,.6);sp(w(19,10),END,1.4,.3)
mus+=dr*g[:,None]*.030
def beats(a,b,p,g):
    t=a
    while t<b-.2:put(mus,boom(.5,52),t,g);put(mus,boom(.5,48),t+.2,g*.6);t+=p
beats(LN(3),LN(4),.95,.28);beats(LN(9),LN(11),.7,.34);beats(LN(12),LN(14),.8,.32);beats(LN(14),LN(16)-.3,.42,.42);beats(LN(21),LN(22),.9,.3)
mus=mus+rev(mus,rir(2.2,3000),.20);fx=fx+rev(fx,rir(1.8,4000),.12)
e=np.abs(dry).max(1);k=int(.18*sr);e=uniform_filter1d(e,k);duck=1-.45*np.clip(e/.05,0,1)
x=vo*1.15+(mus*.75+fx*.62)*duck[:,None]
fo=np.minimum(1,(END-tt)/.35).clip(0,1)[:,None];x=np.tanh(x*fo*1.1)/1.1
sf.write('mix_raw.wav',x/np.abs(x).max()*.9,sr);bg=(mus*.75+fx*.62)*duck[:,None];r=lambda q:20*np.log10(np.sqrt((q**2).mean())+1e-9)
print('voz',r(vo*1.15),'fondo',r(bg),'dur',N/sr)

b1=bp((vo*1.15).mean(1),300,4000);b2=bp(bg.mean(1),300,4000);fl=lambda q:20*np.log10(np.sqrt((q**2).mean())+1e-9)
print('SNR',[(i,round(float(fl(b1[int(a*sr):int(b*sr)])-fl(b2[int(a*sr):int(b*sr)])))) for i,(a,b) in enumerate(T)])
