import eps
from eps import *
import json as _j
def wt(e,i,j,T):
    """start time of word j of line i"""
    try:return T[i][0]+_j.load(open(f'{W}/words.json'))[f'{e}_{i:02d}'][j][1]
    except Exception:
        w=EP[e][i][1].split();return T[i][0]+(T[i][1]-T[i][0])*sum(len(x)+1 for x in w[:j])/sum(len(x)+1 for x in w)
def ringj(t,starts,d=.75):
    """jitter while the bell sounds"""
    return .006*math.sin(t*95) if any(a<=t<a+d for a in starts) else 0
def ep4():
    T,end=timing(4);L=lambda i:T[i][0];E=lambda i:T[i][1];out=[]
    def add(a,b,fps,f,fx=''):out.append((a,b,fps,f,fx))
    def base(front=False,warm=26,blue=10):
        reset();world((.03,.05,.07),1);office(front);chair()
        for o in list(lib.S.collection.objects):
            if o.type=='MESH' and o.data.materials and o.data.materials[0].name in('kb','mug'):o.hide_render=True
        if not front:
            crt((-.78,1.15,1.03),'off',False,rot=.3);area((-.4,.2,2.3),.6,warm*1.7,(255,206,150));area((1.2,.6,1.7),.6,blue*2.2,(120,180,255),(0,1.0,0));plane(.36,.36,(-.01,1.53,1.13),mat('n4',img='note4.png',uv=True,rough=.9),rot=(pi/2,.03,0))
        else:area((.6,.9,1.9),.7,warm,(255,214,170),(-1.0,0,-.3) if 0 else (-1.1,0,.3));area((-1.3,.4,1.5),.6,blue*2,(110,170,255),(-1.0,0,-1.0))
    def plate(c):
        for b in list(c.body.children):
            if abs(b.location[0]+.15)<.001 and b.location[2]>.3:b.hide_render=True
        box((.20,.02,.10),(-.135,-.147,.40),mat('plate',(236,232,220),.3,coat=.6),c.body,.012);[plane(.052,.066,(-.19+.055*i,-.1595,.40),mat(f'l{i}',img=f'l{i}.png',uv=True,rough=.4),c.body) for i in range(3)]
    def leo(kind='leo',y=.05,hs=True):
        c=Char(kind,(0,y,.02),pi);c.sit();c.pose(0,-1.0,0,-.5);c.pose(1,-1.0,0,-.5);h=handset(c.head,(.40,-.27,.20),(0,pi/2,0)) if hs else None
        if hs:c.pose(1,-2.35,.12,-.35)
        if hs:h.scale=(1.35,1.35,1.35)
        if kind=='leo':plate(c)
        return c,h
    def s1():
        base();r,h=phone((.0,.80,.778),.10);cable([(.0,.95,.80),(.05,1.10,.79),(.45,1.12,.785),(.62,.9,.785)],mat('hole',(20,10,12),.6))
        def f(t,k,g):
            j=ringj(t,(.05,1.25,2.45));h.location[2]=.185+abs(j)*2.5;h.rotation_euler[1]=j*5;r.location[0]=j*.5;cam((-.02+.02*k,-.12+.16*k,1.30-.04*k),(.0,.9,.87),39)
        return f
    add(0,L(1),15,s1)
    def s2():
        base();phone((-.25,.82,.778),.12);bl=mat('cord',(16,14,16),.4);cable([(-.25,.95,.80),(-.2,1.12,.79),(.1,1.10,.785),(.2,.72,.785),(.42,.68,.785),(.55,.82,.785)],bl,.009)
        box((.09,.055,.045),(.61,.85,.80),bl,None,.012,rot=(0,0,.45))
        for d in(-.013,.013):box((.05,.007,.012),(.675-d*.4,.88+d,.80),mat('badge',(240,186,50),.25,.9),None,0,rot=(0,0,.45))
        def f(t,k,g):
            z=sm(k,.15,.75);cam((-.2+.72*z,.18+.16*z,1.30-.12*z),(-.25+.86*z,.84,.80),40+8*z)
        return f
    add(L(1),L(2),10,s2)
    pick=wt(4,2,6,T)-L(2)
    def s3():
        base(True);c,h=leo();ps=[o for o in h.children];t0=[wt(4,2,j,T)-L(2) for j in(0,3,5)]
        def f(t,k,g):
            z=sm(t,pick-.1,pick+.3);[setattr(o,'hide_render',z<.5) for o in ps]
            c.pose(1,-1.0-1.35*z,.12*z,-.5+.15*z);hit=max([math.exp(-6*(t-a)) if t>=a else 0 for a in t0])
            c.face(look=(-.35*(1-z),-.75+.75*z),mouth=mouth(4,2,T,g),wide=1.05+.25*hit,brow=.12+.25*hit,raise_=.02+.04*hit);c.head.rotation_euler[0]=-.12*(1-z)-.04*hit;cam((-.18,2.1-.25*k,1.52),(-.10,-.1,1.20),34)
        return f
    add(L(2),L(3),15,s3)
    def call(li,sp,cp,tp,lens,look=(0,0),brow=.2,wide=1.1,mw=1,push=.15,rz=0,late=None):
        def s():
            base(True,20,14);c,h=leo()
            def f(t,k,g):
                a=0 if late is None else sm(k,late,late+.12)
                c.face(look=(look[0]+a*.5*math.sin(t*9),look[1]),mouth=mouth(4,li,T,g) if sp else .15+.35*a,brow=brow+.2*a,wide=(wide+.22*a) if blink(t+1)>.5 or a else .08,raise_=.03+.04*a,mw=mw);c.head.rotation_euler[2]=rz;c.head.rotation_euler[1]=.03*math.sin(t*1.3)
                p=Vector(cp);q=Vector(tp);cam(tuple(p+(q-p)*push*k),tp,lens)
            return f
        return s
    add(L(3),L(4),10,call(3,False,(-.95,1.45,1.5),(-.16,-.05,1.34),41,(-.5,0),.15,1.0))
    add(L(4),L(5),10,call(4,True,(.15,1.85,1.45),(-.13,-.1,1.28),37,(-.2,.1),.05,1))
    add(L(5),L(6),10,call(5,False,(-.12,1.45,1.42),(-.11,-.1,1.38),42,(0,0),.1,1.05,.8,.16,0,.42))
    add(L(6),L(7),10,call(6,True,(.65,1.75,1.25),(-.13,-.05,1.30),37,(-.3,0),.38,1.22))
    def s8():
        reset();world((.004,.006,.01),1);sh=Shade((0,0,-.4),0);h=handset(sh.head,(.27,-.10,.22),(0,pi/2,0));area((-.9,-.7,2.2),.4,16,(120,170,255),(.9,0,-.9));area((.9,-.8,1.4),.3,13,(255,120,90),(1.2,0,.8));bl=mat('shade')
        for j in range(4):box((.17,.028,.03),(.30,-.16,.13+.05*j),bl,sh.head,.01,rot=(0,0,.15))
        ey=[o for o in sh.head.children if o.data and o.data.materials and o.data.materials[0].name.startswith('shw')]
        def f(t,k,g):
            on=t>.35
            for o in ey:o.hide_render=not on
            sh.head.rotation_euler[1]=.35*sm(k,.45,.9);cam((.12,-1.85+.45*k,1.66),(.12,0,1.64),38)
        return f
    add(L(7),L(8),10,s8)
    m8=wt(4,8,3,T)
    def s9():
        base(True,30,10);c,h=leo(hs=False)
        ls=[o for o in c.body.children if o.data and o.data.materials and o.data.materials[0].name in('l0','l1','l2')]
        0 and [plane(.052,.066,(-.19+.055*i,-.1595,.40),mat(f'l{i}',img=f'l{i}.png',uv=True,rough=.4),c.body) for i in range(3)]
        t0=m8-L(8)-.5
        def f(t,k,g):
            for i,o in enumerate(ls):
                d=t-(t0+.32*i);o.hide_render=d>.22 or (0<d and int(t*30)%4<2)
            c.head.rotation_euler[0]=-.3;c.face(look=(-.5,-1),mouth=.3,wide=1.2,brow=.3);cam((.12,.98-.16*k,1.04),(.12,-.05,.965),42)
        return f
    add(L(8),L(9),15,s9)
    def s10():
        base(True,34,16);c,h=leo('doble',hs=False);plate(c);area((0,1.5,1.2),.5,9,(150,200,255),(-1.5,0,0))
        for e,p in c.eye:
            for o in p.children:o.hide_render=True
        def f(t,k,g):
            c.face(mouth=.01,mw=.01,wide=1);c.head.rotation_euler[1]=.30*sm(k,.45,.75);c.head.rotation_euler[0]=.05;cam((.05,2.2-.40*k,1.30),(0,-.1,1.00),36)
        return f
    add(L(9),L(10),10,s10)
    m10=wt(4,10,6,T)
    def s11():
        reset();world((.006,.008,.014),1);box((40,60,.1),(0,20,-.05),mat('vfl',(16,17,22),.12));c,h=leo('eco');c.root.location=(0,0,0);[setattr(l,'rotation_euler',(0,0,0)) for l in c.leg]
        for i in range(-3,4):
            for j in range(1,8):
                x,y=i*1.25,-j*1.5+.2
                if i==0 and j==0:continue
                box((.42,.42,.8),(x,y,.4),mat('ped',(40,40,48),.4),None,.02);phone((x,y,.8),pi+.1*i)
                if j%2 and i%2==0:pass
        for j in range(0,5):spot((0,-j*2.6+1.0,4.4),(0,-j*2.6-.6,.5),420,70,(255,220,180) if j==0 else (150,190,255),.08)
        area((.5,2.2,2.2),.8,60,(180,210,255),(-1.0,0,.1))
        def f(t,k,g):
            c.face(look=(-.2,0),mouth=mouth(4,10,T,g),wide=1.1,brow=.35,raise_=.04);cam((.55,2.1+1.5*k,1.75+.35*k),(0,-1.6,.95),34)
        return f
    add(L(10),m10,10,s11)
    def s12():
        base();r,h=phone((.0,.80,.778),.10);n=Char('nuevo',(0,.02,.02),pi);n.sit();[setattr(o,'hide_render',True) for o in n.parts]
        # only the new guard's arm reaches in
        a=empty((.55,.30,1.0));box((.15,.40,.15),(0,0,0),mat('nuevo_shirt'),a,.05);box((.15,.16,.13),(0,.26,-.01),mat('nuevo_skin'),a,.05);a.rotation_euler=(-.35,0,.62)
        st=[wt(4,10,6,T)-m10,wt(4,10,7,T)-m10+.25,1.35]
        def f(t,k,g):
            j=ringj(t,st,.4);h.location[2]=.185+abs(j)*2.5;h.rotation_euler[1]=j*5;z=sm(k,.35,.92);a.location=(.62-.27*z,.08+.35*z,1.16-.12*z);cam((-.02,-.12,1.30),(.0,.9,.87),39)
        return f
    add(m10,end,15,s12)
    return out,end
def ep5():
    T,end=timing(5);L=lambda i:T[i][0];E=lambda i:T[i][1];out=[]
    def add(a,b,fps,f,fx=''):out.append((a,b,fps,f,fx))
    def ext(full,skip=(),door=0,shelter=True,inside=26):
        reset();world((.012,.02,.05),.8);street(shelter);r,ch,ls,ds=bus(full,inside,skip,True,door)
        hl=spot((0,-.4,.8),(0,-9,.2),900,70,(255,236,200),.05);hl.parent=r
        return r,ch,ls,ds
    def drive(ds,k,d0):
        for i,d in enumerate(ds):d.location[1]=d0[i]+(-.42,.42)[i]*k;d.location[0]=-1.26-.07*(k>0)
    def s1():
        r,ch,ls,ds=ext(False);d0=[d.location[1] for d in ds]
        def f(t,k,g):
            r.location[1]=15*(1-sm(t,-1.6,2.0)) ;drive(ds,sm(t,2.0,2.6),d0);cam((-3.3+.3*k,-4.3+.5*k,1.55),(-.45,1.3,1.50),27)
        return f
    add(0,L(1),15,s1,'rain')
    def s2():
        reset();world((.012,.02,.05),.8);street();c=Char('leo',(-3.75,.35,.13),pi/2);area((-1.6,.9,2.0),.6,22,(150,195,255),(0,1.2,0))
        def f(t,k,g):
            c.face(look=(-.5*sm(t,.8,1.2)*(1-sm(t,2.2,2.5)),0),mouth=mouth(5,1,T,g),wide=blink(t+1.6)*.85,brow=.12,raise_=.01);c.head.rotation_euler[2]=-.5*sm(t,.8,1.3)*(1-sm(t,2.2,2.7));c.body.scale[2]=1+.012*math.sin(t*3);cam((-1.15-.25*k,.05,1.5),(-3.9,.30,1.24),33)
        return f
    add(L(1),L(2),10,s2,'rain')
    def s3():
        r,ch,ls,ds=ext(True,[(1,-1)],shelter=False);area((-4.6,-1.6,2.8),.8,40,(170,205,255),(.5,-.75,0));d0=[d.location[1] for d in ds];c=Char('leo',(-2.75,.35,.13),pi/2+.1)
        for q in ch.values():q.head.rotation_euler[2]=0
        def f(t,k,g):
            r.location[1]=11*(1-sm(t,-1.3,1.7));drive(ds,sm(t,1.7,2.2),d0);x=sm(t,2.2,3.2);c.root.location[0]=-2.75+.7*x;c.walk(t*7,.4*(0<x<1));c.head.rotation_euler[2]=.35*(1-k);cam((-5.1+.4*k,-2.3,1.95),(-1.1,1.9,1.5),30)
        return f
    add(L(2),L(3),15,s3,'rain')
    def inn(skip=(),full=True,mirror=False,inside=30,shel=True):
        reset();world((.012,.02,.05),.8)
        if shel:street(True)
        r,ch,ls,ds=bus(full,inside,skip);c=Char('leo',(-.72,3.45,.46),0);c.root.parent=r;c.sit();c.pose(0,-.75,0,-.3);c.pose(1,-.75,0,-.3);return r,ch,ls,ds,c
    LS=(1,-1)
    def s4():
        r,ch,ls,ds,c=inn([LS,(0,-1),(0,1)],shel=False)
        def f(t,k,g):
            c.face(look=(.9*math.sin(t*2.4),0),mouth=.2,wide=blink(t+1.9),brow=.2,raise_=.03);c.head.rotation_euler[2]=.4*math.sin(t*1.5)
            for q in ch.values():q.head.rotation_euler[1]=.0;q.body.location[2]=.5+.008*math.sin(t*14)
            ls[1].data.energy=30*(.25 if int(t*10)%17 in(6,8) else 1);cam((.02,.75+.45*k,2.22),(-.04,5,1.32),27+3*k,roll=.6*math.sin(t*2))
        return f
    add(L(3),L(4),10,s4)
    def s5():
        r,ch,ls,ds,c=inn([LS,(0,-1),(0,1)],shel=False)
        def f(t,k,g):
            z=sm(k,.25,.65);c.head.rotation_euler[2]=-.8*z;c.face(look=(-.4*z,0),mouth=mouth(5,4,T,g),wide=1.1,brow=.2+.1*z,raise_=.03);cam((-.62,1.55+.12*k,1.92),(-.78,3.4,1.76),42)
        return f
    add(L(4),L(5),10,s5)
    def refl(cp0,cp1,tp0,tp1,lens,seat=False):
        def s():
            r,ch,ls,ds,c=inn([LS,(0,-1),(0,1)],shel=False,inside=30)
            m,_,l2,_=bus(False,80,(),False);m.location[0]=-2.62
            for o in list(r.children):
                if o.type=='MESH' and o.data.materials and ((o.data.materials[0].name=='seat' and o.location[1]<2.9) or (o.data.materials[0].name=='pole' and 1.5<o.location[1]<2.9)):o.hide_render=True
            for a in l2:a.data.color=lin((150,205,235))
            hz=bpy.data.materials.new('hz');hz.use_nodes=True;nt=hz.node_tree;nt.nodes.clear();N=nt.nodes.new;o=N('ShaderNodeOutputMaterial');mx=N('ShaderNodeMixShader');a=N('ShaderNodeBsdfTransparent');b=N('ShaderNodeEmission');a.inputs[0].default_value=(.55,.75,.85,1);b.inputs[0].default_value=(.03,.08,.12,1);mx.inputs[0].default_value=.10
            nt.links.new(a.outputs[0],mx.inputs[1]);nt.links.new(b.outputs[0],mx.inputs[2]);nt.links.new(mx.outputs[0],o.inputs[0]);p=plane(9,1.3,(-1.285,4.7,1.7),hz,rot=(pi/2,0,pi/2));p.visible_shadow=False
            import random;q=random.Random(3);dm=mat('drop',(170,210,225),.05,coat=1)
            for _ in range(70):ball(q.uniform(.004,.010),(-1.27,q.uniform(1.8,5.4),q.uniform(1.2,2.3)),dm,None,(.5,1,q.uniform(1,2.2)))
            c.head.rotation_euler[2]=-.75
            def f(t,k,g):
                c.face(look=(-.8,0),mouth=.18+.4*seat*k,wide=1.1+.2*k*(1+seat),brow=.3+.1*seat,raise_=.03+.03*seat);c.body.location[2]=.5+.006*math.sin(t*14);e=sm(k,0,1);cam(mix(cp0,cp1,e),mix(tp0,tp1,e),lens)
            return f
        return s
    add(L(5),L(6),10,refl((.45,1.25,2.05),(.30,1.5,2.02),(-1.22,3.9,1.50),(-1.27,3.9,1.48),24))
    add(L(6),L(7),10,refl((-.36,1.85,2.0),(-.48,2.1,1.98),(-1.32,3.45,1.55),(-1.52,3.45,1.46),25,True))
    def s8():
        r,ch,ls,ds,c=inn([LS,(0,-1)]);area((-1.5,.4,2.2),.6,26,(220,245,232),(0,1.0,0));d0=[d.location[1] for d in ds];n=Char('nuevo',(-3.15,.35,.13),pi/2);c.show(False);n.face(wide=1)
        def f(t,k,g):
            drive(ds,sm(t,.3,1.0),d0);n.face(look=(.1,.5),wide=blink(t+1.5),mouth=.18,brow=.05,raise_=.02);cam((.15-.25*k,1.55-.15*k,1.95),(-3.2,.42,1.22),30)
        return f
    add(L(7),L(8),10,s8,'rain')
    WC=((-3.75,3.85,1.72),(-3.25,3.95,1.75),(-1.2,4.07,1.78),38)
    def s9():
        r,ch,ls,ds=ext(True,[LS,(2,-1)],shelter=False,inside=34);c=Char('leo',(-.88,4.07,.42),-pi/2);area((-2.2,4.0,2.3),.5,14,(255,220,180),(0,-1.1,0))
        for (i,x),q in ch.items():q.head.rotation_euler[2]=-1.25 if i!=0 else -.9;q.face(mouth=.1,mw=.8,wide=1.25)
        def f(t,k,g):
            b=math.sin(t*22);c.pose(0,-2.0+.22*b,.12,-.35);c.pose(1,-2.0-.22*b,-.12,-.35);c.face(look=(0,-.1),mouth=max(.7,mouth(5,8,T,g)*1.35),wide=1.25,brow=.4,raise_=.05,mw=1.25);c.head.rotation_euler[1]=.08*math.sin(t*11);cam(mix(WC[0],WC[1],k),WC[2],WC[3])
        return f
    add(L(8),L(9),15,s9,'rain')
    def s10():
        r,ch,ls,ds=ext(False,(),shelter=False,inside=34)
        def f(t,k,g):ls[1].data.energy=34*(.2 if int(t*10)%19 in(9,11) else 1);cam(mix(WC[1],(-2.95,4.0,1.76),k),WC[2],WC[3])
        return f
    add(L(9),L(10),10,s10,'rain')
    def s11():
        r,ch,ls,ds=ext(False);d0=[d.location[1] for d in ds];area((-1.5,-.6,2.2),.6,24,(220,245,232),(0,1.0,0));n=Char('nuevo',(-3.05,.2,.13),pi/2);drive(ds,1,d0)
        def f(t,k,g):
            z=sm(t,.1,.7);n.root.location[0]=-3.0-.45*z;n.walk(t*7,.3*(0<z<1));n.face(look=(.2*math.sin(t*3),.2),mouth=.2,wide=1.2,brow=.32,raise_=.05);drive(ds,1-sm(t,.45,.85),d0);r.location[1]=-9*sm(t,.8,2.5);cam((-1.75,-1.55,1.62),(-3.3,.45,1.26),30) if t<.9 else cam((-4.7,3.3,1.9),(-1.9,-1.8,1.35),27)
        return f
    add(L(10),end,15,s11,'rain')
    return out,end
def ep6():
    T,end=timing(6);L=lambda i:T[i][0];E=lambda i:T[i][1];out=[]
    def add(a,b,fps,f,fx=''):out.append((a,b,fps,f,fx))
    def base(light=1):reset();world((.01,.03,.04),1);t=pool(light);area((0,5,3.5),2.2,170,(214,246,246),sy=6).visible_glossy=False;return t
    ORB=((-1.1,3.6),(1.15,5.3),(-.7,7.3))
    def three(kinds=('sw0','sw1','sw2')):return [Char(k) for k in kinds]
    def orbit(cs,t):
        for i,c in enumerate(cs):
            a=t*.55*(1,-1,1,-1)[i]+i*2.1;cx,cy=((-.75,2.9),(.8,4.5),(-.75,6.1),(.8,7.6))[i];R=.6;s=(1,-1,1,-1)[i]
            swim(c,cx+R*math.cos(a),cy+R*math.sin(a),a+(pi if s>0 else 0),t*3.2+i)
    def s1():
        tk=base();cs=three()+[Char('leo')]
        def f(t,k,g):tk(t);orbit(cs,t+.6);cam((.35-.3*k,-2.2+1.2*k,3.35-.1*k),(0,4.6,-.3),25)
        return f
    add(0,L(1),15,s1)
    def s2():
        tk=base();plane(.46,.46,(1.0,-.2,1.62),mat('n6',img='note6.png',uv=True,rough=.9),rot=(pi/2,0,0));box((2.4,.08,3.6),(1.0,-.15,1.8),mat('deck'));area((.3,-1.4,2.3),.4,12,(255,226,180),(.9,0,-.4))
        def f(t,k,g):tk(t);cam((.95,-1.75+.35*k,1.64),(1.0,-.2,1.60),37)
        return f
    add(L(1),L(2),10,s2)
    def dark(c):
        fl=box((.07,.07,.26),(0,-.02,-.22),mat('torch',(20,20,22),.3,.5),c.arm[0][1],.02);ball(.03,(0,-.02,-.36),mat('tl',(255,240,200),emit=20),c.arm[0][1])
    def s3():
        reset();world((.02,.03,.05),1);d=mat('deck',img='deck.png',scale=.8,rough=.28);box((3,14,.1),(0,3,-.05),d);box((3,14,.1),(0,3,3.0),d);[box((.1,14,3),(x*1.45,3,1.5),d) for x in(-1,1)];box((3,.1,3),(0,7,1.5),d)
        sg=plane(1.2,.49,(0,1.1,2.28),mat('cer',img='cerrada.png',uv=True,rough=.7));[box((.012,.012,.6),(x,1.1,2.75),mat('steel',(150,152,156),.32,.85)) for x in(-.5,.5)]
        c=Char('leo',(0,2.6,0),0);dark(c);area((0,-1.0,2.7),.6,34,(255,220,170),(.5,0,0));area((0,5.5,1.2),.9,46,(90,230,245),(-1.4,0,0));sp=spot((-.3,1.6,1.0),(-.2,-3,.4),260,50,(255,240,205))
        def f(t,k,g):
            y=3.0-1.7*k;c.root.location[1]=y;c.walk(t*6,.4);c.pose(0,-.95,.05,-.5);c.face(look=(.6*math.sin(t*1.7),.2),mouth=mouth(6,2,T,g),wide=blink(t),brow=.12,raise_=.02);sg.rotation_euler[0]=pi/2+.04*math.sin(t*2);sp.location[1]=y-.9;cam((.1,-2.2,1.45),(0,1.6,1.50),29)
        return f
    add(L(2),L(3),15,s3)
    def s4():
        tk=base();cs=three();c=Char('leo',(-.32,-.45,0),pi);dark(c);c.pose(0,-.5,.05,-.4)
        def f(t,k,g):tk(t);orbit(cs,t+3);c.head.rotation_euler[2]=.25*math.sin(t*1.8);cam((.45,-3.1+.35*k,2.35),(0,3.4,.25),27)
        return f
    add(L(3),L(4),15,s4)
    w4=[wt(6,4,j,T)-L(4) for j in range(3)]
    def s5():
        tk=base();cs=three()
        def f(t,k,g):
            tk(t);orbit(cs,t+5);i=2 if t>=w4[2]-.05 else 1 if t>=w4[1]-.05 else 0;p=cs[i].root.location;h=cs[i].root.rotation_euler[2];cam((p[0]*.6,p[1]-.75,2.35-.15*k),(p[0]+.75*math.sin(h),p[1]-.75*math.cos(h),-.2),30)
        return f
    add(L(4),L(5),15,s5)
    def cu(li,**q):
        def s():
            tk=base();c=Char('leo',(0,.45,0),pi);area((0,1.7,.25),1.0,30,(90,232,245),(2.3,0,0));area((.9,1.2,2.2),.5,9,(255,214,170),(-.8,0,.6))
            def f(t,k,g):tk(t);c.face(look=(.9*math.sin(t*4.5),-.5),mouth=mouth(6,li,T,g),wide=1.1,brow=.1+.3*k,raise_=.03);c.head.rotation_euler[2]=.16*math.sin(t*4.5);c.head.rotation_euler[0]=-.08;cam((.1,2.35-.25*k,1.18),(0,.45,1.28),38)
            return f
        return s
    add(L(5),L(6),10,cu(5))
    def s7():
        tk=base();wm=mat('wet',(40,62,66),.03,coat=1)
        def foot(x,y,s,a):
            r=empty((x,y,.004));r.rotation_euler[2]=a
            r.scale=(1.9,1.9,1);ball(.05,(0,-.035,0),wm,r,(1,1.25,.06));ball(.040,(.004*s,.045,0),wm,r,(.8,1.7,.06));ball(.036,(0,.10,0),wm,r,(1,1.1,.06))
            for j in range(5):ball(.0125+.004*((j==0) if s>0 else (j==4)),((-.046+.023*j),-.122-.012*math.sin(j*pi/4),0),wm,r,(1,1.2,.15))
        for i in range(7):foot(-1.2+.21*i+(-1)**i*.13,.50-.40*i,(-1)**i,.50)
        for x,y,r in((-1.4,.75,.16),(-1.15,.55,.09),(-1.6,.6,.07)):ball(r,(x,y,.003),wm,None,(1,.8,.03))
        area((-.6,-.6,2.6),.7,30,(255,230,190));area((-1.4,1.0,.5),.6,16,(90,232,245),(-1.2,0,0))
        def f(t,k,g):
            tk(t);z=sm(k,.30,.9);cam((-.9+.95*z,-1.5-1.5*z,1.75-.1*z),(-.85+.95*z,.35-1.85*z,0),31)
        return f
    add(L(6),L(7),10,s7)
    def heads(cs,t,look=True):
        for i,c in enumerate(cs):
            x,y=((-.72,3.5),(.74,3.8),(.0,5.2),(.0,2.6))[i];c.root.rotation_euler=(0,0,0);c.root.location=(x,y,-1.33+.02*math.sin(t*2+i));c.pose(0,0);c.pose(1,0)
    def s8():
        tk=base();cs=three();area((0,.3,1.6),1.0,40,(150,235,245),(1.1,0,0)).visible_glossy=False;m=wt(6,7,5,T)-L(7)
        for c in cs:c.head.rotation_euler[0]=0
        def f(t,k,g):
            tk(t);heads(cs,t)
            for i,c in enumerate(cs):c.head.rotation_euler[2]=pi*(1-sm(t,m-.1+.07*i,m+.25+.07*i));c.face(look=(0,.35),mouth=.1,mw=.8,wide=1.3)
            cam((0,-.35+.5*k,.95),(0,3.9,-.02),27+4*k)
        return f
    add(L(7),L(8),10,s8)
    b8=E(8)+.35
    def s9():
        tk=base();c=Char('leo',(-.24,.3,0),pi);v=Char('viejo',(.42,-1.3,0),pi,scale=1.12);area((0,1.9,.3),1.0,30,(90,232,245),(2.2,0,0));lv=area((.5,.6,2.7),.5,0,(130,220,240),(-.7,0,0))
        def f(t,k,g):
            tk(t);z=sm(k,.35,.95);v.root.location[1]=-1.9+1.55*z;v.root.location[0]=.52;v.head.rotation_euler[1]=.28*z;v.face(mouth=.12+1.2*sm(k,.8,1),wide=1.3,mw=.9);v.pose(0,-1.45*z,.1);v.pose(1,-1.45*z,-.1);lv.data.energy=40*z
            c.face(look=(-.9*sm(k,.45,.6),0),mouth=mouth(6,8,T,g),wide=1.05+.25*k,brow=.4,raise_=.05,mw=.8);cam((-.10,2.5-.2*k,1.35),(.03,0,1.34),31)
        return f
    add(L(8),b8,15,s9)
    def s10():
        reset();world((.01,.09,.12),1.2);bm=mat('bub',(210,250,255),.05,coat=1);c=Char('leo',(0,0,0),0)
        plane(60,60,(0,0,2.6),mat('surf',img='pceil.png',scale=.2,emit=2.4),rot=(pi,0,0));area((0,0,2.4),2.5,150,(120,240,255));area((-1.2,-2,-.4),.8,22,(60,190,220),(1.8,0,-.4))
        import random;q=random.Random(2);bs=[(ball(q.uniform(.012,.05),(0,0,0),bm),q.uniform(-.7,.7),q.uniform(-.6,.3),q.uniform(-1.6,1.4),q.uniform(1.2,2.4)) for _ in range(55)]
        def f(t,k,g):
            c.root.location=(0,0,1.0-1.35*k);c.root.rotation_euler=(.5+.25*k,.12*math.sin(t*2),.2);c.pose(0,-2.6+.5*math.sin(t*6),.45);c.pose(1,-2.6-.5*math.sin(t*6),-.45);c.leg[0].rotation_euler[0]=.5*math.sin(t*7);c.leg[1].rotation_euler[0]=-.5*math.sin(t*7);c.face(look=(0,.8),mouth=1.4,wide=1.3,brow=.4,raise_=.05)
            for b,x,y,z,v in bs:b.location=(x+.04*math.sin(t*5+z*9),y,((z+v*t+1.6)%4)-1.5)
            cam((.12,-2.3,-1.75),(0,0,1.15-.85*k),30)
        return f
    add(b8,L(9),15,s10,'under')
    def s11():
        tk=base();c=Char('nuevo',(0,.45,0),pi);dark(c);c.pose(0,-.8,.05,-.5);area((0,1.8,.25),1.0,26,(90,232,245),(2.3,0,0));area((.9,1.4,2.3),.5,9,(255,214,170),(-.8,0,.6))
        def f(t,k,g):tk(t);c.face(look=(.9*math.sin(t*2.6),-.6),mouth=.15+.25*max(0,math.sin(t*9)),wide=blink(t+.8),brow=.05,raise_=.02);c.head.rotation_euler[2]=.2*math.sin(t*2.6);cam((.35,3.1-.3*k,.62),(0,.45,1.02),33)
        return f
    add(L(9),L(10),10,s11)
    def s12():
        tk=base();cs=three()+[Char('leo')];area((0,.3,1.6),1.0,40,(150,235,245),(1.1,0,0)).visible_glossy=False
        def f(t,k,g):
            tk(t);heads(cs,t)
            for c in cs[:3]:c.face(look=(0,.35),mouth=.1,mw=.8,wide=1.2)
            cs[3].face(look=(0,.5),mouth=.25,wide=1.25,brow=.4,raise_=.05,mw=.8);z=sm(k,.1,1);cam((0,-.7+1.1*z,1.75-.55*z),(0,3.7-.6*z,-.05-.16*z),29+3*z)
        return f
    add(L(10),end,15,s12)
    return out,end
