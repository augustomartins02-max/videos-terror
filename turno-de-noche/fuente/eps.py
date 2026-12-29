import sys,time,json,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import lib,wave
import numpy as np
from lib import *
from script import EP
def timing(e):
    T=[];t=.12;env=[]
    for i,(s,x,p) in enumerate(EP[e]):
        n=json.load(open(f'{W}/voice/dur.json'))[f'{e}_{i:02d}'];T.append((t,t+n));t+=n+p
    return T,t
ENV={}
def mouth(e,i,T,t):
    k=(e,i)
    if k not in ENV:ENV[k]=np.load(f'{W}/voice/{e}_{i:02d}.npy')
    j=int((t-T[i][0])*30);a=ENV[k];return .18+1.25*(a[j] if 0<=j<len(a) else 0)
def sm(t,a,b):
    x=min(1,max(0,(t-a)/(b-a)));return x*x*(3-2*x)
def blink(t):return .08 if (t%2.7)>2.58 else 1
def mix(a,b,k):return tuple(x+(y-x)*k for x,y in zip(a,b))
pi=math.pi
SH=[]   # (ep,a,b,fps,fx,init)  init returns tick(t_local,k 0..1,T_global)
def ep1():
    T,end=timing(1);L=lambda i:T[i][0];E=lambda i:T[i][1];out=[]
    def add(a,b,fps,f,fx=''):out.append((a,b,fps,f,fx))
    def base(num='13',cor=True,closed=False):
        reset()
        if cor:corridor(0)
        l=Lift(num)
        if not cor:
            for d in l.door:d.hide_render=not closed
        return l
    def s1():
        l=base();e=Char('eco',(0,8.5,0));e.face(mouth=.3)
        def f(t,k,g):
            l.open(sm(t,.15,1.0));e.head.rotation_euler[1]=.45*sm(t,1.3,2.2);e.root.location[1]=8.5-1.6*sm(t,2.2,3.6);e.walk(t*7,.3*(t>2.2))
            cam((0,-1.72+.75*k,1.42),(0,6,1.18),26+4*k)
        return f
    add(0,L(1),15,s1)
    def s2():
        l=base('12',False);n=plane(.42,.42,(.52,-1.79,1.62),mat('n1',img='note1.png',uv=True,rough=.9),rot=(pi/2,0,pi));area((.7,.3,1.7),.6,16,(255,226,190),(1.3,0,2.7))
        c=Char('leo',(-.12,-1.05,0),pi-.05)
        def f(t,k,g):
            c.face(look=(.1 if t<1.7 else -.5,.1),brow=.1,mouth=mouth(1,1,T,g),wide=blink(t+.4),raise_=.02);c.head.rotation_euler[2]=-.35*sm(t,1.7,2.1);c.head.rotation_euler[0]=.03*math.sin(t*5);c.body.scale[2]=1+.012*math.sin(t*3)
            c.pose(1,-.1);c.pose(0,-1.9*sm(t,1.5,2.0),.1,-.4*sm(t,1.5,2))
            cam((.12,1.35-.25*k,1.42),(.08,-1.4,1.3),36)
        return f
    add(L(1),L(2),10,s2)
    def s3():
        l=base('12',False);p=mat('pan',(170,172,176),.3,.9);box((.40,.03,1.0),(0,-1.70,1.35),p,bev=.01)
        for k in range(12):
            x=-.09 if k%2==0 else .09;z=.98+(k//2)*.125
            box((.11,.03,.09),(x,-1.68,z),mat('rim',(60,60,66),.3,.8),bev=.012);plane(.085,.07,(x,-1.663,z),mat(f'bt{k}',img=f'b{k+1}.png',uv=True,emit=1.1 if k==11 else .55),rot=(pi/2,0,pi))
        area((.4,-.8,1.9),.4,9,(255,230,200),(.9,0,2.6))
        def f(t,k,g):
            z=1.12+.52*sm(k,.05,.75);cam((.16,-.86,z+.05),(0,-1.7,z),42)
        return f
    add(L(2),L(3),10,s3)
    def s4():
        l=base('12',False);a=l.light;c=Char('leo',(-.18,-1.2,0),pi+.25)
        def f(t,k,g):
            fl=.12 if (int(t*10)%23 in(9,10,12)) else 1;a.data.energy=30*fl
            c.face(look=(.3*math.sin(t*2),.9*sm(t,1.4,1.9)),brow=.18,mouth=.18,wide=blink(t),raise_=.03);c.head.rotation_euler[0]=.22*sm(t,1.4,1.9);c.head.rotation_euler[2]=.25*math.sin(t*1.6)
            c.root.location[2]=.012*(int(t*10)%2)*(t>.6)
            cam((.74,-.10,2.28-.08*k),(-.12,-1.12,.98),19+2*k,roll=4*k)
        return f
    add(L(3),L(4)-.1,10,s4)
    def s5():
        l=base('12',False,True);b=plane(.42,.26,(0,-.058,2.23),mat('disp13',img='d13.png',emit=3,uv=True));cut=T[4][0]+(T[4][1]-T[4][0])*.55-(L(4)-.1)
        def f(t,k,g):
            on=t>cut;b.hide_render=not on;l.disp.hide_render=on or (cut-.25<t<cut-.1);cam((.05,-.95,1.98),(0,0,2.21),42-(-5*k))
        return f
    s6a=E(4)+.1
    add(L(4)-.1,s6a,10,s5)
    m=L(5)+.42*(E(5)-L(5))
    def s6():
        l=base();c=Char('leo',(-.27,-.62,0),0);c.root.rotation_euler[2]=pi;e=Char('eco',(.12,9,0))
        def f(t,k,g):
            l.open(sm(t,.1,.95));cam((.42,-1.76,1.62),(.0,4,1.15),23+2*k);c.head.rotation_euler[2]=.12*math.sin(t*2);c.root.location[1]=-.62-.12*sm(t,.9,1.3)
        return f
    add(s6a,m,15,s6)
    def s7():
        l=base();l.open(1);e=Char('eco',(0,8.5,0));e.face(mouth=.18)
        def f(t,k,g):
            e.head.rotation_euler[0]=-.45+.45*sm(k,.35,.6);e.head.rotation_euler[1]=.3*sm(k,.6,.9);cam((0,-.6,1.3),(0,8.5,.98),68+24*k)
        return f
    add(m,L(6)-.1,10,s7)
    def run(kind,li):
        def s():
            l=base();l.open(1);l.root=None;c=Char(kind,(0,7,0));l1=area((0,-.2,1.9),.8,0,(220,235,255),(1.2,0,0))
            def f(t,k,g):
                c.root.location[1]=7-5.9*k**1.15;c.walk(t*15,.85);c.pose(0,-1.9,.35,-.3);c.pose(1,-1.7,-.35,-.3);c.face(mouth=max(.9,mouth(1,li,T,g)*1.3),wide=1.2,brow=.35,raise_=.05,mw=1.25);c.head.rotation_euler[1]=.12*math.sin(t*15);l1.data.energy=30*k
                cam((0,-.55,1.25),(0,3,1.12),27)
            return f
        return s
    add(L(6)-.1,L(7),15,run('eco',6))
    m7=L(7)+.40*(E(7)-L(7))
    def s9():
        l=base('13',False);c=Char('leo',(0,-1.05,0),pi);area((0,.35,1.6),.9,30,(255,214,130),(1.45,0,pi))
        def f(t,k,g):
            c.face(look=(0,0),mouth=.5,wide=1.25,raise_=.06,brow=.3,mw=.7);c.root.location[1]=-1.05-.15*sm(t,0,.3);cam((0,.55-.35*k,1.42),(0,-1.2,1.30),36)
        return f
    add(L(7),m7,10,s9)
    def s9b():
        l=base();e=Char('eco',(0,1.3,0));area((0,-.3,1.7),.6,16,(220,235,255),(1.3,0,0))
        def f(t,k,g):
            l.open(1-sm(k,.15,.85));e.root.location[1]=1.7-1.0*sm(k,0,.45);e.face(mouth=1.7,wide=1.25,brow=.35,raise_=.05,mw=1.3);e.pose(0,-2.2,.3);e.pose(1,-2.2,-.3);cam((0,-1.5,1.4),(0,1,1.32),30)
        return f
    add(m7,L(8),15,s9b)
    m8=L(8)+.42*(E(8)-L(8))
    def s10():
        l=base();c=Char('leo',(-.24,9.2,0),0)
        def f(t,k,g):
            l.open(sm(t,.1,1.1));c.head.rotation_euler[2]=.3*math.sin(t*5);cam((.45,11.6-.4*k,1.7),(-.05,2,1.0),30)
        return f
    add(L(8)-.05,m8,15,s10)
    def s11():
        l=base();c=Char('leo',(0,9.4,0),pi);area((0,11.2,1.7),.8,14,(255,232,180),(1.35,0,pi))
        def f(t,k,g):
            c.face(look=(math.sin(t*4)*.8,-.6*sm(t,.4,.7)+.6*sm(t,1.3,1.6)),mouth=.35,wide=1.15,brow=.3,raise_=.04);c.head.rotation_euler[2]=.3*math.sin(t*4);cam((0,11.4-.3*k,1.4),(0,9.4,1.25),38)
        return f
    add(m8,L(9),10,s11)
    def s12():
        l=base();l.open(1);c=Char('nuevo',(0,-.95,0),pi);c.face(look=(0,0),mouth=.18,brow=.15)
        def f(t,k,g):
            c.face(wide=blink(t+1.2),brow=.2,raise_=.03);cam((0,7.5-3.2*k,1.35),(0,-1,1.12),50)
        return f
    add(L(9),L(10)-.05,15,s12)
    add(L(10)-.05,L(11),15,run('leo',10))
    def s13():
        l=base('13');c=Char('nuevo',(0,-.95,0),pi);area((0,.9,1.8),.6,12,(255,222,150),(1.2,0,pi))
        def f(t,k,g):
            l.open(1-sm(k,.55,.97));c.face(look=(0,.1 if k<.5 else .7*sm(k,.5,.6)),mouth=.4,wide=1.2,brow=.35,raise_=.05,mw=.7);c.root.location[1]=-.95-.2*sm(k,0,.3);cam((0,1.75-.35*k,1.42),(0,-1,1.36),36)
        return f
    add(L(11),end,15,s13)
    return out,end
def ep2():
    T,end=timing(2);L=lambda i:T[i][0];E=lambda i:T[i][1];out=[]
    def add(a,b,fps,f,fx=''):out.append((a,b,fps,f,fx))
    POS=((-.68,1.12,1.03),(0,1.18,1.03),(.68,1.12,1.03),(0,1.18,1.54))
    def base(four='off',sit=True,glow=1,ceilng=14,front=False):
        reset();world((.03,.05,.07),1);office(front);ch=chair();r=s=None
        for i in range(0 if front else 3):crt(POS[i],f'cam{i+1}.png',True,rot=(-.28,0,.28)[i]*-1)
        if not front:r,s=crt(POS[3],{'off':'off','st':'static.png','cam':'cam4.png'}[four],four!='off')
        area((0,.85+.5*front,1.3),.9,(16+0*front)*glow,(205,228,246) if front else (140,205,255),(-1.45,0,0));area((0,-1.2,2.55),.7,ceilng*2,(255,206,150))
        c=None
        if sit:
            c=Char('leo',(0,.08,0),pi);c.sit();c.root.location=(0,.05,.02)
        return c,r,s
    def note(loc,z=0,sz=.26):return plane(sz,sz,loc,mat('n2',img='note2.png',uv=True,rough=.9),rot=(pi/2,z,0))
    def s1():
        c,r,s=base('st',False);n=note((.08,1.095,1.56),.09,.23);key=area((.5,.3,1.9),.4,9,(255,222,170),(.9,0,.6));g=area((0,1.0,1.55),.5,0,(200,225,255),(pi/2+.0,0,0))
        off=plane(.47,.35,(0,1.108,1.56),mat('off2',(6,8,10),.08,coat=1))
        def f(t,k,q):
            on=t>1.0 and int(t*15)%7!=3;off.hide_render=on;cam((-.02,.42+.12*k,1.60),(.03,1.1,1.56),34)
        return f
    add(0,L(1),15,s1)
    def s2():
        c,r,s=base(front=True);c.pose(0,-1.0,.0,-.5);c.pose(1,-1.0,0,-.5)
        def f(t,k,g):
            c.face(look=(0,.5 if t<1.3 else -.1),mouth=mouth(2,1,T,g),brow=.12,raise_=.03,wide=blink(t+.3));c.head.rotation_euler[2]=.08*math.sin(t*2);cam((.35-.1*k,1.95,1.6),(0,-.1,1.12),36)
        return f
    add(L(1),L(2),10,s2)
    def s3():
        c,r,s=base();c.root.location[0]=-.0;ch=None;note((.0,1.095,1.56),.09,.2)
        def f(t,k,g):
            c.head.rotation_euler[2]=.35*math.sin(k*5);cam((1.0-.1*k,-2.1,2.15),(.05,1.1,1.12),36)
        return f
    add(L(2),L(3),10,s3)
    def s4():
        c,r,s=base('st',False);im=plane(.47,.35,(0,1.1085,1.56),mat('c4',img='cam4.png',emit=1.6,uv=True));off=plane(.47,.35,(0,1.107,1.56),mat('off2',(6,8,10),.08,coat=1));cut=.62*(E(3)-L(3))
        def f(t,k,g):
            st=cut<t<cut+.55;off.hide_render=t>=cut;im.hide_render=t<cut+.55;cam((.12,.15+.18*k,1.45),(0,1.1,1.42),31)
        return f
    add(L(3),L(4),10,s4)
    def cctv(li,wave=False,shade=None,a=0,near=False):
        def s():
            c,r,sc=base('cam',glow=1.4,ceilng=55);lib.S.render.resolution_x,lib.S.render.resolution_y=450,800;c.pose(0,-.9,0,-.4);c.pose(1,-.9,0,-.4)
            sh=Shade((-.05,-.62,0),-.0) if near else Shade((-.58,-.55,0),pi) if shade is not None else None
            if near:sh.root.rotation_euler[2]=pi;
            def f(t,k,g):
                if wave:
                    w=sm(t,.1,.6);c.pose(1,-.9-2.0*w,.95*w,-.4*(1-w));
                if sh:
                    if near:sh.head.rotation_euler[2]=(pi*.93)*sm(k,.45,.75) ;sh.head.rotation_euler[0]=.25
                    else:sh.show(t>shade)
                if near:c.head.rotation_euler[2]=0
                cam((1.0,-2.6,2.5),(-.16,.1,1.0),29)
            return f
        return s
    add(L(4),L(5),10,cctv(4),'cctv')
    def s6():
        c,r,s=base(front=True);c.pose(0,-1.0,.0,-.5);c.pose(1,-1.0,0,-.5)
        def f(t,k,g):
            c.face(look=(0,.45),mouth=.25+.5*sm(k,.55,.7),brow=-.25+.6*sm(k,.45,.6),wide=.65+.6*sm(k,.45,.6),raise_=.05*sm(k,.45,.6),mw=.8);cam((.0,1.55-.25*k,1.42),(0,-.1,1.24),42)
        return f
    add(L(5),L(6),10,s6)
    add(L(6),L(7),10,cctv(6,True),'cctv')
    add(L(7),L(8),10,cctv(7,False,.52*(E(7)-L(7))),'cctv')
    def s9():
        c,r,s=base(front=True);c.pose(0,-1.0,.0,-.5);c.pose(1,-1.0,0,-.5)
        def f(t,k,g):
            c.head.rotation_euler[2]=2.5*sm(t,.05,.45)-2.5*sm(k,.8,.97);c.body.rotation_euler[2]=.4*sm(t,.05,.45)-.4*sm(k,.8,.97);c.face(look=(0,.3),mouth=.4,wide=1.2,brow=.3,raise_=.05);cam((.55,1.9,1.75),(-.12,-1.2,1.05),28)
        return f
    add(L(8),L(9),15,s9)
    add(L(9),L(10),10,cctv(9,near=True,shade=0),'cctv')
    m=L(10)+.50*(E(10)-L(10))
    def s11():
        c,r,s=base(front=True,ceilng=5,glow=.6);sh=Shade((-.36,-.95,0),pi);sh.head.rotation_euler[0]=-.1;c.pose(0,-1.0,.0,-.5);c.pose(1,-1.0,0,-.5)
        def f(t,k,g):
            sh.root.location[2]=-.5+.62*sm(k,.1,.7);c.face(look=(.9*sm(k,.5,.6)-.9*sm(k,.8,.85),.1),mouth=.12,wide=1.28,brow=.4,raise_=.06,mw=.6);c.head.rotation_euler[1]=.012*(int(t*10)%2);cam((0,1.8-.25*k,1.42),(0.02,-.2,1.40),34)
        return f
    add(L(10),m,10,s11)
    def s12():
        c,r,s=base('cam',False,ceilng=2,glow=.25);area((-1.6,-.2,2.0),.5,70,(255,150,70),(0,-1.0,0));n=plane(.30,.30,(.02,.52,.785),mat('n2',img='note2.png',uv=True,rough=.9),rot=(0,0,.12));bl=mat('shade',(5,4,7),.55)
        h=empty((.3,.28,.84))
        for j in range(4):box((.026,.26,.03),(-.09+.055*j,.12-.012*j*j,-.02),bl,h,.01,rot=(-.25,0,.12*(1.5-j)*-1))
        box((.2,.18,.06),(0,-.06,0),bl,h,.02);box((.09,.9,.09),(.06,-.55,.08),bl,h,.03,rot=(.1,0,.1))
        def f(t,k,g):
            h.location[0]=.95-.72*sm(k,.35,.62);cam((-.03,.02+.05*k,1.42),(.02,.53,.80),38)
        return f
    add(m,L(11),10,s12)
    def s13():
        c,r,s=base('off',False,glow=.12,ceilng=10);note((-.06,1.095,1.56),.09,.23);sh=Shade((1.2,.82,-.50),-.35);key=area((-.5,.3,1.9),.4,10,(255,222,170),(.9,0,-.6))
        def f(t,k,g):
            sh.root.location[0]=1.2-.88*sm(k,.4,.8);cam((-.0,-.02,1.60),(.03+.04*k,1.1,1.57),30)
        return f
    add(L(11),end,15,s13)
    return out,end
def ep3():
    T,end=timing(3);L=lambda i:T[i][0];E=lambda i:T[i][1];out=[]
    def add(a,b,fps,f,fx=''):out.append((a,b,fps,f,fx))
    def base(leo=None,nino=None,key=((.8,6.5,3.7),(0,0,0),520,46),bal=True,kind='leo'):
        reset();mall();world((.03,.045,.1),1.6)
        k=spot(*key,(255,226,186),.06);
        for y in(-2,5,12,19):area((0,y,3.95),1.6,48,(96,130,230))
        c=Char(kind,leo,0,shadow=False) if leo else None
        n=Char('nino',nino,0,scale=.74) if nino else None;b=None
        if n:
            n.pose(1,-.9,0,-1.2)
            if bal:b=balloon((nino[0]+.27,nino[1]-.36,.62))
        return c,n,b,k
    BACK=((.5,7.0,3.8),(0,0,.2),900,40)      # light behind subject: shadow falls toward camera
    def hold(c,n,b,y,ph,amp=.45):
        c.root.location=(-.36,y,0);n.root.location=(.36,y,0);c.walk(ph,amp);n.walk(ph*1.25,amp);c.pose(1,-.12,-.33,-.05);n.pose(0,-.25,.75,-.1);n.pose(1,-.9,0,-1.2)
        if b:b.location=(.63,y-.34,.62+.03*math.sin(ph));b.rotation_euler[0]=.08*math.sin(ph)
    def s1():
        c,n,b,k=base(None,(0,0,0),((.0,5.6,2.6),(0,0,.1),1300,40));n.root.rotation_euler[2]=pi;b.location=(-.27,.36,.62)
        def f(t,q,g):
            n.head.rotation_euler[2]=2.45*sm(t,1.9,2.6);n.face(mouth=.18,mw=1.5,look=(0,.2));b.rotation_euler[1]=.06*math.sin(t*2);cam((.0,-4.9+1.5*q,.85+.2*q),(0,0,.62),31)
        return f
    add(0,L(1),15,s1)
    def s2():
        c,n,b,k=base((0,0,0),None,((1.8,-4.2,3.7),(0,0,.9),620,40));fl=box((.07,.07,.26),(0,-.02,-.22),mat('torch',(20,20,22),.3,.5),c.arm[0][1],.02)
        def f(t,q,g):
            y=1.9-1.5*q;c.root.location[1]=y;c.walk(t*6,.4);c.pose(0,-.8,.05,-.5);c.face(look=(.5*math.sin(t*2),0),mouth=mouth(3,1,T,g),brow=.08,wide=blink(t),raise_=.01);cam((.15,-2.55,1.35),(0,1,1.08),32)
        return f
    add(L(1),L(2),15,s2)
    m2=L(2)+.60*(E(2)-L(2))
    def s3():
        c,n,b,k=base(None,(0,4.6,0),((.0,7.0,3.8),(0,4.6,.3),900,46))
        def f(t,q,g):b.rotation_euler[1]=.05*math.sin(t*2);cam((-.4,-3.4+1.2*q,1.6),(0,8,1.3),27)
        return f
    add(L(2),m2,15,s3)
    def s4():
        c,n,b,k=base(None,(0,0,0),((1.6,-3.6,3.6),(0,0,.6),620,40))
        def f(t,q,g):b.rotation_euler[1]=.06*math.sin(t*2);n.face(look=(0,.5),brow=.3,mouth=.18,raise_=.03);n.head.rotation_euler[0]=.10*q;cam((-.1,-2.9+.4*q,.95),(.08,0,.80),36)
        return f
    add(m2,L(3),10,s4)
    def kid(li,lk=(0,.7),br=.3,mw=1,cl=0,dz=0):
        def s():
            c,n,b,k=base(None,(0,0,0),((1.4,-3.2,3.2),(0,0,.7),560,40))
            def f(t,q,g):b.rotation_euler[1]=.06*math.sin(t*2);b.location[1]=-.2;n.face(look=lk,brow=br,mouth=mouth(3,li,T,g),wide=blink(t+.5) if not cl else 1.15,raise_=.03,mw=mw);n.head.rotation_euler[0]=.16;n.head.rotation_euler[1]=cl*.28*q;cam((-.12,-1.9+(.25+.35*cl)*q,1.08),(.03,0,.86),42)
            return f
        return s
    add(L(3),L(4),10,kid(3))
    def s6():
        c,n,b,k=base(None,(0,0,0),((1.5,3.2,3.4),(0,0,0),800,44))
        def f(t,q,g):b.rotation_euler[1]=.06*math.sin(t*2);z=sm(q,.5,.85);cam((-.5,-2.5,1.7),(-.25,-.7*(1-z),.08+.62*z),32)
        return f
    add(L(4),L(5),10,s6)
    def s7():
        c,n,b,k=base((0,0,0),(0,0,0),((1.8,-5.5,3.7),(0,-.8,.5),800,44))
        def f(t,q,g):
            y=1.6-2.2*q;hold(c,n,b,y,t*6);c.face(look=(.7,-.4),mouth=.18,mw=1.4,wide=blink(t),raise_=.02);n.face(look=(-.6,.7),mouth=.18,mw=1.4);cam((-.2,-4.1-.3*q,1.05),(0,0,.95),33)
        return f
    add(L(5),L(6),15,s7)
    add(L(6),L(7),10,kid(6,(-.6,.8),.0,1.2))
    def s9():
        c,n,b,k=base((0,0,0),None,((1.6,-3.6,3.6),(0,0,1),560,40))
        def f(t,q,g):c.face(look=(.7,-.8),mouth=mouth(3,7,T,g),brow=.05,wide=1,raise_=.05);c.head.rotation_euler[0]=-.14;c.head.rotation_euler[2]=.25;cam((.35,-1.85,1.12),(0,0,1.26),38)
        return f
    add(L(7),L(8),10,s9)
    add(L(8),L(9),10,kid(8,(0,.25),-.15,1.1,1))
    m9=L(9)+.45*(E(9)-L(9))
    def s11():
        c,n,b,k=base((0,0,0),None,((1.6,-3.6,3.6),(0,0,1),560,40))
        def f(t,q,g):c.face(look=(.5*sm(q,.2,.6),-1*sm(q,.2,.6)),mouth=.3,brow=.35*q,wide=1+.25*q,raise_=.05*q,mw=.7);c.head.rotation_euler[0]=-.25*sm(q,.2,.6);cam((0,-1.9+.2*q,1.3),(0,0,1.26),38)
        return f
    add(L(9),m9,10,s11)
    def s12():
        c,n,b,k=base((0,0,0),(0,0,0),((1.2,4.2,3.4),(0,0,0),1000,46));hold(c,n,b,0,0,0)
        def f(t,q,g):c.head.rotation_euler[0]=-.35;b.rotation_euler[1]=.05*math.sin(t*2);cam((-.15,-2.6+.35*q,3.05-.2*q),(0,-.72,.25),29)
        return f
    add(m9,L(10)-.02,10,s12)
    def s13():
        c,n,b,k=base((0,0,0),(0,0,0),((1.4,-3.8,3.4),(0,0,.8),560,44),kind='eco');hold(c,n,b,0,0,0)
        def f(t,q,g):c.face(look=(0,-.3+.4*sm(q,.5,.8)),mouth=.3+.5*q,wide=1.2,brow=.4,raise_=.05,mw=.7);n.face(look=(-.5,.8),mouth=.18,mw=1.7,brow=-.1);n.head.rotation_euler[0]=.2;n.head.rotation_euler[2]=-.35;cam((-.1,-3.0+.5*q,1.2),(.0,0,1.0),33)
        return f
    add(L(10)-.02,end,10,s13)
    return out,end
EPS={1:ep1,2:ep2,3:ep3}
def shoot(path):
    S=lib.S;S.render.filepath=path;bpy.ops.render.render(write_still=True)
if __name__=='__main__':
    sys.modules['eps']=sys.modules['__main__']
    import eps2;EPS.update({4:eps2.ep4,5:eps2.ep5,6:eps2.ep6})
    mode=sys.argv[1]
    if mode=='cams':
        def go(n):lib.S.render.resolution_x,lib.S.render.resolution_y=480,360;lib.S.cycles.samples=16;shoot(f'{W}/tex/raw{n}.jpg')
        reset();corridor(0);cam((.9,.3,2.3),(-.2,7,.6),20);go(1)
        reset();mall();world((.02,.03,.07),1.2)
        for y in(-2,5,12,19):area((0,y,3.95),1.6,40,(170,190,240))
        cam((2.9,-4,3.7),(-.6,5,.4),18);go(2)
        reset();l=Lift('12');cam((.8,-.1,2.3),(-.3,-1.4,.3),16);go(3)
        import types
        reset();office();chair();[crt(p,f'static.png' if i==3 else 'off',i==3) for i,p in enumerate(((-.68,1.12,1.03),(0,1.18,1.03),(.68,1.12,1.03),(0,1.18,1.54)))]
        area((0,.85,1.3),.9,20,(130,200,255),(-1.45,0,0));area((0,-1.2,2.55),.7,45,(255,214,160));c=Char('leo',(0,.05,.02),pi);c.sit();c.pose(0,-.9,0,-.4);c.pose(1,-.9,0,-.4)
        cam((1.0,-2.6,2.5),(-.1,.2,.95),30);go(4)
    elif mode=='still':      # one mid frame per shot, small
        e=int(sys.argv[2]);only=[int(x) for x in sys.argv[3].split(',')] if len(sys.argv)>3 else None;q=[float(x) for x in (sys.argv[4].split(',') if len(sys.argv)>4 else ['.7'])]
        for i,(a,b,fps,ini,fx) in enumerate(EPS[e]()[0]):
            if only and i not in only:continue
            f=ini();lib.S.render.resolution_percentage=42
            for z in q:
                f((b-a)*z,z,a+(b-a)*z);shoot(f'{W}/st/{e}_{i:02d}_{int(z*100):02d}.jpg')
    elif mode=='render':
        e=int(sys.argv[2]);sh,end=EPS[e]();only=[int(x) for x in sys.argv[3].split(',')] if len(sys.argv)>3 else range(len(sh))
        for i in only:
            a,b,fps,ini,fx=sh[i];d=f'{W}/fr/{e}_{i:02d}';os.makedirs(d,exist_ok=True);n=max(1,round((b-a)*fps));t0=time.time();f=ini()
            for j in range(n):
                p=f'{d}/{j:04d}.jpg'
                if os.path.exists(p):continue
                f(j/fps,j/max(1,n-1),a+j/fps);shoot(p)
            print('SHOT',e,i,n,round(time.time()-t0),flush=True)
