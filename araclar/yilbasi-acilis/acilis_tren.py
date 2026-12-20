# Yılbaşı açılışı 1/2: buharlı tren, vagonlarında dev yılbaşı taşları.
# blender -b --factory-startup -P acilis_tren.py -- <dik|yan> <kare|a-b> [olcek%] [ornek]
import bpy,bmesh,math,random,os,sys
from mathutils import Vector,Matrix,noise
pi=math.pi; K=os.path.dirname(os.path.abspath(__file__)).replace('\\','/')+'/'; VAR='C:/Users/Emre/Desktop/SahDustu/app/src/main/assets/'
arg=sys.argv[sys.argv.index('--')+1:]; YON=arg[0]; KA=arg[1]; OLC=int(arg[2]) if len(arg)>2 else 100; ORN=int(arg[3]) if len(arg)>3 else 72
FPS=30; SON=240
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; col=sc.collection; sc.render.fps=FPS; sc.frame_start=0; sc.frame_end=SON
def mal(ad,c,ro=.4,me=0,em=0,ec=None,coat=0):
    m=bpy.data.materials.new(ad); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=ro; b.inputs['Metallic'].default_value=me; b.inputs['Coat Weight'].default_value=coat
    if em: b.inputs['Emission Color'].default_value=(*(ec or c),1); b.inputs['Emission Strength'].default_value=em
    return m
SIY=mal('siyah',(.012,.014,.017),.28,.3,coat=.5); YES=mal('yesil',(.010,.085,.050),.25,0,coat=.8); KIR=mal('kirmizi',(.42,.012,.014),.28,0,coat=.7); ALT=mal('altin',(.86,.56,.20),.22,1); CEL=mal('celik',(.45,.46,.48),.28,1); AHS=mal('ahsap',(.16,.075,.032),.6)
CAM=mal('cam',(1,.55,.2),.4,0,7,(1,.50,.17)); FAR=mal('far',(1,.9,.7),.2,0,70,(1,.80,.50)); KARM=mal('karm',(.80,.86,.95),.85); CAMY=mal('camy',(.018,.10,.032),.6); BEY=mal('beyaz',(.82,.82,.80),.5)
AMP=[mal('amp%d'%i,c,.3,0,g,c) for i,(c,g) in enumerate((((1,.62,.22),26),((1,.10,.05),20),((.12,.8,.22),13),((.2,.45,1),20)))]
def ekle(o,ata=None):
    col.objects.link(o); o.parent=ata; return o
def obj(ad,V,F,m,ata=None,duz=True):
    me=bpy.data.meshes.new(ad); me.from_pydata([tuple(v) for v in V],[],F); me.materials.append(m)
    if duz: me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    return ekle(bpy.data.objects.new(ad,me),ata)
def kutu(x0,x1,y0,y1,z0,z1,m,ata,pah=.02):
    V=[(x,y,z) for x in(x0,x1) for y in(y0,y1) for z in(z0,z1)]; F=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
    o=obj('k',V,F,m,ata,False)
    if pah: b=o.modifiers.new('b','BEVEL'); b.width=pah; b.segments=2
    return o
def ykutu(s,x0,x1,*a): return kutu(min(s*x0,s*x1),max(s*x0,s*x1),*a)   # iki yana simetrik
def torna(P,m,ata,yer=(0,0,0),eks='z',n=48):   # P: (yaricap, boy)
    V=[];F=[]
    for r,h in P:
        for i in range(n):
            a=2*pi*i/n; c,s=r*math.cos(a),r*math.sin(a); v={'z':(c,s,h),'y':(c,h,s),'x':(h,c,s)}[eks]; V.append((v[0]+yer[0],v[1]+yer[1],v[2]+yer[2]))
    for k in range(len(P)-1):
        for i in range(n): F.append((k*n+i,k*n+(i+1)%n,(k+1)*n+(i+1)%n,(k+1)*n+i))
    o=obj('t',V,F,m,ata); e=o.modifiers.new('e','EDGE_SPLIT'); e.split_angle=math.radians(32); return o
def sil(r,a,b,m,ata,yer,eks,n=48): return torna([(.0001,a),(r*.94,a),(r,a+(b-a)*.1),(r,b-(b-a)*.1),(r*.94,b),(.0001,b)],m,ata,yer,eks,n)
def halka(R,r,m,ata,yer,eks='y',n=64):
    return torna([(R+r*math.cos(2*pi*k/10),r*math.sin(2*pi*k/10)) for k in range(11)],m,ata,yer,eks,n)
def boru(A,B,r,m,ata):
    A,B=Vector(A),Vector(B); d=B-A; o=torna([(r,0),(r,d.length)],m,ata,(0,0,0),'z',12); o.matrix_local=Matrix.Translation(A)@d.to_track_quat('Z','Y').to_matrix().to_4x4(); return o
def kure(p,r,m,ata):
    me=bpy.data.meshes.get('kure_'+m.name)
    if not me:
        bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=20,v_segments=12,radius=1); me=bpy.data.meshes.new('kure_'+m.name); bm.to_mesh(me); bm.free(); me.materials.append(m); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    o=ekle(bpy.data.objects.new('kure',me),ata); o.location=p; o.scale=(r,r,r); return o
# --- çelenk dalı, süs ---
random.seed(4)
def dalmesh(i):
    V=[];F=[]
    for k in range(150):
        q=k/150; a=random.uniform(0,2*pi); d=Vector((random.uniform(.35,.8),math.cos(a),math.sin(a))).normalized(); p=Vector((q*.5,0,0)); u=d.cross(Vector((.1,.3,1))).normalized()*.006; l=random.uniform(.10,.16); n=len(V); V+=[p-u,p+u,p+d*l]; F.append((n,n+1,n+2))
    me=bpy.data.meshes.new('dal%d'%i); me.from_pydata([tuple(v) for v in V],[],F); me.materials.append(CAMY); return me
DAL=[dalmesh(i) for i in range(5)]
def dal(p,d,ata,b=1):
    o=ekle(bpy.data.objects.new('dal',random.choice(DAL)),ata); o.location=p; o.rotation_mode='QUATERNION'; o.rotation_quaternion=Vector(d).to_track_quat('X','Z'); o.scale=(b,b,b)
def rv(a): return Vector([random.uniform(-a,a) for _ in range(3)])
def celenk(P,ata,b=.8,amp=.035,sik=2):
    for i in range(len(P)-1):
        t=(P[i+1]-P[i]).normalized()
        for k in range(4): dal(P[i]+rv(.03),t+rv(.6),ata,b)
        if i%sik==0: r=rv(1).normalized()*.10*b; r.y-=.05; kure(P[i]+r,amp,AMP[(i//sik)%4],ata)
def sarkma(A,B,s,n): A,B=Vector(A),Vector(B); return [A.lerp(B,i/n)-Vector((0,0,s*(1-(2*i/n-1)**2))) for i in range(n+1)]
def fiyonk(p,b,ata):
    def serit(V):
        o=obj('f',V,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(V)//2-1)],KIR,ata); m=o.modifiers.new('s','SOLIDIFY'); m.thickness=.02
    for sg in(-1,1):
        V=[]
        for i in range(21):
            t=2*pi*i/20; q=(1-math.cos(t))*.5; e=.42*math.sin(t); x=sg*q; z=e*.8+.18*q; V+=[(p[0]+x*b,p[1]-.16*b,p[2]+z*b),(p[0]+x*b,p[1]+.16*b,p[2]+z*b)]
        serit(V); V=[]
        for i in range(9):
            q=i/8; y=p[1]-.05*math.sin(q*6)*b; x=p[0]+sg*(.08+.45*q)*b; V+=[(x-.15*b,y,p[2]-1.15*q*b),(x+.15*b,y,p[2]-1.15*q*b)]
        serit(V)
    kure((p[0],p[1]-.1*b,p[2]),.17*b,KIR,ata)
# --- hat: R yarıçaplı yay; s = geriye doğru uzaklık ---
R=88 if YON=='dik' else 100; NX,NY=(1.35,13.2) if YON=='dik' else (3.9,13.0)
def yol(s): a=s/R; return Vector((NX-R*(1-math.cos(a)),NY+R*math.sin(a),0)), a
TEK=[]
def teker(x,y,r,ata):
    g=ekle(bpy.data.objects.new('tek',None),ata); g.location=(x,y,r); sg=1 if x>0 else -1
    halka(r-.035,.045,CEL,g,(0,0,0),'x'); halka(r-.11,.05,KIR,g,(0,0,0),'x'); halka(r-.03,.03,CEL,g,(-sg*.06,0,0),'x'); sil(.15 if r>.6 else .09,-.07,.09 if sg>0 else .07,ALT,g,(0,0,0),'x',24)
    n=12 if r>.6 else 8
    for i in range(n): a=2*pi*i/n; boru((0,.1*math.cos(a),.1*math.sin(a)),(0,(r-.11)*math.cos(a),(r-.11)*math.sin(a)),.026,KIR,g)
    TEK.append((g,r)); return g
# ================= LOKOMOTİF (ön yüz y=0, arkaya +y) =================
L=ekle(bpy.data.objects.new('LOK',None)); bz=2.38; br=.86
torna([(br,.75),(br,6.3)],YES,L,(0,0,bz),'y',72); torna([(br+.03,.62),(br+.03,1.95)],SIY,L,(0,0,bz),'y',72)
torna([(.0001,.40),(.16,.41),(.40,.47),(.62,.56),(.70,.60),(.70,.63),(.89,.64),(.89,.70)],SIY,L,(0,0,bz),'y',72)
halka(.70,.028,ALT,L,(0,.60,bz)); halka(.88,.022,ALT,L,(0,.64,bz))
for y in(1.97,3.1,4.2,5.3): halka(br+.004,.022,ALT,L,(0,y,bz))
for z in(-.40,.40): kutu(-.62,-.10,.50,.57,bz+z-.035,bz+z+.035,ALT,L,.01)
sil(.36,.28,.42,KIR,L,(0,0,bz),'y',40); halka(.36,.026,ALT,L,(0,.29,bz))
t=bpy.data.curves.new('t','FONT'); t.body='64'; t.font=bpy.data.fonts.load('C:/Windows/Fonts/georgiab.ttf'); t.size=.52; t.extrude=.015; t.align_x='CENTER'; t.align_y='CENTER'; t.materials.append(mal('yazi',(1,.85,.55),.3,.6,.55,(1,.72,.35))); o=ekle(bpy.data.objects.new('no',t),L); o.location=(0,.262,bz); o.rotation_euler=(pi/2,0,0)
kutu(-.20,.20,.62,.98,bz+.86,bz+.98,SIY,L); sil(.27,.50,1.0,SIY,L,(0,0,bz+1.20),'y'); halka(.265,.03,ALT,L,(0,.50,bz+1.20)); sil(.225,.485,.52,FAR,L,(0,0,bz+1.20),'y'); kure((0,.75,bz+1.50),.06,ALT,L)
for s in(-1,1): sil(.11,.12,.30,SIY,L,(s*.95,0,1.42),'y',24); halka(.11,.014,ALT,L,(s*.95,.12,1.42),'y',24); sil(.09,.108,.125,FAR,L,(s*.95,0,1.42),'y',24)
BY=1.45; torna([(.36,bz+.78),(.30,bz+.90),(.25,bz+1.0),(.24,bz+1.55),(.30,bz+1.72),(.37,bz+1.78),(.37,bz+1.84),(.28,bz+1.86),(.24,bz+1.6)],SIY,L,(0,BY,0)); halka(.355,.03,ALT,L,(0,BY,bz+1.80),'z'); halka(.25,.018,ALT,L,(0,BY,bz+1.06),'z')
for y in(2.95,4.75): torna([(.42,bz+.76),(.34,bz+.88),(.31,bz+1.0),(.31,bz+1.16),(.27,bz+1.28),(.17,bz+1.36),(.0001,bz+1.39)],ALT,L,(0,y,0))
torna([(.15,bz+1.0),(.13,bz+1.05),(.10,bz+1.16),(.08,bz+1.22),(.0001,bz+1.25)],ALT,L,(0,3.85,0))
for s in(-1,1): boru((s*.2,3.85,bz+.82),(s*.2,3.85,bz+1.28),.02,SIY,L); boru((s*.80,.95,bz+.46),(s*.80,6.2,bz+.46),.02,ALT,L)
boru((-.2,3.85,bz+1.28),(.2,3.85,bz+1.28),.02,SIY,L)
kutu(-1.38,1.38,.10,.34,.86,1.22,KIR,L,.03); kutu(-1.40,1.40,.085,.10,1.19,1.225,ALT,L,0); kutu(-1.40,1.40,.085,.10,.855,.885,ALT,L,0)
for s in(-1,1): sil(.055,-.28,.12,CEL,L,(s*.92,0,1.04),'y',20); sil(.19,-.34,-.28,CEL,L,(s*.92,0,1.04),'y',32); boru((s*.80,0,.15),(0,-.63,.15),.045,ALT,L)
for i in range(-9,10): q=i/9; boru((q*1.22,.12,.86),(q*.80,-.62+.62*abs(q),.16),.033,KIR,L)
kutu(-.62,.62,.34,8.0,.80,1.15,SIY,L)
for s in(-1,1):
    ykutu(s,.82,1.38,1.0,6.4,1.70,1.76,SIY,L,.01); ykutu(s,1.36,1.40,1.0,6.4,1.62,1.78,KIR,L,.01); ykutu(s,1.395,1.41,1.0,6.4,1.755,1.785,ALT,L,0)
    ykutu(s,.82,1.30,.34,1.0,1.20,1.26,SIY,L,.01); boru((s*1.1,.40,1.25),(s*1.1,1.0,1.72),.03,SIY,L)
    sil(.36,1.25,2.35,SIY,L,(s*1.16,0,1.02),'y'); halka(.36,.022,ALT,L,(s*1.16,1.25,1.02)); halka(.36,.022,ALT,L,(s*1.16,2.35,1.02)); sil(.13,1.17,1.25,ALT,L,(s*1.16,0,1.02),'y',24)
    for y,r in((1.15,.42),(2.15,.42)): teker(s*.76,y,r,L)
    for y in(3.15,4.75,6.35): teker(s*.78,y,.80,L)
KOL=[]
for s in(-1,1): KOL.append((ykutu(s,.96,1.02,3.0,6.5,-.055,.055,CEL,L,.01),s,'yan')); KOL.append((ykutu(s,1.075,1.125,-2.35,.12,-.05,.05,CEL,L,.01),s,'ana'))
kutu(-1.36,1.36,6.5,8.15,1.35,2.55,YES,L); kutu(-1.28,1.28,6.62,8.0,2.5,3.7,CAM,L,0); kutu(-1.36,1.36,6.5,6.58,2.5,3.72,YES,L)
for s in(-1,1):
    for y in(6.55,7.32,8.10): kutu(s*1.30-.06,s*1.30+.06,y-.06,y+.06,2.5,3.72,YES,L,.01)
    ykutu(s,.92,1.22,6.47,6.51,2.75,3.5,CAM,L,0)
    for z in(1.5,2.4): ykutu(s,1.355,1.375,6.6,8.05,z-.012,z+.012,ALT,L,0)
V=[]
for i in range(17): a=-1.0+2.0*i/16; z=3.70+.38*math.cos(a*1.5); V+=[(1.78*math.sin(a),6.25,z),(1.78*math.sin(a),8.45,z)]
F=[(2*i,2*i+2,2*i+3,2*i+1) for i in range(16)]
obj('cati',V,F,SIY,L).modifiers.new('s','SOLIDIFY').thickness=.07; obj('catikar',[(x*.97,y,z+.05+.05*noise.noise(Vector((x*2,y*2,1)))) for x,y,z in V],F,KARM,L).modifiers.new('s','SOLIDIFY').thickness=-.10
# kömür yerine hediye dolu tender
kutu(-1.32,1.32,8.6,12.4,1.05,2.45,YES,L,.05); kutu(-1.36,1.36,8.56,12.44,2.42,2.50,ALT,L,.01); kutu(-1.34,1.34,8.58,12.42,1.02,1.12,KIR,L)
for s in(-1,1):
    for y in(9.2,10.2,11.2,12.0): teker(s*.76,y,.44,L)
random.seed(9)
for i in range(34):
    b=random.uniform(.32,.62); g=ekle(bpy.data.objects.new('h',None),L); g.location=(random.uniform(-.85,.85),random.uniform(9.0,12.0),2.4+.55*(i//12)+random.uniform(0,.1)); g.rotation_euler=(random.uniform(-.25,.25),random.uniform(-.25,.25),random.uniform(0,3)); c,c2=random.choice(((KIR,ALT),(BEY,KIR),(YES,ALT),(ALT,KIR)))
    kutu(-b/2,b/2,-b/2,b/2,0,b*.8,c,g,.015); kutu(-b*.07,b*.07,-b*.505,b*.505,-.002,b*.805,c2,g,0); kutu(-b*.505,b*.505,-b*.07,b*.07,-.002,b*.806,c2,g,0)
random.seed(2); celenk([Vector((.80*math.sin(2*pi*i/34),.50,bz+.80*math.cos(2*pi*i/34))) for i in range(35)],L,.62,.034,2)
for i in range(16): a=2*pi*i/16+.2; kure((.80*math.sin(a),.40,bz+.80*math.cos(a)),.062,(KIR,ALT)[i%2],L)
fiyonk((0,.33,bz-.80),.42,L)
for s in(-1,1):
    for k in range(5): y=1.0+k*1.08; celenk(sarkma((s*1.42,y,1.72),(s*1.42,y+1.08,1.72),.20,9),L,.45,.034,1)
    celenk(sarkma((s*1.30,.07,1.22),(0,.02,1.16),.16,10),L,.45,.032,1)
    for k in range(4): y=8.6+k*.95; celenk(sarkma((s*1.40,y,2.42),(s*1.40,y+.95,2.42),.22,8),L,.45,.034,1)
# ================= VAGONLAR =================
VAG=[]
def vagon(tas,renk,i):
    g=ekle(bpy.data.objects.new('VAG%d'%i,None)); B=5.4
    kutu(-1.35,1.35,0,B,.98,1.18,KIR if i%2==0 else YES,g,.03); kutu(-1.37,1.37,-.02,B+.02,1.16,1.22,ALT,g,.01); kutu(-1.28,1.28,.06,B-.06,1.2,1.25,KARM,g,.03); kutu(-.5,.5,.2,B-.2,.7,1.0,SIY,g)
    for s in(-1,1):
        for y in(.75,1.65,B-1.65,B-.75): teker(s*.76,y,.43,g)
        for k in range(4): y=k*B/4; celenk(sarkma((s*1.40,y,1.18),(s*1.40,y+B/4,1.18),.22,9),g,.45,.036,1)
    celenk(sarkma((-1.35,-.05,1.18),(1.35,-.05,1.18),.22,14),g,.45,.036,1)
    torna([(.0001,1.24),(1.28,1.24),(1.28,1.34),(1.20,1.40),(1.20,1.50),(.0001,1.50)],ALT if i%2 else KIR,g,(0,B/2,0))
    for k in range(20): a=2*pi*k/20; kure((1.27*math.cos(a),B/2+1.27*math.sin(a),1.40),.04,AMP[0],g)
    once=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=VAR+'models/yilbasi_%s_%s.glb'%(tas,renk)); yeni=[o for o in bpy.data.objects if o not in once]; bpy.context.view_layer.update()
    P=[o.matrix_world@Vector(c) for o in yeni if o.type=='MESH' for c in o.bound_box]; lo=[min(p[k] for p in P) for k in range(3)]; hi=[max(p[k] for p in P) for k in range(3)]
    print('TAS',tas,renk,[round(x,2) for x in lo+hi]); t=ekle(bpy.data.objects.new('tas',None),g); b={'k':3.9,'q':3.9,'n':3.3,'b':3.3,'r':2.7,'p':2.4}[tas]/(hi[2]-lo[2]); t.scale=(b,b,b); t.location=(-(lo[0]+hi[0])/2*b,B/2-(lo[1]+hi[1])/2*b,1.5-lo[2]*b)
    for o in yeni:
        if o.parent is None: o.parent=t
    for sx in(-1.1,1.1):
        l=bpy.data.lights.new('v','AREA'); l.energy=95; l.size=.5; l.color=(1,.74,.45); q=ekle(bpy.data.objects.new('v',l),g); q.location=(sx,B/2-2.3,1.35); q.rotation_euler=(Vector((0,B/2,3.0))-Vector((sx,B/2-2.3,1.35))).to_track_quat('-Z','Y').to_euler()
    VAG.append((g,B))
for i,(t,r) in enumerate((('k','b'),('q','b'),('n','b'),('b','b'),('r','b'),('p','b'),('q','w'),('k','w'))): vagon(t,r,i)
# ================= HAREKET =================
def konum(t):   # trenin önü: geriye uzaklık; 4.9 sn'de durur gibi olur, sonra hafifçe sürünür
    q=min(1,t/4.9); return 92*(1-q)**2.1+(.55 if YON=='dik' else .4)*(1-min(1,max(0,(t-3.6)/4.4)))
S0=konum(0)
def yerles(o,s,f): p,a=yol(s); o.location=p; o.rotation_euler=(0,0,a); o.keyframe_insert('location',frame=f); o.keyframe_insert('rotation_euler',frame=f)
for f in range(-1,SON+2):
    s=konum(max(0,f)/FPS); yerles(L,s,f); d=s+13.1
    for g,B in VAG: yerles(g,d,f); d+=B+.75
    for g,r in TEK: g.rotation_euler=((S0-s)/r,0,0); g.keyframe_insert('rotation_euler',frame=f)
    for o,sd,k in KOL:
        a=(S0-s)/.80+(pi/2 if sd>0 else 0); cy,cz=-.38*math.sin(a),.38*math.cos(a)
        if k=='yan': o.location=(0,cy,.80+cz)
        else: o.location=(0,4.75+cy,.80+cz); o.rotation_euler=(-math.atan2(.22-cz,2.35),0,0); o.keyframe_insert('rotation_euler',frame=f)
        o.keyframe_insert('location',frame=f)
def dogrusal(i):
    ac=i.animation_data and i.animation_data.action
    if ac:
        for fc in ac.fcurves:
            for kp in fc.keyframe_points: kp.interpolation='LINEAR'
for o in bpy.data.objects: dogrusal(o)
exec(open(K+'acilis_cevre.py',encoding='utf8').read())
