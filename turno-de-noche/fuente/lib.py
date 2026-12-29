import bpy, math, os
from mathutils import Vector
W=os.path.dirname(os.path.abspath(__file__))
S=None
def reset(res=(720,1280),spp=3):
    global S
    bpy.ops.wm.read_factory_settings(use_empty=True)
    MATS.clear()
    S=bpy.context.scene;r=S.render;c=S.cycles
    r.engine='CYCLES';r.use_persistent_data=True;r.resolution_x,r.resolution_y=res
    c.samples=spp;c.use_denoising=True;c.denoising_quality='BALANCED';c.denoising_prefilter='FAST'
    c.max_bounces=2;c.diffuse_bounces=1;c.glossy_bounces=1;c.transmission_bounces=2;c.sample_clamp_indirect=3
    c.caustics_reflective=False;c.caustics_refractive=False;c.use_animated_seed=False;c.use_adaptive_sampling=False
    r.image_settings.file_format='JPEG';r.image_settings.quality=95
    S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast'
    w=bpy.data.worlds.new('w');S.world=w;world((.01,.012,.02),1)
    cam=bpy.data.cameras.new('c');co=bpy.data.objects.new('cam',cam);S.collection.objects.link(co);S.camera=co
    cam.sensor_fit='VERTICAL';cam.sensor_height=36
    return S
MATS={}
def world(c,s):
    w=S.world;w.use_nodes=True
    b=w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground')
    o=next((n for n in w.node_tree.nodes if n.type=='OUTPUT_WORLD'),None) or w.node_tree.nodes.new('ShaderNodeOutputWorld')
    w.node_tree.links.new(b.outputs[0],o.inputs[0])
    b.inputs[0].default_value=(*c,1);b.inputs[1].default_value=s
def lin(c):
    return tuple((x/255/12.92 if x/255<=.04045 else ((x/255+.055)/1.055)**2.4) for x in c)
def mat(name,col=(200,200,200),rough=.5,metal=0,emit=0,img=None,scale=1,uv=False,coat=0):
    if name in MATS:return MATS[name]
    m=bpy.data.materials.new(name);m.use_nodes=True;nt=m.node_tree;nt.nodes.clear()
    out=nt.nodes.new('ShaderNodeOutputMaterial');src=None
    if img:
        t=nt.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(f'{W}/tex/{img}',check_existing=True)
        tc=nt.nodes.new('ShaderNodeTexCoord')
        if uv: nt.links.new(tc.outputs['UV'],t.inputs[0])
        else:
            mp=nt.nodes.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(scale,)*3
            g=nt.nodes.new('ShaderNodeNewGeometry')
            nt.links.new(g.outputs['Position'],mp.inputs[0]);nt.links.new(mp.outputs[0],t.inputs[0]);t.projection='BOX';t.projection_blend=.02
        src=t.outputs[0]
    if emit:
        b=nt.nodes.new('ShaderNodeEmission');b.inputs[1].default_value=emit
        if src: nt.links.new(src,b.inputs[0])
        else: b.inputs[0].default_value=(*lin(col),1)
    else:
        b=nt.nodes.new('ShaderNodeBsdfPrincipled')
        if src: nt.links.new(src,b.inputs['Base Color'])
        else: b.inputs['Base Color'].default_value=(*lin(col),1)
        b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal;b.inputs['Coat Weight'].default_value=coat
    nt.links.new(b.outputs[0],out.inputs[0]);MATS[name]=m;return m
def box(size,loc,m,par=None,bev=0,name='b',rot=(0,0,0)):
    x,y,z=[s/2 for s in size]
    v=[(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)]
    f=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
    me=bpy.data.meshes.new(name);me.from_pydata(v,[],f);me.materials.append(m)
    o=bpy.data.objects.new(name,me);S.collection.objects.link(o);o.location=loc;o.rotation_euler=rot
    if par:o.parent=par
    if bev:
        b=o.modifiers.new('b','BEVEL');b.width=bev;b.segments=4
        for p in me.polygons:p.use_smooth=True
        wn=o.modifiers.new('n','WEIGHTED_NORMAL')
    return o
def plane(w,h,loc,m,par=None,rot=(math.pi/2,0,0)):
    """vertical plane facing -Y by default, with UVs"""
    me=bpy.data.meshes.new('p');me.from_pydata([(-w/2,-h/2,0),(w/2,-h/2,0),(w/2,h/2,0),(-w/2,h/2,0)],[],[(0,1,2,3)])
    u=me.uv_layers.new()
    for i,c in enumerate([(0,0),(1,0),(1,1),(0,1)]):u.data[i].uv=c
    me.materials.append(m);o=bpy.data.objects.new('p',me);S.collection.objects.link(o);o.location=loc;o.rotation_euler=rot
    if par:o.parent=par
    return o
def ball(r,loc,m,par=None,scale=(1,1,1)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=16,radius=r,location=loc);o=bpy.context.object
    o.data.materials.append(m);o.scale=scale
    for p in o.data.polygons:p.use_smooth=True
    if par:o.parent=par
    return o
def empty(loc=(0,0,0),par=None):
    o=bpy.data.objects.new('e',None);S.collection.objects.link(o);o.location=loc
    if par:o.parent=par
    return o
def area(loc,size,energy,col=(255,255,255),rot=(0,0,0),sy=None,vis=False):
    l=bpy.data.lights.new('l','AREA');l.size=size;l.energy=energy;l.color=lin(col)
    if sy:l.shape='RECTANGLE';l.size_y=sy
    o=bpy.data.objects.new('l',l);S.collection.objects.link(o);o.location=loc;o.rotation_euler=rot;o.visible_camera=vis;return o
def spot(loc,to,energy,ang=60,col=(255,255,255),soft=.05):
    l=bpy.data.lights.new('s','SPOT');l.energy=energy;l.color=lin(col);l.spot_size=math.radians(ang);l.shadow_soft_size=soft;l.spot_blend=.5
    o=bpy.data.objects.new('s',l);S.collection.objects.link(o);aim(o,loc,to);return o
def aim(o,loc,to):
    o.location=loc;d=Vector(to)-Vector(loc);o.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
def cam(loc,to,lens=35,roll=0,dof=None,f=2.0):
    c=S.camera;aim(c,loc,to);c.data.lens=lens
    if roll:c.rotation_euler.rotate_axis('Z',math.radians(roll))
    c.data.dof.use_dof=dof is not None
    if dof:c.data.dof.focus_distance=dof;c.data.dof.aperture_fstop=f
UNI=('leo','eco','nuevo','viejo','doble');PALE=('eco','viejo')
class Char:
    """block toy person, faces -Y, feet at z=0, about 1.62 tall"""
    def __init__(s,kind='leo',loc=(0,0,0),rot=0,shadow=True,scale=1):
        s.n0=len(S.collection.objects);before=set(S.collection.objects)
        P=dict(leo=dict(skin=(238,176,128),shirt=(36,58,112),pant=(24,28,44),hair=(52,30,20),shoe=(22,20,22)),
               eco=dict(skin=(150,158,150),shirt=(52,62,84),pant=(30,32,40),hair=(40,36,34),shoe=(22,20,22)),
               nuevo=dict(skin=(146,92,62),shirt=(36,58,112),pant=(24,28,44),hair=(18,14,14),shoe=(22,20,22)),
               nino=dict(skin=(246,196,158),shirt=(250,204,70),pant=(52,104,178),hair=(170,82,34),shoe=(214,60,50)),
               viejo=dict(skin=(120,150,158),shirt=(40,54,74),pant=(22,28,36),hair=(196,200,196),shoe=(18,20,22)),
               doble=dict(skin=(6,5,8),shirt=(36,58,112),pant=(24,28,44),hair=(5,4,7),shoe=(22,20,22)),
               civ0=dict(skin=(206,176,156),shirt=(128,60,56),pant=(48,44,52),hair=(40,28,24),shoe=(30,24,22)),
               civ1=dict(skin=(168,122,94),shirt=(74,104,84),pant=(40,44,60),hair=(20,16,16),shoe=(30,24,22)),
               civ2=dict(skin=(216,190,172),shirt=(168,140,84),pant=(58,48,44),hair=(150,146,140),shoe=(30,24,22)),
               civ3=dict(skin=(190,150,124),shirt=(92,80,124),pant=(36,34,44),hair=(96,52,28),shoe=(30,24,22)),
               sw0=dict(skin=(166,178,172),shirt=(166,178,172),pant=(150,40,44),hair=(34,28,28),shoe=(166,178,172)),
               sw1=dict(skin=(150,166,164),shirt=(150,166,164),pant=(36,70,110),hair=(84,60,40),shoe=(150,166,164)),
               sw2=dict(skin=(176,184,174),shirt=(176,184,174),pant=(190,150,50),hair=(20,20,24),shoe=(176,184,174)))[kind]
        k=kind
        M=lambda n,r=.45,c=.25:mat(f'{k}_{n}',P[n],r,coat=c)
        s.root=empty(loc);s.root.rotation_euler[2]=rot;s.root.scale=(scale,)*3
        s.body=empty((0,0,.5),s.root)
        box((.50,.28,.52),(0,0,.27),M('shirt'),s.body,.07)
        box((.505,.285,.07),(0,0,.03),mat('belt',(18,16,18),.35),s.body,.02)
        if k in UNI:
            box((.09,.02,.30),(0,-.148,.32),mat('tie',(22,22,30),.4),s.body,.01)
            box((.10,.025,.11),(-.15,-.145,.40),mat('badge',(240,186,50),.25,.9),s.body,.02)
            box((.07,.01,.03),(.0,-.148,.03),mat('badge'),s.body,.005)
            for x in(-.19,.19):box((.13,.24,.03),(x,0,.535),mat('badge'),s.body,.012)
        elif k=='nino':
            box((.30,.02,.24),(0,-.146,.2),M('pant'),s.body,.02)
            for x in(-.12,.12):box((.06,.30,.34),(x,0,.38),M('pant'),s.body,.015)
        s.arm=[];s.leg=[]
        for x in(-1,1):
            a=empty((x*.33,0,.48),s.body);box((.16,.18,.36),(0,0,-.15),M('shirt'),a,.055)
            fo=empty((0,0,-.30),a);box((.145,.165,.16),(0,0,-.07),M('shirt' if k!='nino' else 'skin'),fo,.05);box((.15,.17,.13),(0,0,-.19),M('skin'),fo,.055)
            a.rotation_euler[1]=-x*.07;s.arm.append((a,fo))
            l=empty((x*.125,0,.52),s.root);box((.21,.24,.46),(0,0,-.22),M('pant'),l,.05);box((.225,.31,.12),(0,-.035,-.46),M('shoe',.25,.6),l,.05);s.leg.append(l)
        s.head=empty((0,0,.56),s.body);h=s.head
        box((.62,.54,.54),(0,0,.27),M('skin'),h,.13)
        for x in(-.32,.32):box((.06,.12,.13),(x,.02,.25),M('skin'),h,.028)
        box((.05,.05,.07),(0,-.285,.20),M('skin'),h,.022)
        if k not in UNI:
            box((.66,.56,.20),(0,.03,.50),M('hair',.7,0),h,.08)
            for i in range(4):box((.15,.08,.13),(-.22+.145*i,-.255,.45-.02*(i%2)),M('hair',.7,0),h,.035,rot=(0,.15*(i-1.5),0))
            box((.65,.20,.34),(0,.20,.36),M('hair',.7,0),h,.07)
        else:
            box((.65,.34,.30),(0,.14,.34),M('hair',.7,0),h,.08)
            cp=mat(f'cap{k}',(30,46,92) if k not in PALE else (44,50,66),.5,coat=.2)
            box((.68,.60,.17),(0,.01,.56),cp,h,.07);box((.74,.68,.09),(0,.0,.65),cp,h,.04)
            box((.685,.605,.05),(0,.01,.495),mat('belt'),h,.02)
            box((.56,.22,.035),(0,-.36,.475),mat('visor',(12,12,16),.12,coat=1),h,.015,rot=(.22,0,0))
            box((.11,.03,.10),(0,-.295,.57),mat('badge'),h,.02)
        s.eye=[];wh=mat('eyew',(250,250,246),.15,coat=1) if k!='doble' else mat('shw',(255,250,235),emit=5);bl=mat('eyeb',(12,8,10),.08,coat=1);gl=mat('gl',(255,255,255),emit=2.2)
        for x in(-.135,.135):
            e=empty((x,-.268,.29),h);ball(.085,(0,0,0),wh,e,(.92,.28,1.12))
            p=empty((0,-.017,0),e);r=.026 if k in PALE else .052 if k in UNI or k=='nino' else .034
            ball(r,(0,0,0),bl,p,(1,.28,1.15));ball(.014,(-.017,-.016,.024),gl,p,(1,.4,1));s.eye.append((e,p))
        if k in PALE:
            for x in(-.135,.135):ball(.112,(x,-.262,.28),mat('ecod',(74,66,82),.8),h,(1,.12,1.15))
        s.brow=[box((.15,.03,.034),(x,-.288,.415),M('hair',.7,0),h,.012) for x in(-.135,.135)]
        s.mouth=box((.15,.03,.10),(0,-.264,.10),mat('mth',(58,12,20),.5),h,.014);s.mouth.scale[2]=.18
        s.parts=[o for o in S.collection.objects if o not in before]
        s.shadow(shadow)
    def shadow(s,on):
        for o in s.parts:o.visible_shadow=on
    def show(s,on):
        for o in s.parts:o.hide_render=not on
    def face(s,look=(0,0),brow=0,mouth=.18,wide=1,mw=1,raise_=0):
        for i,(e,p) in enumerate(s.eye):
            p.location[0]=look[0]*.03;p.location[2]=look[1]*.035;e.scale=(1,1,max(.06,wide))
            b=s.brow[i];b.rotation_euler[1]=(-1 if i==0 else 1)*brow;b.location[2]=.415+raise_
        s.mouth.scale=(mw,1,mouth)
    def walk(s,ph,amp=.5):
        for i,l in enumerate(s.leg):l.rotation_euler[0]=math.sin(ph+i*math.pi)*amp
        for i,(a,f) in enumerate(s.arm):a.rotation_euler[0]=-math.sin(ph+i*math.pi)*amp*.8;f.rotation_euler[0]=-.25
        s.body.location[2]=.5+abs(math.cos(ph))*.035
    def sit(s):
        for l in s.leg:l.rotation_euler[0]=-1.5
    def pose(s,i,x,y=None,f=0):
        a,fo=s.arm[i];a.rotation_euler[0]=x
        if y is not None:a.rotation_euler[1]=y
        fo.rotation_euler[0]=f
class Shade:
    """the thing: tall, too-long arms, two white eyes"""
    def __init__(s,loc,rot=0):
        before=set(S.collection.objects);m=mat('shade',(5,4,7),.55);s.root=empty(loc);s.root.rotation_euler[2]=rot;r=s.root
        for x in(-.11,.11):box((.13,.14,1.1),(x,0,.55),m,r,.05)
        box((.42,.22,.75),(0,0,1.4),m,r,.09);s.head=empty((0,0,1.83),r);box((.40,.36,.50),(0,-.03,.2),m,s.head,.12)
        for x in(-1,1):
            box((.10,.11,1.25),(x*.30,-.02,1.12),m,r,.045,rot=(0,-x*.05,0))
            for k in(-1,0,1):box((.024,.03,.28),(x*.33+k*.035,-.03,.40),m,r,.01,rot=(0,k*.12,0))
        w=mat('shw',(255,250,235),emit=5)
        for x in(-.085,.085):ball(.026,(x,-.21,.25),w,s.head,(1,.4,1))
        s.parts=[o for o in S.collection.objects if o not in before]
    def show(s,on):
        for o in s.parts:o.hide_render=not on

# ---------- sets ----------
def corridor(y0=0,L=22,w=2.3,h=2.45,side=True):
    wl=mat('wall',img='wall.png',scale=.8,rough=.85);cp=mat('carpet',img='carpet.png',scale=1,rough=.95);ce=mat('ceil',img='ceil.png',scale=.8,rough=.9)
    tr=mat('trim',(120,92,44),.6)
    y=y0+L/2
    box((w+.4,L,.1),(0,y,-.05),cp);box((w+.4,L,.1),(0,y,h+.05),ce)
    gaps=[6.5,13]
    for x in(-1,1):
        ys=[0]+[g for g in gaps for g in((g-.65,g+.65) if (x>0)==(g<10) else ())]+[L]
        for a,b in zip(ys[::2],ys[1::2]):
            box((.1,b-a,h),(x*(w/2+.05),y0+(a+b)/2,h/2),wl);box((.03,b-a,.12),(x*(w/2-.01),y0+(a+b)/2,.06),tr)
        for g in gaps:
            if (x>0)==(g<10):
                box((3,.1,h),(x*(w/2+1.5),y0+g+.7,h/2),wl);box((3,.1,h),(x*(w/2+1.5),y0+g-.7,h/2),wl)
                box((3,1.4,.1),(x*(w/2+1.5),y0+g,-.05),cp);box((3,1.4,.1),(x*(w/2+1.5),y0+g,h+.05),ce);box((.1,1.5,h),(x*(w/2+3),y0+g,h/2),wl)
    box((w+.4,.1,h),(0,y0+L,h/2),wl)
    lamps=[]
    for i,yy in enumerate(range(2,L,4)):
        dead=i==3
        m=mat('tube_dead' if dead else 'tube',(255,240,190),emit=.25 if dead else 6)
        box((.62,1.15,.03),(0,y0+yy,h-.012),m)
        if not dead:lamps.append(area((0,y0+yy,h-.04),.6,34,(255,232,170),sy=1.1))
    return lamps
class Lift:
    """cabin, opening towards +Y at y=0; inside is y -1.8..0"""
    def __init__(s,num='13',light=26):
        st=mat('steel',(150,152,156),.32,.85);dk=mat('steel2',(92,96,104),.38,.8);fl=mat('lfl',(44,40,42),.5);wd=mat('wood',(98,52,32),.35,coat=.4)
        box((1.9,1.9,.08),(0,-.95,-.04),fl);box((1.9,1.9,.08),(0,-.95,2.44),dk)
        for x in(-1,1):
            box((.08,1.9,2.4),(x*.95,-.95,1.2),st)
            for k in range(2):box((.03,.78,1.0),(x*.90,-1.38+k*.86,.62),wd,bev=.01)
            box((.05,1.7,.05),(x*.86,-.95,1.17),st,bev=.02)
            box((.42,.1,2.4),(x*.76,0,1.2),dk)
        box((1.9,.08,2.4),(0,-1.86,1.2),st);box((1.5,.03,1.0),(0,-1.80,.62),wd,bev=.01);box((1.6,.05,.05),(0,-1.76,1.17),st,bev=.02)
        box((1.2,.1,.34),(0,0,2.23),dk)
        s.disp=plane(.42,.26,(0,-.056,2.23),mat('disp'+num,img=f'd{num}.png',emit=3,uv=True))
        s.disp2=plane(.42,.26,(0,.056,2.23),mat('disp'+num),rot=(math.pi/2,0,math.pi))
        s.door=[box((.56,.05,2.06),(x*.28,.02,1.03),st,bev=.008) for x in(-1,1)]
        m=mat('ltube',(235,245,255),emit=5);box((.9,.9,.02),(0,-.95,2.395),m)
        s.light=area((0,-.95,2.37),.85,light,(220,236,255))
        s.open(0)
    def open(s,k):
        for d,x in zip(s.door,(-1,1)):d.location[0]=x*(.28+.53*k)
def crt(loc,img,on=True,rot=0,emit=1.6):
    r=empty(loc);r.rotation_euler[2]=rot;c=mat('crt',(58,56,54),.45);
    box((.62,.42,.50),(0,.16,0),c,r,.04);box((.40,.34,.36),(0,.45,0),c,r,.05)
    box((.53,.02,.41),(0,-.055,.02),mat('crtb',(12,12,14),.2,coat=1),r,.02)
    s=plane(.47,.35,(0,-.069,.02),mat('scr_'+img if on else 'off',(6,8,10),.08,emit=emit if on else 0,img=img if on else None,uv=True,coat=1),r)
    return r,s
def office(front=False):
    wl=mat('owl',(92,104,106),.9);fl=mat('ofl',(62,54,50),.6)
    box((3.8,4.6,.1),(0,-.7,-.05),fl);box((3.8,4.6,.1),(0,-.7,2.65),wl)
    for x in(-1,1):box((.1,4.6,2.6),(x*1.9,-.7,1.3),wl)
    if not front:box((3.8,.1,2.6),(0,1.6,1.3),wl)
    box((3.8,.1,2.6),(0,-3,1.3),wl)
    for x in(-1,1):box((.03,4.6,.9),(x*1.84,-.7,.45),mat('wains',(48,62,66),.6))
    box((3.7,.03,.9),(0,-2.94,.45),mat('wains'))
    d=box((.95,.06,2.05),(-.85,-2.93,1.03),mat('door',(120,48,38),.5,coat=.3),bev=.02);ball(.045,(-.5,-2.87,1.0),mat('badge',(240,186,50),.25,.9))
    box((.35,.02,.5),(-.85,-2.89,1.6),mat('dwin',(6,8,12),.05,coat=1))
    for k in range(3):box((.5,.45,1.35),(1.55-.0,-2.6+k*.5,.68),mat('locker',(70,92,98),.4,.4),bev=.02)
    box((.6,.03,.8),(.35,-2.93,1.6),mat('cork',(150,104,62),.9));
    for x,y,c in((.2,1.75,(240,236,220)),(.42,1.55,(250,220,110)),(.25,1.4,(236,160,150))):box((.16,.01,.2),(x,-2.91,y),mat(f'pp{y}',c,.9))
    if front:return
    box((2.4,1.0,.07),(0,.975,.74),mat('desk',(104,64,38),.35,coat=.4),bev=.015)
    for x in(-1.1,1.1):box((.08,.7,.74),(x,1.1,.37),mat('desk'))
    box((.6,.22,.03),(0,.86,.79),mat('kb',(196,188,170),.6),bev=.01)
    m=mat('mug',(220,70,56),.2,coat=1);box((.10,.10,.13),(-.75,.88,.84),m,bev=.04)
def chair(loc=(0,.1,0)):
    r=empty(loc);k=mat('chair',(28,26,30),.6);box((.6,.56,.10),(0,0,.44),k,r,.04);box((.56,.09,.42),(0,-.27,.78),k,r,.04);box((.07,.07,.4),(0,0,.2),k,r);box((.6,.08,.05),(0,0,.04),k,r);box((.08,.6,.05),(0,0,.04),k,r);return r
def mall(L=28,w=7):
    fl=mat('tile',img='tile.png',scale=.55,rough=.24);wl=mat('mwl',(120,112,118),.8);ce=mat('mce',(44,44,58),.9);sh=mat('shut',(116,120,132),.4,.7);fr=mat('fr',(38,36,46),.5)
    box((w+.4,L,.1),(0,L/2-6,-.05),fl);box((w+.4,L,.1),(0,L/2-6,4.05),ce);box((w,.1,4),(0,L-6,2),wl);box((w,.1,4),(0,-6,2),wl)
    for x in(-1,1):
        box((.2,L,1.3),(x*(w/2+.1),L/2-6,3.35),wl);box((.2,L,.25),(x*(w/2+.1),L/2-6,.12),wl)
        for k in range(7):
            y=-4+k*4;box((.3,.45,4),(x*w/2,y,2),fr,bev=.03);
            for j in range(22):box((.06,3.6,.105),(x*(w/2+.06),y+2,.2+j*.118),sh,rot=(0,x*.35,0))
            i=(k+(x>0)*2)%4;o=plane(2.2,.55,(x*(w/2-.03),y+2,3.1),mat(f's{i}',img=f's{i}.png',emit=2.2,uv=True),rot=(math.pi/2,0,-x*math.pi/2))
    for y in(1.5,8.5,14):
        box((.55,.55,.5),(-2.3,y,.25),mat('pot',(214,206,196),.5),bev=.04)
        for a in range(6):box((.07,.03,.9),(-2.3+.1*math.cos(a),y+.1*math.sin(a),.85),mat('leaf',(30,92,58),.6),bev=.01,rot=(.35*math.cos(a*1.05),.35*math.sin(a*1.05),a))
        box((.5,1.7,.09),(2.35,y,.45),mat('desk',(104,64,38),.35,coat=.4),bev=.02);
        for d in(-.6,.6):box((.4,.08,.42),(2.35,y+d,.21),fr)
def balloon(par_loc):
    r=empty(par_loc);b=ball(.23,(0,0,1.05),mat('ball',(236,24,36),.12,coat=1),r,(1,1,1.18));box((.05,.05,.05),(0,0,.77),mat('ball'),r,.01);s=box((.007,.007,.8),(0,0,.38),mat('str',(240,236,230),.6),r);return r

# ---------- season 2 sets ----------
def cable(pts,m,r=.008):
    cu=bpy.data.curves.new('c','CURVE');cu.dimensions='3D';cu.bevel_depth=r;sp=cu.splines.new('NURBS');sp.points.add(len(pts)-1);sp.use_endpoint_u=True
    for p,q in zip(sp.points,pts):p.co=(*q,1)
    cu.materials.append(m);o=bpy.data.objects.new('c',cu);S.collection.objects.link(o);return o
def handset(par=None,loc=(0,0,0),rot=(0,0,0)):
    """bar along X, mouth/ear cups towards -Z"""
    m=mat('red',(200,20,26),.16,coat=1);r=empty(loc,par);r.rotation_euler=rot
    box((.30,.05,.045),(0,0,.03),m,r,.02)
    for x in(-.125,.125):box((.085,.085,.07),(x,0,0),m,r,.025);box((.055,.055,.01),(x,0,-.036),mat('hole',(20,10,12),.6),r,.004)
    r['p']=1;return r
def phone(loc,rot=0,hs=True):
    m=mat('red',(200,20,26),.16,coat=1);r=empty(loc);r.rotation_euler[2]=rot
    box((.28,.25,.07),(0,0,.035),m,r,.025);box((.24,.17,.07),(0,.02,.09),m,r,.03)
    for x in(-.075,.075):box((.03,.07,.05),(x,.05,.135),m,r,.01)
    d=ball(.075,(0,-.075,.105),mat('dial',(236,230,214),.3,coat=.6),r,(1,1,.22));d.rotation_euler[0]=.55
    for a in range(10):
        t=.5+a*.52;ball(.011,(.052*math.cos(t),-.083+.052*math.sin(t)*.85,.117+.052*math.sin(t)*.5),mat('hole',(20,10,12),.6),r)
    h=handset(r,(0,.05,.185)) if hs else None
    return r,h
def bus(full=False,inside=26,skip=(),driver=True,door=0,haze=False,x0=0):
    r=empty((0,0,0));bd=mat('busb',(26,92,96),.25,coat=1);cr=mat('busc',(214,204,180),.3,coat=.6);dk=mat('busd',(26,28,32),.5);fl=mat('busf',(58,60,66),.6);sv=mat('steel',(150,152,156),.32,.85);se=mat('seat',(40,66,128),.7);iw=mat('busi',(176,180,170),.6)
    L=9.4;P=[]
    B=lambda *a,**k:box(a[0],a[1],a[2],r,*a[3:],**k)
    B((2.5,L,.12),(0,L/2,.42),fl);B((2.54,L,.14),(0,L/2,2.78),cr,.05);B((2.4,L,.02),(0,L/2,2.69),iw);B((2.54,L,.5),(0,L/2,.32),dk)
    for x in(-1,1):
        y0=1.75 if x<0 else .05
        B((.07,L-y0,.62),(x*1.25,(L+y0)/2,.79),bd);B((.075,L-y0,.10),(x*1.252,(L+y0)/2,1.12),cr);B((.03,L-y0,.7),(x*1.20,(L+y0)/2,.84),iw)
        B((.07,L,.42),(x*1.25,L/2,2.52),cr)
        for y in(1.75,3.3,4.85,6.4,7.95,9.36):B((.08,.09,1.2),(x*1.25,y,1.75),dk)
        B((.08,.10,2.1),(x*1.25,.05,1.6),bd)
        for y in(1.9,7.6):
            w=ball(.46,(x*1.18,y+.25,.46),mat('tyre',(14,14,16),.7),r,(.28,1,1));ball(.2,(x*1.29,y+.25,.46),sv,r,(.2,1,1))
        for y in(2.0,4.8,7.6):B((.03,.03,.9),(x*.38,y,2.2),mat('pole',(236,186,40),.3,.3))
        B((.03,7.6,.03),(x*.38,5.2,2.42),mat('pole',(236,186,40),.3,.3))
    B((2.5,.08,1.0),(0,0,.72),bd,.04);B((2.5,.08,.42),(0,0,2.58),bd,.03);B((2.5,.08,2.4),(0,L,1.6),bd)
    plane(1.5,.30,(0,-.05,2.57),mat('dbus',img='dbus.png',emit=3,uv=True),r)
    for x in(-.88,.88):ball(.13,(x,-.05,.78),mat('hl',(255,240,205),emit=14),r,(1,.35,1))
    ds=[B((.05,.60,2.1),(-1.26,.45+.62*i+.05,1.56),mat('dglass',(18,26,30),.1,coat=1),.01) for i in(0,1)]
    for i,d in enumerate(ds):d.location[1]+=(-.42,.42)[i]*door;d.location[0]-=.07*door
    rows=[2.45+i*1.02 for i in range(6)];kinds=['civ0','civ1','civ2','civ3'];ch={}
    for i,y in enumerate(rows):
        for x in(-1,1):
            B((.86,.48,.12),(x*.75,y,.88),se,.04);B((.86,.10,.78),(x*.75,y+.27,1.28),se,.04)
            if full and (i,x) not in skip:
                c=Char(kinds[(i*3+(x>0)*2+i//2)%4],(x*.72,y-.02,.46));c.root.parent=r;c.sit();c.pose(0,-.75,0,-.3);c.pose(1,-.75,0,-.3);c.face(mouth=.14,mw=.8,wide=1.1);ch[(i,x)]=c
    tm=mat('btube',(226,255,236),emit=5);ls=[]
    for y in(1.6,4.0,6.4,8.6):
        B((.5,1.3,.02),(0,y,2.675),tm);a=area((0,y,2.64),.6,inside,(214,250,228),sy=1.2);a.parent=r;ls.append(a)
    if full and driver:
        c=Char('doble',(.62,1.0,.46));c.root.parent=r;c.sit();c.face(mouth=.05,mw=.1)
    return r,ch,ls,ds
def street(shelter=True):
    box((16,70,.1),(4,0,-.05),mat('asph',img='asph.png',scale=.35,rough=.13));box((6,70,.14),(-4.6,0,.05),mat('side',(98,98,104),.35),bev=.02)
    for y in range(-30,30,4):box((.14,1.8,.01),(2.6,y,.003),mat('line',(200,196,180),.5))
    bl=mat('bld',(34,38,54),.9)
    import random;q=random.Random(4)
    for k in range(9):
        h=q.uniform(5,12);y=-22+k*6;box((5,5.6,h),(14,y,h/2),bl)
        for a in range(3):
            for b in range(int(h/1.6)):
                if q.random()<.22:plane(.8,.9,(11.48,y-1.7+a*1.7,1.4+b*1.5),mat('bwin',(255,190,96),emit=1.6),rot=(math.pi/2,0,-math.pi/2))
    if shelter:
        dk=mat('busd',(26,28,32),.5);box((1.6,3.6,.08),(-4.5,.6,2.55),dk);
        for y in(-1.15,2.35):box((.07,.07,2.5),(-5.2,y,1.3),dk);box((.07,.07,2.5),(-3.8,y,1.3),dk)
        box((.03,3.4,1.9),(-5.2,.6,1.35),mat('dglass',(18,26,30),.1,coat=1));box((.4,2.2,.07),(-4.9,.9,.58),mat('desk',(104,64,38),.35,coat=.4),bev=.02);
        for y in(0,1.8):box((.3,.07,.5),(-4.9,y,.33),dk)
        plane(.95,1.5,(-5.16,-.45,1.5),mat('ad',img='ad.png',emit=1.3,uv=True),rot=(math.pi/2,0,math.pi/2));area((-4.5,.8,2.48),.5,34,(220,236,255),sy=2.4)
    spot((-2.6,-3.6,5.6),(-2.4,-.4,0),900,72,(255,190,110),.1);area((3,8,8),6,260,(80,110,200),(0,-.2,0))
WAT=[]
def watermat(k=.55,name='water'):
    m=bpy.data.materials.new(name);m.use_nodes=True;nt=m.node_tree;nt.nodes.clear();N=nt.nodes.new
    o=N('ShaderNodeOutputMaterial');mx=N('ShaderNodeMixShader');tr=N('ShaderNodeBsdfTransparent');gl=N('ShaderNodeBsdfGlossy');lw=N('ShaderNodeLayerWeight');bp=N('ShaderNodeBump');nz=N('ShaderNodeTexNoise');tc=N('ShaderNodeNewGeometry');mp=N('ShaderNodeMapping')
    tr.inputs[0].default_value=(*lin((150,226,232)),1);gl.inputs['Roughness'].default_value=.04;lw.inputs[0].default_value=k
    nz.inputs['Scale'].default_value=2.2;nz.inputs['Detail'].default_value=2;bp.inputs['Strength'].default_value=.35;bp.inputs['Distance'].default_value=.12
    L=nt.links.new;L(tc.outputs['Position'],mp.inputs[0]);L(mp.outputs[0],nz.inputs['Vector']);L(nz.outputs[0],bp.inputs['Height']);L(bp.outputs[0],gl.inputs['Normal']);L(bp.outputs[0],lw.inputs['Normal'])
    L(lw.outputs['Fresnel'],mx.inputs[0]);L(tr.outputs[0],mx.inputs[1]);L(gl.outputs[0],mx.inputs[2]);L(mx.outputs[0],o.inputs[0]);m.node_tree['x']=1
    return m,mp
def pool(light=1,deep=1.6):
    """deck z=0; basin x -2.6..2.6, y 1..9; returns tick(t) for ripples"""
    dt=mat('deck',img='deck.png',scale=.8,rough=.28);pt=mat('ptile',img='ptile.png',scale=.8,rough=.3);w=3.7
    box((7.6,4.4,.2),(0,-1.2,-.1),dt);box((7.6,3.2,.2),(0,10.6,-.1),dt)
    for x in(-1,1):
        box((1.2,8,.2),(x*3.2,5,-.1),dt);box((.1,16,w),(x*3.8,4.4,w/2),dt);box((.1,8.1,deep),(x*2.65,5,-deep/2-.05),pt);box((.16,8.3,.05),(x*2.62,5,.02),mat('rimw',(222,232,232),.25,coat=.5),bev=.015)
        for y in(-.4,3.4,7.2,10.8):box((.42,.42,w),(x*3.25,y,w/2),dt,bev=.02)
        for y in(2.5,5,7.5):ball(.14,(x*2.58,y,-.75),mat('plamp',(150,250,255),emit=22),None,(.25,1,1));area((x*2.45,y,-.75),.4,70*light,(110,236,250),(0,x*1.45,0))
    for y in(.95,9.05):box((5.4,.1,deep),(0,y,-deep/2-.05),pt);box((5.4,.16,.05),(0,y,.02),mat('rimw'),bev=.015)
    box((5.4,8.2,.1),(0,5,-deep-.05),mat('pfloor',img='pfloor.png',scale=.4,emit=.75*light))
    box((7.7,16,.1),(0,4.4,w+.05),mat('pceil',img='pceil.png',scale=.22,emit=.05*light));box((7.7,.1,w),(0,12.2,w/2),dt);box((7.7,.1,w),(0,-3.4,w/2),dt)
    box((1.3,.12,2.3),(0,12.14,1.15),mat('void',(2,3,5),.9))
    area((0,5,.02),4.5,120*light,(90,220,240),(math.pi,0,0),sy=7)
    m,mp=watermat();s=plane(5.2,8,(0,5,-.16),m,rot=(0,0,0));s.visible_shadow=False
    for a in range(3):box((.05,.05,.95),(-2.2,.86,-.1+.0*a),mat('steel',(150,152,156),.32,.85)) if a==0 else None
    def tick(t):mp.inputs['Location'].default_value=(t*.22,t*.15,t*.35)
    return tick
def swim(c,x,y,h,ph):
    """prone crawl, heading angle h (0 = towards -Y)"""
    c.root.rotation_euler=(math.pi/2-.06,0,h);c.root.location=(x,y,-.30+.02*math.sin(ph*2))
    for i in(0,1):c.pose(i,-(ph+i*math.pi),(1,-1)[i]*-.1,-.1);c.leg[i].rotation_euler[0]=.25*math.sin(ph*3+i*math.pi)
    c.head.rotation_euler[0]=.15
