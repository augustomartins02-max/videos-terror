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
# wind
def cut(l,base,q=.25):
    e=np.full(N,float(base))
    for i,v in l.items():
        a,b=SH[i];e[int(a*sr):int(b*sr)]=v
    return uniform_filter1d(e,int(q*sr),mode='nearest')
wind=np.stack([bp(nz(N),180,620)*(.55+.45*np.sin(tt*.9+p)*np.sin(tt*.37+1))+.5*bp(nz(N),500,1100)*np.clip(np.sin(tt*.55+p),0,1)**2 for p in(0,1.3)],1)
g=cut({0:.5,1:.22,2:.2,3:.2,4:1.2,5:1.2,6:1.2,7:.5,8:.65,9:.35,10:.35,11:.6,12:.9,13:.5,14:.35,15:.3,16:.25,17:.2,18:.15,19:.25,20:.25,21:.05,22:.05,23:.04,24:.04,25:.08,26:.08,27:.12,28:.1,29:.1,30:.1,31:1.2,32:1.0,33:.6,34:.12,35:.05,36:.03,37:.5,38:.9,39:.4,40:.4,41:1.0,42:.45,43:.5,44:.18,45:.35,46:.55},.2)
fx+=wind*g[:,None]*.42
# fire
f=cut({i:1 for i in[27,28,29,30,34,35,36]}|{38:.3,39:.2,40:.3,41:.35,42:.25},0);cr=np.zeros(N)
for t in np.sort(R.uniform(SH[27][0],SH[42][1],520)):
    i=int(t*sr);n=int(R.uniform(.002,.012)*sr);
    if i+n<N:cr[i:i+n]+=nz(n)*np.exp(-np.linspace(0,5,n))*R.uniform(.1,1)**2
fx+=((hp(cr,900)*.30+lp(nz(N),160)*.10)*f)[:,None]
# steps
def crunch(k=1):
    n=int(.17*sr);e=np.linspace(0,1,n);x=bp(nz(n),500,5200)*np.exp(-e*6)*(.4+.6*(R.random(n)>.6))+lp(nz(n),180)*np.exp(-e*9)*1.5;return x*k
def steps(i,om,ph=0,g=.3,p=0,fn=crunch):
    a,b=SH[i];n=0
    while 1:
        t=a+(np.pi*(n+.5)-ph)/om;n+=1
        if t>b-.03:break
        if t>a:put(fx,fn(),t,g*R.uniform(.7,1.1),p)
steps(1,5.2,0,.22,-.3);steps(1,5.4,1,.18,.3);steps(2,5.2,0,.2);steps(3,5.2,0,.2);steps(6,7,0,.22,-.2);steps(6,7,1,.2,.2);steps(31,6,0,.14,-.2);steps(31,6,1,.14,.2)
wood=lambda:lp(nz(int(.12*sr)),300)*np.exp(-np.linspace(0,9,int(.12*sr)))*2.2
steps(44,2.6,0,.25,0,wood)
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
# sound events
put(fx,riser(SH[0][1]-.8),.4,.22);put(fx,boom(),.02,.55)
ge=SH[0][0]+(SH[0][1]-SH[0][0])*.74;put(fx,boom(),ge,.6);put(fx,sting(1.6),ge,.10);put(fx,ice(2),ge,.12)
put(fx,creak(),SH[8][0]+.2,.10,.2);a,b=SH[8];[put(fx,wood(),a+q,.5,.2) for q in(.5,.68)]
put(fx,creak(1.1),SH[11][0]-.25,.12,.3);put(fx,boom(),SH[12][0],.5);put(fx,ice(),SH[11][0]+.6,.06)
put(fx,sting(3),SH[13][0],.10);put(fx,boom(),SH[13][0],.5)
put(fx,breath(SH[14][1]-SH[14][0]),SH[14][0],.17);[put(fx,ice(),SH[14][0]+q,.07,R.uniform(-.6,.6)) for q in(1,1.8,2.5,3.1)]
m=w(8,13);put(fx,boom(),m,.6);put(fx,sting(),m,.13);put(fx,ice(2),m,.12)
m=w(10,17);d=m-SH[18][0];put(fx,riser(max(.8,d)),m-max(.8,d),.45);put(fx,boom(3),m,.9);put(fx,sting(3),m,.17)
put(fx,ice(3),SH[19][0]+.2,.12);put(fx,boom(),SH[31][0],.4);put(fx,boom(),SH[32][0],.3);put(fx,creak(.5),SH[32][0],.10);put(fx,breath(SH[33][1]-SH[33][0]),SH[33][0],.2)
a,b=SH[35];nd=a+(b-a)*.93;put(fx,tone(3400,1.4,5,((1,1),(2.76,.5),(5.4,.2))),nd,.09);put(fx,tone(3300,.8,8,((1,1),(2.76,.5))),nd+.16,.04)
a,b=SH[36];put(fx,riser(b-a+.1),a,.30)
a,b=SH[37];m=a+(b-a)*.33;put(fx,boom(3),m,.95);put(fx,sting(3),m,.19);put(fx,ice(3),m,.16)
put(fx,riser(1.0),SH[38][0]-.1,.35);put(fx,boom(),SH[38][0]+.9,.6)
v=w(23,12);put(fx,riser(1.4),v-1.4,.35);put(fx,boom(3),v,.85);put(fx,sting(3),v,.15)
a,b=SH[41];put(fx,breath(b-a),a,.18);[put(fx,tone(fr,3,1.6),a+1+q*.35,.03,R.uniform(-.7,.7)) for q,fr in enumerate((1174,1244,1568,1760,1865,2349))]
a,b=SH[45];m0=a+.7;[put(fx,ice(),m0+.30*i,.13,.15*(-1)**i) for i in range(9)];[put(fx,crunch(),m0+.30*i,.10) for i in range(9)]
m=a+(b-a)*.91;put(fx,boom(3),m,.8);put(fx,sting(3),m,.16)
a,b=SH[46];m=a+(b-a)*.72;put(fx,boom(),m,.7);put(fx,ice(2),m,.12)
# music: plucked strings in the miyako-bushi scale + low drone
def pluck(fr,d=2.6,br=.5):
    n=int(d*sr);P=int(sr/fr);b=lp(nz(P),2500+5000*br,1);o=np.zeros(n);o[:P]=b/np.abs(b).max();y=o
    # block Karplus-Strong
    for s in range(P,n,P):
        q=y[s-P:s];e=min(P,n-s);q2=.5*(q+np.roll(q,1))*(.996 if fr<300 else .993);y[s:s+e]=q2[:e]
    t=np.arange(n)/sr;y=y*np.exp(-t*.9);return y*np.minimum(1,(d-t)/.1)
hz=lambda m:440*2**((m-69)/12)
MI=[50,51,55,57,58,62,63,67,69,70,74];YO=[50,52,55,57,59,62,64,67,69,71,74]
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
phrase(.6,SH[0][1],MI,.95,.22);phrase(SH[1][0],SH[8][1],MI,1.0,.22);phrase(SH[9][0],SH[12][0],MI,1.7,.16)
phrase(SH[19][0],SH[20][1],MI,1.4,.18);phrase(SH[21][0],SH[24][1],YO,.52,.26,5);phrase(SH[25][0],SH[26][1],MI,.9,.2);phrase(SH[27][0],SH[30][1],YO,.95,.17,4);phrase(SH[34][0],SH[34][1],MI,1.6,.14)
phrase(SH[40][0],SH[42][1],MI,1.5,.2);phrase(SH[43][0],SH[45][0],MI,1.1,.2);phrase(SH[46][0],END-.6,MI,.9,.2)
dr=0
for m,a in((26,1),(33,.5),(38,.55),(39,.22),(45,.18)):
    ph=2*np.pi*hz(m)*tt;dr=dr+a*np.stack([np.sin(ph+.6*np.sin(tt*.3+m)),np.sin(ph*1.003+.6*np.sin(tt*.23+m))],1)
dg=cut({21:.12,22:.15,23:.1,24:.1,25:.6,26:.7,27:.3,28:.25,29:.35,30:.4,13:1.3,14:1.3,15:1.3,16:1.3,17:1.4,18:1.6,35:.5,36:1.4,37:1.6,38:1.6,40:1.1,41:.9,45:1.5},.9,.5)
mus+=dr*dg[:,None]*.045
# heartbeat
def beats(a,b,p,g):
    t=a
    while t<b-.2:put(mus,boom(.5,52),t,g);put(mus,boom(.5,48),t+.2,g*.6);t+=p
beats(SH[15][0],w(10,17)-.3,.95,.34);beats(SH[34][0]+1,SH[37][0]+.2,.9,.34);beats(SH[38][0]+1,SH[40][0],.8,.3)
mus=mus+rev(mus,rir(2.2,3000),.20);fx=fx+rev(fx,rir(1.8,4000),.12)
e=np.abs(dry).max(1);k=int(.18*sr);e=uniform_filter1d(e,k);duck=1-.45*np.clip(e/.05,0,1)
x=vo*1.15+(mus*.75+fx*.62)*duck[:,None]
fo=np.minimum(1,(END-tt)/.35).clip(0,1)[:,None];x=np.tanh(x*fo*1.1)/1.1
sf.write('mix_raw.wav',x/np.abs(x).max()*.9,sr);bg=(mus*.75+fx*.62)*duck[:,None];r=lambda q:20*np.log10(np.sqrt((q**2).mean())+1e-9)
print('voz',r(vo*1.15),'fondo',r(bg),'dur',N/sr)
# speech clarity: voice/background in 300-4000 Hz while each line is spoken
b1=bp((vo*1.15).mean(1),300,4000);b2=bp(bg.mean(1),300,4000);fl=lambda q:20*np.log10(np.sqrt((q**2).mean())+1e-9)
print('SNR',[ (i,round(float(fl(b1[int(a*sr):int(b*sr)])-fl(b2[int(a*sr):int(b*sr)])))) for i,(a,b) in enumerate(T)])
sg=lambda x,i:round(float(fl(x[int(SH[i][0]*sr):int(SH[i][1]*sr)])))
print('mus/fx',[(i,sg(mus*.75,i),sg(fx*.62,i)) for i in range(0,47,2)])
