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
# fridge hum indoors
hum=sum(a*np.sin(2*np.pi*f*tt) for f,a in((60,1),(120,.5),(180,.2)));sp(0,LN(7),1);sp(LN(7),LN(10),.5);fx+=(hum*g*.012)[:,None]
# shower / drain water
g=np.zeros(N);sp(S('ducha')[0]+(w(11,10)-S('ducha')[0])-.25,LN(12),1,.1);sp(LN(12),w(12,6),.8);sp(w(12,6),LN(14),.45);sp(LN(14),LN(15),.10);sp(LN(15),LN(16),.35)
sh=np.stack([bp(nz(N),900,7000)+.8*bp(nz(N),300,900) for _ in(0,1)],1);fx+=sh*g[:,None]*.075
# neighbourhood: thin air, no birds; rain on a tin roof
g=np.zeros(N);sp(LN(16),LN(21),.5);sp(LN(21),LN(22),.35);air=np.stack([bp(nz(N),150,520)*(.6+.4*np.sin(tt*.7+p)) for p in(0,1.3)],1);fx+=air*g[:,None]*.30
g=np.zeros(N);r0=w(22,4);sp(r0+.5,LN(23),.5,1.2);sp(LN(23),END,.8,.8);rn=np.stack([hp(nz(N),1800)*.5+bp(nz(N),500,1500)*.6 for _ in(0,1)],1);fx+=rn*g[:,None]*.10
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
drips(0,LN(1),.16);drips(w(1,7),LN(6),.15);drips(*S('gotea'),.2,5);drips(LN(7),LN(10),.13);drips(w(17,7),LN(18),.13,3);drips(*S('ventana'),.10);drips(*S('otroyo'),.12);drips(LN(23),END,.13,3)
put(fx,boom(),.05,.55);put(fx,sting(2.4),.05,.07)
a,b=S('baja');steps(a,b,6,.26,0,wood)
for k in('cu0','cu1','cu2'):put(fx,boom(1.2,50),S(k)[0],.45);put(fx,drop(700),S(k)[0]+.1,.3)
a,b=S('pelo');[put(fx,drop(820),a+.72*(i+1)*.5,.28) for i in range(int((b-a)/.36)-1)]
m=w(3,7);put(fx,creak(.22),m,.22);put(fx,boom(2.6),m+.08,.95);put(fx,sting(2.6),m+.08,.15)
a,b=S('noparpadea');put(fx,riser(b-a),a,.24);put(fx,boom(),b,.4)
a,b=S('techo');t1,t2=w(6,12),w(6,15)
for i in range(23):
    t=a+(t1-a)*i/7 if i<7 else t1+(t2-t1)*(i-7)/7 if i<14 else t2+(a+(b-a)*.8-t2)*(i-14)/9
    put(fx,squish(),t,.20,-.5+i*.03)
put(fx,sting(2.6),t2,.08);put(fx,boom(),t2,.45)
a,b=S('puertaPapa');[put(fx,wood(),a+q,.6) for q in(.12,.40)];put(fx,squish(),a+.42,.25);put(fx,boom(),a+.5,.7)
a,b=S('seco');put(fx,sting(2),b-.8,.09);put(fx,boom(),b-.8,.5)
a,b=S('sube');steps(a,b,11,.45,0,wood)
for j in(7,8,9):put(fx,boom(1.4,44),w(10,j),.8);put(fx,squish(),w(10,j),.45);put(fx,drop(600),w(10,j)+.05,.5)
a,b=S('cierra');put(fx,wood(),a+.05,.9);put(fx,tone(1900,.25,22,((1,1),(2.3,.6))),w(11,1)+.1,.16);put(fx,wood(),w(11,1)+.12,.5)
put(fx,creak(.3),w(11,10)-.45,.10)
a,b=S('desague');q=w(12,11);bubble(a,q,.07,4);bubble(q-.1,b,.22,14);put(fx,boom(3,40),q,.8);put(fx,sting(2.6),q+.1,.08)
a,b=S('rebosa');bubble(a,b,.12,10);put(fx,whoosh(b-a,200,900),a,.28)
a,b=S('forma');bubble(a,b,.13,9);[put(fx,whoosh(.6,250,1200),w(13,j)-.2,.3) for j in(14,16)];put(fx,boom(3),w(13,18),.8);put(fx,sting(2.8),w(13,18),.13)
a,b=S('sonrisa')
for z in(.22,.42,.60,.74):put(fx,squish(),a+z*(b-a),.28);put(fx,creak(.18),a+z*(b-a),.10)
put(fx,riser(1.0),a+.74*(b-a)-1.0,.22);put(fx,boom(),a+.74*(b-a),.8);put(fx,sting(2),a+.74*(b-a),.12)
a,b=S('pies');[put(fx,creak(.2),a+q,.12) for q in np.arange(.15,b-a,.35)];put(fx,boom(),b-.5,.6)
a,b=S('salta');put(fx,whoosh(.8,300,1600),a,.4);put(fx,wood(),a+.62*(b-a),1.2);put(fx,boom(.7,55),a+.62*(b-a),.6)
a,b=S('huye');steps(a,b,13,.35,0,wood)
a,b=S('vecinos');put(fx,boom(3,40),a,.9);put(fx,sting(3),a+.05,.12)
a,b=S('movil');put(fx,buzz(),a+.05,.07);put(fx,buzz(),a+.62,.07)
for j in(0,6,11):put(fx,tone(1244,.5,9,((1,1),(1.5,.6))),w(19,j)-.02,.05)
put(fx,riser(w(19,16)-w(19,11)),w(19,11),.18);put(fx,boom(3),w(19,16),.9);put(fx,sting(2.4),w(19,16)+.2,.08)
a,b=S('ventana');put(fx,boom(),a,.6)
q=w(20,18);put(fx,riser(q-w(20,13)),w(20,13),.25);put(fx,boom(3,40),q,1.0);put(fx,sting(3.2),q,.17)
a,b=S('cobertizo');put(fx,creak(1.2),a+.3,.05)
a,b=S('lluvia');q=w(22,5);[put(fx,tone(900+400*R.random(),.12,40,((1,1),(2.7,.5))),q+.1+.17*i**.8,.03+.004*i,R.uniform(-.8,.8)) for i in range(14)];put(fx,drop(1000),q+.57,.6);put(fx,boom(3,40),q+.6,.9)
q=w(23,3);put(fx,boom(3,40),q,.7);put(fx,sting(3),q+.1,.10);put(fx,riser(max(.5,END-q-.9)),q+.5,.28)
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


# sweet toy tune indoors that slows and sours; bare low notes afterwards
phrase(.4,LN(1),YO,.62,.20,4);phrase(LN(1),w(1,13),YO,.42,.24,4);phrase(LN(2),LN(3),MI,.95,.18);phrase(LN(3),w(3,4),YO,.4,.24,4);phrase(LN(7),LN(8),MI,.8,.18);phrase(LN(11),LN(12),MI,.7,.18);phrase(LN(17),LN(19),MI,1.3,.16);phrase(LN(21),LN(22),MI,1.1,.18);phrase(LN(23),END-.5,YO,.75,.18,4)
dr=0
for m,a in((33,1),(40,.5),(45,.4),(46,.13),(52,.14)):
    ph=2*np.pi*hz(m)*tt
    for h,ah in((1,1),(2,.45),(3,.25),(4,.10)):dr=dr+a*ah*np.stack([np.sin(h*ph+.8*np.sin(tt*.3+m)),np.sin(h*ph*1.004+.8*np.sin(tt*.23+m))],1)
g=np.full(N,.7);sp(LN(1),w(1,7),.05,.6);sp(LN(3),w(3,7),.05,.5);sp(w(3,7),LN(7),1.2,.2);sp(LN(8),LN(11),1.3,.6);sp(w(12,11),LN(16),1.6,.6);sp(LN(17),w(17,7),.15,.5);sp(w(17,7),LN(18),1.3,.3);sp(LN(18),w(19,11),.5,.6);sp(w(19,11),LN(21),1.5,.6);sp(LN(21),LN(22),.4,1);sp(w(22,5),END,1.3,.8)
mus+=dr*g[:,None]*.030
def beats(a,b,p,g):
    t=a
    while t<b-.2:put(mus,boom(.5,52),t,g);put(mus,boom(.5,48),t+.2,g*.6);t+=p
beats(LN(4),LN(6),.95,.30);beats(LN(8),LN(10),.9,.30);beats(LN(10),LN(11),.55,.32);beats(LN(14),LN(16),.8,.32);beats(LN(16),LN(17),.42,.40);beats(w(19,11),w(20,13),.75,.32)
mus=mus+rev(mus,rir(2.2,3000),.20);fx=fx+rev(fx,rir(1.8,4000),.12)
e=np.abs(dry).max(1);k=int(.18*sr);e=uniform_filter1d(e,k);duck=1-.45*np.clip(e/.05,0,1)
x=vo*1.15+(mus*.75+fx*.62)*duck[:,None]
fo=np.minimum(1,(END-tt)/.35).clip(0,1)[:,None];x=np.tanh(x*fo*1.1)/1.1
sf.write('mix_raw.wav',x/np.abs(x).max()*.9,sr);bg=(mus*.75+fx*.62)*duck[:,None];r=lambda q:20*np.log10(np.sqrt((q**2).mean())+1e-9)
print('voz',r(vo*1.15),'fondo',r(bg),'dur',N/sr)

b1=bp((vo*1.15).mean(1),300,4000);b2=bp(bg.mean(1),300,4000);fl=lambda q:20*np.log10(np.sqrt((q**2).mean())+1e-9)
print('SNR',[(i,round(float(fl(b1[int(a*sr):int(b*sr)])-fl(b2[int(a*sr):int(b*sr)])))) for i,(a,b) in enumerate(T)])
