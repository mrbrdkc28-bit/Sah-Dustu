# Yılbaşı menü teması: üst çelenk (saydam PNG) ve ayrı ışık katmanı
import bpy,bmesh,math,random,os,sys,json
from mathutils import Vector,Matrix
pi=math.pi; K_=os.path.dirname(os.path.abspath(__file__)).replace('\\','/')+'/'; O=K_+'tren/'
src=open(K_+'tren_kur.py',encoding='utf8').read(); exec(src[src.index("src=open("):src.index("pi=math.pi; X,YS")])
AL=None; y=open(K_+'tren_yil.py',encoding='utf8').read(); exec(y[:y.index("# --- çam")]); 
AL=mal('altin2',renk=(.83,.56,.22),ro=.25,me=1)
random.seed(3); V=[];F=[];MI=[]
def cubuk(a,b,r0,r1,mi):
    t=(b-a).normalized(); u=t.cross(Vector((.3,.2,1))).normalized(); v=t.cross(u); n=len(V)
    for p,r in((a,r0),(b,r1)):
        for k in range(4): V.append(p+(u*math.cos(k*pi/2)+v*math.sin(k*pi/2))*r)
    for k in range(4): F.append((n+k,n+(k+1)%4,n+4+(k+1)%4,n+4+k)); MI.append(mi)
def dal(a,yon,L,kal,der):
    n=int(L/.0062); p=a.copy(); d=yon.normalized()
    for i in range(n):
        q=i/n; e=p+d*(L/n); cubuk(p,e,kal*(1-q*.7),kal*(1-q*.7),0); p=e; d=(d+Vector((random.gauss(0,.012),random.gauss(0,.012),-.0015))).normalized()
        yan=d.cross(Vector((0,0,1))).normalized(); ust=yan.cross(d)
        for k in range(5 if der else 4):
            an=random.uniform(-.25,pi+.25); y=yan*math.cos(an)+ust*math.sin(an)*.7; l=.046*random.uniform(.75,1.1)*(1 if q<.93 else .8); t=(y*random.uniform(.75,1.05)+d*random.uniform(.45,.8)).normalized(); cubuk(p,p+t*l,.0021,.0007,1+random.randrange(3))
        if der==0 and q>.06 and i%9==0:
            s=1 if (i//9)%2 else -1; dal(p,d+yan*s*random.uniform(.85,1.15),(.40*(1-q)**.8+.07)*random.uniform(.85,1.1),.0035,1)
        if der==1 and L>.2 and i%14==7 and q<.75: dal(p,d+yan*(1 if (i//14)%2 else -1),.10*(1-q)+.05,.0025,2)
DAL=[]
for k in range(4):
    V=[];F=[];MI=[]; random.seed(20+k); dal(Vector((0,0,0)),Vector((1,0,0)),.72,.006,0); me=bpy.data.meshes.new('dal%d'%k); me.from_pydata(V,[],F)
    for j,c in enumerate(((.16,.075,.03),(.020,.12,.035),(.035,.17,.045),(.065,.22,.065))): m=bpy.data.materials.get('dm%d'%j) or mal('dm%d'%j,renk=c,ro=.55); me.materials.append(m)
    me.polygons.foreach_set('material_index',MI); DAL.append(me)
def koy(p,d,u,b):
    d=d.normalized(); y=u.cross(d).normalized(); z=d.cross(y); o=bpy.data.objects.new('d',random.choice(DAL)); col.objects.link(o); o.matrix_world=Matrix.Translation(p)@Matrix((( d.x,y.x,z.x),(d.y,y.y,z.y),(d.z,y.z,z.z))).to_4x4()@Matrix.Scale(b,4)
random.seed(8); BUL=[]
def fiston(s0,s1,sark):
    n=34; P=[Vector((s0+(s1-s0)*i/n,0,-sark*(1-(2*i/n-1)**2))) for i in range(n+1)]
    for i in range(n):
        t=(P[i+1]-P[i]).normalized()
        for k in range(5):
            a=2*pi*(k+.5*(i%2))/5+random.uniform(-.3,.3); r=Vector((0,math.cos(a),math.sin(a))); yon=1 if P[i].x<(s0+s1)/2 else -1
            koy(P[i],t*yon*random.uniform(.9,1.3)+r*random.uniform(.5,.95),r,.185*random.uniform(.8,1.15))
        if i%4==2: p=P[i]+Vector((random.uniform(-.01,.01),-.085,random.uniform(-.05,.05))); kure(p,.0085,YI,10); torna('y',[(.0045,-.018),(.0045,-.006),(.0001,-.006)],AL,tuple(p),8); BUL.append([*p])
        if i in(7,17,27): p=P[i]+Vector((0,-.075,-.072)); kure(p,.034,(YK,YA,YK)[(i-7)//10],28); torna('y',[(.009,.030),(.009,.041),(.0001,.042)],YA,tuple(p),12)
def fiyonk2(x,z):
    def serit_(P,w,ad='b'):
        V=[];F=[]
        for i,(p,u) in enumerate(P): V+=[Vector(p)-Vector(u)*w,Vector(p)+Vector(u)*w]
        for i in range(len(P)-1): F.append((2*i,2*i+1,2*i+3,2*i+2))
        o=mesh(ad,V,F,YK,duz=False); m=o.modifiers.new('s','SOLIDIFY'); m.thickness=.002; m=o.modifiers.new('u','SUBSURF'); m.render_levels=2
    for sg in(-1,1):
        for bo,eg,yy in((.105,.42,-.10),(.085,-.15,-.115)):
            P=[]
            for i in range(17):
                t=2*pi*i/16; q=bo*(1-math.cos(t))*.5; e=.034*math.sin(t); X_=sg*(q*math.cos(eg)-e*math.sin(eg)); Z_=q*math.sin(eg)+e*math.cos(eg); P.append(((x+X_,yy-.012*math.sin(t/2),z+Z_),(0,.5+.5*abs(math.cos(t/2)),.0+.35*math.sin(t/2))))
            serit_(P,.026)
        serit_([((x+sg*(.012+.060*(i/9)+.012*math.sin(i*.8)),-.10-.012*math.sin(i*1.1),z-.235*(i/9)),(1,.25*math.cos(i*.9),0)) for i in range(10)],.021)
    kure((x,-.125,z),.021,YK,20)
for c in range(-5,5): fiston(c*.75,c*.75+.75,.13)
for c in range(-5,6): fiyonk2(c*.75,.005)
sc=bpy.context.scene; w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.55,.65,.9,1); w.node_tree.nodes['Background'].inputs[1].default_value=.35
def isik(loc,e,s,c): l=bpy.data.lights.new('l','AREA'); l.energy=e; l.size=s; l.color=c; q=bpy.data.objects.new('l',l); col.objects.link(q); q.location=loc; q.rotation_euler=(Vector((0,0,0))-Vector(loc)).to_track_quat('-Z','Y').to_euler()
isik((-1.5,-2.5,2.2),190,1.2,(1,.82,.6)); isik((2.2,-2,1.0),60,1.2,(.7,.8,1))
for p in BUL:
    if random.random()<.5: l=bpy.data.lights.new('b','POINT'); l.energy=.16; l.color=(1,.6,.25); l.shadow_soft_size=.01; q=bpy.data.objects.new('b',l); col.objects.link(q); q.location=Vector(p)+Vector((0,-.025,0))
c=bpy.data.cameras.new('c'); c.type='ORTHO'; c.ortho_scale=3.0; q=bpy.data.objects.new('c',c); col.objects.link(q); q.location=(0,-6,-.10); q.rotation_euler=(pi/2,0,0); sc.camera=q
sc.render.engine='CYCLES'; p=bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type='OPTIX'; p.get_devices()
for d in p.devices: d.use=d.type=='OPTIX'
sc.cycles.device='GPU'; sc.cycles.samples=220; sc.cycles.use_denoising=True; sc.cycles.transparent_max_bounces=32; sc.render.film_transparent=True; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.render.resolution_x,sc.render.resolution_y=2400,400; sc.render.image_settings.color_mode='RGBA'; sc.render.filepath=K_+'tema/celenk.png'; bpy.ops.render.render(write_still=True)
json.dump([((p[0]+1.5)/3,.5-(p[2]+.10)/.5) for p in BUL if abs(p[0])<1.5],open(K_+'tema/ampul.json','w'))
