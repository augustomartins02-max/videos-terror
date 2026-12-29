import sys,json,numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt,fftconvolve
from script import EP
sys.argv+=['']
SR=48000;R=np.random.default_rng(5)
def filt(x,lo=None,hi=None,o=2):
    if lo and hi:s=butter(o,[lo,hi],'band',fs=SR,output='sos')
    elif lo:s=butter(o,lo,'high',fs=SR,output='sos')
    else:s=butter(o,hi,'low',fs=SR,output='sos')
    return sosfilt(s,x)
def tt(d):return np.arange(int(d*SR))/SR
def env(d,a,r):
    t=tt(d);return np.minimum(1,t/a)*np.exp(-t/r)
def boom(d=2.2):t=tt(d);return np.sin(2*np.pi*(34*t+26*(1-np.exp(-t*7))/7*2))*np.exp(-t*2.2)+filt(R.normal(0,1,len(t)),hi=130)*np.exp(-t*6)*.8
def sting(d=2.2):
    t=tt(d);x=sum(np.sin(2*np.pi*f*(1+.004*np.sin(2*np.pi*(5+i*.4)*t))*t+i)*(1/(1+.3*i)) for i,f in enumerate((311,329.6,466,493.9,739,784,1108,1174)))
    return filt(np.tanh(x*.5),lo=200)*np.minimum(1,t/.012)*np.exp(-t*2.1)
def riser(d):t=tt(d);k=t/d;return (filt(R.normal(0,1,len(t)),lo=700,hi=5000)*.5+sum(np.sin(2*np.pi*(f*t+f*.45*t*t/d)) for f in(110,117,165))*.25)*k**2.6
def ding():t=tt(1.8);return (np.sin(2*np.pi*1046*t)+.5*np.sin(2*np.pi*2093*t)+.25*np.sin(2*np.pi*3140*t))*np.exp(-t*3.2)
def door(d=1.0):t=tt(d);k=np.sin(np.pi*np.clip(t/d,0,1))**.6;x=filt(R.normal(0,1,len(t)),lo=90,hi=700)*k*.8+np.sin(2*np.pi*78*t)*k*.25;h=int(.93*len(x));x[h:]+=(np.exp(-tt(d)[:len(x)-h]*60)*filt(R.normal(0,1,len(x)-h),hi=300)*5);return x
def static(d):t=tt(d);return filt(R.normal(0,1,len(t)),lo=900,hi=9000)*(.6+.4*(R.random(int(d*30)+2).repeat(SR//30)[:len(t)]))*np.minimum(1,(d-t)/.05)
def click():t=tt(.08);return filt(R.normal(0,1,len(t)),lo=1200,hi=6000)*np.exp(-t*90)
def step():t=tt(.2);return filt(R.normal(0,1,len(t)),hi=420)*np.exp(-t*32)*1.6+filt(R.normal(0,1,len(t)),lo=1500,hi=4000)*np.exp(-t*90)*.15
def heart():t=tt(.9);b=lambda o:np.where(t>o,np.sin(2*np.pi*52*(t-o))*np.exp(-np.maximum(t-o,0)*17),0);return b(0)+.7*b(.24)
def rev(d,dec):t=tt(d);return filt(R.normal(0,1,len(t)),lo=250,hi=6000)*np.exp(-t*dec)*(t>.012)
WD=json.load(open('words.json'))
def ring(d=.75):
    t=tt(d);b=np.sign(np.sin(2*np.pi*22*t))*.5+.5;x=(np.sin(2*np.pi*1180*t)+.7*np.sin(2*np.pi*1492*t)+.35*np.sin(2*np.pi*2710*t)+.2*np.sin(2*np.pi*4100*t))*(.35+.65*b);r=np.minimum(1,(d-t)/.12);return x*r*np.minimum(1,t/.004)
def pick():t=tt(.25);return filt(R.normal(0,1,len(t)),lo=500,hi=4500)*(np.exp(-t*60)+.7*np.where(t>.09,np.exp(-np.maximum(t-.09,0)*70),0))
def line(d):t=tt(d);return filt(R.normal(0,1,len(t)),lo=400,hi=2800)*(.5+.5*np.sin(2*np.pi*.4*t)**2)
def rain(n):x=filt(R.normal(0,1,n),lo=500,hi=9000)*.5+filt(R.normal(0,1,n),hi=500)*.8;dr=np.zeros(n);ix=R.integers(0,n,n//900);dr[ix]=R.random(len(ix))*5;return x+filt(dr,lo=1800,hi=7000)*1.5
def engine(d,f0,f1):t=tt(d);f=f0+(f1-f0)*t/d;p=2*np.pi*np.cumsum(f)/SR;return sum(np.sin(p*k+k)/k for k in(1,2,3,4,6))*(.8+.2*np.sin(p/2))+filt(R.normal(0,1,len(t)),lo=60,hi=300)*.8
def hiss(d=.7):t=tt(d);return filt(R.normal(0,1,len(t)),lo=1800,hi=9000)*np.minimum(1,t/.03)*np.exp(-t*4.5)
def splash(d=1.6):t=tt(d);return filt(R.normal(0,1,len(t)),lo=250,hi=6000)*np.minimum(1,t/.01)*np.exp(-t*3.6)*1.3+np.sin(2*np.pi*(70*t-14*t*t))*np.exp(-t*7)
def drip():t=tt(.35);f=900+900*t/.35;return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*22)
def bubbles(d):
    n=int(d*SR);x=np.zeros(n+SR)
    for _ in range(int(d*26)):
        i=R.integers(0,n);t=tt(.09);f=R.uniform(260,900);x[i:i+len(t)]+=np.sin(2*np.pi*(f*t+f*2.2*t*t))*np.sin(np.pi*t/.09)*R.uniform(.3,1)
    return filt(x[:n],hi=1500)
def knock():t=tt(.18);return np.sin(2*np.pi*120*t)*np.exp(-t*30)+filt(R.normal(0,1,len(t)),lo=200,hi=1500)*np.exp(-t*45)*.8
def build(e,cuts):
    D=json.load(open('voice/dur.json'));T=[];t=.12
    for i,(s,x,p) in enumerate(EP[e]):n=D[f'{e}_{i:02d}'];T.append((t,t+n));t+=n+p
    N=int(t*SR);v=np.zeros(N);fx=np.zeros((N,2));bed=np.zeros((N,2));wet=np.zeros(N)
    def put(b,x,at,g,pan=0):
        i=max(0,int(at*SR));x=x[:max(0,N-i)];
        if b.ndim==1:b[i:i+len(x)]+=x*g
        else:b[i:i+len(x),0]+=x*g*min(1,1-pan);b[i:i+len(x),1]+=x*g*min(1,1+pan)
    from scipy.signal import resample_poly
    for i,(s,x,p) in enumerate(EP[e]):
        a,sr=sf.read(f'vt/{e}_{i:02d}.wav');a=resample_poly(a,SR,sr);a=filt(a,lo=75) if s!='tel' else np.tanh(filt(a,lo=380,hi=2900,o=3)*9)*.5;a/=np.sqrt((a**2).mean())/.12
        q={'eco':1.0}.get(s,0)
        put(v,a*(.55 if s=='eco' else 1),T[i][0],1);put(wet,a,T[i][0],.9 if s=='eco' else .32 if x.startswith('¡') else .22 if s=='nino' else .06)
    tm=np.arange(N)/SR
    base={1:(55,58.3,82.4),2:(49,51.9,73.4),3:(46.2,55,69.3),4:(51.9,55,77.8),5:(43.7,46.2,65.4),6:(41.2,58.3,61.7)}[e]
    for c in(0,1):
        for j,f in enumerate(base):bed[:,c]+=np.sin(2*np.pi*f*tm+j+c*.7+1.5*np.sin(2*np.pi*(.07+.02*j)*tm+c))*(.5+.35*np.sin(2*np.pi*(.05+.013*j)*tm+j*2+c))*.055
        bed[:,c]+=filt(R.normal(0,1,N),lo=120,hi=480)*.018
    hum=(np.sin(2*np.pi*120*tm)+.5*np.sin(2*np.pi*240*tm)+.35*np.sin(2*np.pi*360*tm))*(.010 if e!=3 else .005);bed+=hum[:,None]
    end=t;L=lambda i:T[i][0];E=lambda i:T[i][1]
    if e==3: # broken music box
        notes=[76,72,69,72,74,71,68,71];n=0;at=.3
        while at<L(9)-.3:
            f=440*2**((notes[n%8]-69)/12)*(1+.006*np.sin(n*1.7));d=tt(1.6);put(fx,(np.sin(2*np.pi*f*2*d)+.3*np.sin(2*np.pi*f*5.4*d)*np.exp(-d*9))*np.exp(-d*3.4),at,.020,.4*np.sin(n));at+=.46+(.25 if n%8==7 else 0);n+=1
    if e==1:
        put(fx,ding(),.0,.07);put(fx,door(),.15,.22);put(fx,boom(),1.0,.35)
        put(fx,np.concatenate([click()]*1),L(3)+.8,.2);put(fx,ding(),E(4)-.55,.16);put(fx,boom(),E(4)-.5,.45);put(fx,door(),E(4)+.1,.25)
        put(fx,riser(2.4),L(6)-2.4,.16);put(fx,sting(),L(6)-.05,.17);[put(fx,step(),L(6)+.02+k*.21,.12+.03*k) for k in range(8) if L(6)+k*.21<L(7)]
        put(fx,boom(),L(7),.4);put(fx,door(),L(7)+.40*(E(7)-L(7))+.1,.3);put(fx,ding(),L(8)-.25,.13);put(fx,door(1.1),L(8),.25);put(fx,boom(),L(8)+.42*(E(8)-L(8)),.4)
        put(fx,riser(2),L(10)-2.05,.14);put(fx,sting(),L(10)-.05,.15);[put(fx,step(),L(10)+k*.21,.12+.03*k) for k in range(8) if L(10)+k*.21<L(11)]
        put(fx,door(1.2),end-1.35,.28);put(fx,boom(),end-.35,.4)
    if e==2:
        c4=L(3)+.62*(E(3)-L(3));put(fx,static(.5),1.0,.03);put(fx,boom(),.1,.4);put(fx,static(.55),c4,.07);put(fx,click(),c4,.3)
        for i in(4,6,7,9):put(fx,static(.18),L(i),.06);put(fx,static(T[i][1]-T[i][0]+EP[2][i][2]),L(i),.008)
        put(fx,boom(),L(5)+.45*(E(5)-L(5)),.45);s=L(7)+.52*(E(7)-L(7));put(fx,riser(1.8),s-1.8,.13);put(fx,sting(),s,.17);put(fx,boom(),s,.4);put(fx,static(.25),s,.07)
        put(fx,riser(2.4),L(9)-.5,.16);k9=L(9)+.62*(L(10)-L(9));put(fx,sting(3),k9,.19);put(fx,boom(),k9,.5)
        [put(fx,heart(),L(10)+k*.95,.30) for k in range(3)];put(fx,boom(),L(11)+.6*(end-L(11)),.5);put(fx,sting(),L(11)+.62*(end-L(11)),.10)
    if e==3:
        put(fx,boom(),.1,.4);put(fx,boom(),L(2)+.6*(E(2)-L(2)),.35);[put(fx,step(),L(1)+k*.52,.10) for k in range(int((L(2)-L(1))/.52))];[put(fx,step(),L(5)+k*.42,.10,(-.2,.2)[k%2]) for k in range(int((L(6)-L(5))/.42))]
        put(fx,riser(2.6),L(9)-2.6,.12);put(fx,boom(),L(9),.4);m=L(9)+.45*(E(9)-L(9));put(fx,sting(),m,.12);[put(fx,heart(),L(9)+k*.9,.28) for k in range(3)];put(fx,sting(3),L(10),.19);put(fx,boom(3),L(10),.55)
    wt=lambda i,j:T[i][0]+WD[f'{e}_{i:02d}'][j][1]
    def lay(x,a,b,g,f=.08):
        i,j=int(a*SR),min(N,int(b*SR));y=x[:j-i]*g;k=int(f*SR);y[:k]*=np.linspace(0,1,k);y[-k:]*=np.linspace(1,0,k);bed[i:i+len(y)]+=y[:,None]
    if e==4:
        for a in(.05,1.25,2.45):put(fx,ring(.75),a,.075)
        put(fx,boom(),L(1)+.75*(E(1)-L(1)),.4);put(fx,click(),L(1)+.75*(E(1)-L(1)),.25)
        for j in(0,3,5):put(fx,ring(.55),wt(2,j),.060)
        put(fx,pick(),wt(2,6),.35);lay(line(L(8)-E(2)),E(2),L(8)-.3,.030)
        put(fx,boom(),L(5),.35);[put(fx,heart(),E(5)+k*.85,.28) for k in range(4) if E(5)+k*.85<L(7)]
        put(fx,riser(1.6),L(7)-1.6,.12);put(fx,sting(),L(7)+.35,.12);put(fx,boom(),E(7)+.05,.5);put(fx,pick(),E(7)+.25,.3)
        m=wt(8,3);[put(fx,static(.12),m-.5+.32*k,.05) for k in range(3)];put(fx,boom(),m+.3,.4)
        put(fx,riser(2),L(9)-2,.12);put(fx,sting(2.6),L(9)+.05,.18);put(fx,boom(),L(9),.5)
        m=wt(10,6)
        for a in(m,wt(10,7)+.25,m+1.35):put(fx,ring(.42),a,.07)
    if e==5:
        rn=rain(N);b=lambda x,y,g:lay(rn[int(x*SR):],x,y,g)
        b(0,L(3),.055);b(L(3),L(7),.016);b(L(7),end,.055)
        lay(engine(2.1,62,38),0,2.05,.05);put(fx,hiss(),2.0,.16);lay(engine(1.9,60,38),L(2),L(2)+1.85,.05);put(fx,hiss(),L(2)+1.75,.16);[put(fx,step(),L(2)+2.3+k*.35,.10) for k in range(3)]
        lay(engine(L(7)-L(3),44,44),L(3),L(7),.030);[put(fx,click(),L(3)+x,.12) for x in(.6,.8,2.3,2.5)]
        put(fx,riser(2.2),L(5)-2.2,.13);put(fx,sting(),L(5),.13);put(fx,boom(),L(5),.45);put(fx,boom(3),L(6),.55);[put(fx,heart(),L(6)+k*.8,.3) for k in range(3)]
        put(fx,hiss(),L(7)+.25,.18);put(fx,sting(),L(8)-.05,.14);[put(fx,knock(),L(8)+.05+k*.19,.35,(-.2,.2)[k%2]) for k in range(int((L(9)-L(8)-.1)/.19))]
        put(fx,boom(3),L(9)-.02,.5);[put(fx,click(),L(9)+x,.1) for x in(.9,1.1)]
        put(fx,hiss(),L(10)+.45,.16);lay(engine(end-L(10)-.8,38,66),L(10)+.8,end,.05)
    if e==6:
        t=tm;lay(filt(R.normal(0,1,N),lo=150,hi=900)*(.5+.5*np.sin(2*np.pi*.35*t)**2),0,end,.030)
        q=0.4
        while q<end:put(fx,drip(),q,.05,.5*np.sin(q*9));q+=.9+.8*R.random()
        for a,b_ in((.2,L(1)),(L(3),L(6))):
            q=a
            while q<b_-.5:put(fx,splash(.6),q,.045,.4*np.sin(q*5));q+=.62
        [put(fx,step(),L(2)+k*.5,.11) for k in range(int((L(3)-L(2))/.5))];put(fx,boom(),L(3),.35)
        for j in range(3):put(fx,boom(1),wt(4,j),.22)
        put(fx,riser(2),L(6)-2,.09);put(fx,boom(),L(6),.4);[put(fx,step(),L(6)+1.1+k*.42,.09) for k in range(4)]
        m=wt(7,5);put(fx,sting(1.6),m,.10);put(fx,boom(),m,.45);b8=E(8)+.35
        put(fx,riser(b8-L(8)),L(8),.17);put(fx,sting(1.4),b8-.35,.17);put(fx,splash(),b8-.05,.55);put(fx,boom(3),b8,.6);lay(bubbles(L(9)-b8),b8,L(9),.13);[put(fx,heart(),b8+.3+k*.75,.35) for k in range(2)]
        [put(fx,drip(),L(9)+.5+k*.6,.07) for k in range(4)];put(fx,sting(3),L(10)+.35,.15);put(fx,boom(3),L(10)+.3,.55)
    out=np.zeros((N,2))
    for c in(0,1):
        ir=rev(1.9,3.1);ir/=np.sqrt((ir**2).sum());out[:,c]=v+fftconvolve(wet,ir)[:N]*.7+fftconvolve(fx[:,c],ir)[:N]*.28
    k=np.convolve(np.abs(v),np.ones(4800)/4800,'same');duck=1-.45*np.clip(k/.06,0,1)
    out+=fx*(1-.25*np.clip(k/.06,0,1))[:,None]+bed*duck[:,None]*1.2
    out=np.tanh(out*1.5)*.8;fi=int(.03*SR);out[:fi]*=np.linspace(0,1,fi)[:,None];out[-fi:]*=np.linspace(1,0,fi)[:,None]
    sf.write(f'mix{e}.wav',out,SR);print(e,t)
if __name__=='__main__':
    for e in [int(x) for x in sys.argv[1:] if x]:build(e,None)
