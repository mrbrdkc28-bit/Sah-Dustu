import bpy,bmesh,math,random,os,sys,json
pi=math.pi
from struct import unpack
from mathutils import Vector,Matrix
from mathutils.geometry import tessellate_polygon
K_=os.path.dirname(os.path.abspath(__file__)).replace('\\','/')+'/'; O=K_+'tren/'
src=open(K_+'kur.py',encoding='utf8').read(); exec(src[:src.index("A=mal('ahsap'")].replace("+'/oda/'","+'/tren/'")); exec(src[src.index("NES=[]"):src.index("X,YB,YF,ZT=")]); i0=src.index("def yukle("); exec(src[i0:src.index("ZM=.734")])
k2=open(K_+'kosk_kur.py',encoding='utf8').read(); exec(k2[k2.index("def torna("):k2.index("FA=lambda")])
pi=math.pi; X,YS,YF=1.85,1.95,-3.7; BD=1.0   # yan duvar, yuvarlak arkanin baslangici, derinligi
H1,RISE=2.62,.50
MA=mal('maun','h/maun_d.png',ro=.16); EB=mal('abanoz','h/abanoz_d.png',ro=.14); PN=mal('pano','h/pano_d.png',arm='h/pano_a.png'); AP=mal('altpano','h/altpano_d.png',arm='h/altpano_a.png'); KU=mal('kusak','h/kusak_d.png',arm='h/kusak_a.png'); MU=mal('masaust','h/masaust_d.png',arm='h/masaust_a.png')
HL=mal('hali','h/hali_d.png',ro=.95); KF=mal('kadife','h/kadife_d.png','t/velour_velvet_nor_gl.jpg',ro=.85,ns=.5); LC=mal('lacivert','h/lacivert_d.png','t/velour_velvet_nor_gl.jpg',ro=.85,ns=.5)
for m_ in(KF,LC): b=m_.node_tree.nodes['Principled BSDF']; b.inputs['Sheen Weight'].default_value=.6; b.inputs['Sheen Roughness'].default_value=.35
KR=mal('krem',renk=(.66,.54,.36),ro=.45); AL=mal('altin',renk=(.83,.56,.22),ro=.20,me=1); PO=mal('porselen',renk=(.82,.80,.76),ro=.12); KH=mal('kahve',renk=(.035,.012,.004),ro=.05); BEYC=mal('kalla',renk=(.86,.83,.74),ro=.5); YS_=mal('yesil',renk=(.05,.13,.04),ro=.5); SR=mal('sari',renk=(.85,.48,.04),ro=.6)
BZ=mal('buzlu','h/buzlu_d.png',ro=.35)
def isil(m,s,kapa=False):
    t=m.node_tree; b=t.nodes['Principled BSDF']; q=[n for n in t.nodes if n.type=='TEX_IMAGE'][0]; t.links.new(q.outputs[0],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=s
    if kapa:
        for l in list(b.inputs['Base Color'].links): t.links.remove(l)
        b.inputs['Base Color'].default_value=(0,0,0,1); b.inputs['Roughness'].default_value=1; b.inputs['Specular IOR Level'].default_value=0
    return q
isil(BZ,2.6); DG=mal('dag','h/dag_d.png'); isil(DG,2.9,True); KA=mal('kar','h/kar_d.png'); isil(KA,2.0,True); DM=mal('ray',renk=(.10,.10,.11),ro=.35,me=.7); TR=mal('travers',renk=(.05,.035,.028),ro=.9)
AG=[]
for i in range(3):
    m=mal('agac%d'%i,'h/agac%d.png'%i); q=isil(m,1.5,True); m.node_tree.links.new(q.outputs[1],m.node_tree.nodes['Principled BSDF'].inputs['Alpha']); AG.append(m)
# --- duvar hatti: sol yan -> cokgen arka -> sag yan
BAY=[(-X*math.cos(i*pi/5),YS+BD*math.sin(i*pi/5)) for i in range(6)]
def yuz(A,B):
    A,B=Vector((*A,0)),Vector((*B,0)); e=(B-A); L=e.length; e.normalize(); n=Vector((e.y,-e.x,0)); return (lambda s,z,d:tuple(A+e*s+n*d+Vector((0,0,z)))),L
SOL,LS=yuz((-X,YF),(-X,YS)); SAG,_=yuz((X,YS),(X,YF)); ARK=[yuz(BAY[i],BAY[i+1]) for i in range(5)]; ONF=lambda s,z,d:(s,YF+d,z)
def rdk(c,w,z0,z1,r,n=6):
    P=[]
    for cx,cz,a0,rr in((c+w-.03,z0+.03,-pi/2,.03),(c+w-r,z1-r,0,r),(c-w+r,z1-r,pi/2,r),(c-w+.03,z0+.03,pi,.03)):
        for i in range(n+1): a=a0+pi/2*i/n; P.append((cx+rr*math.cos(a),cz+rr*math.sin(a)))
    return P
def cerc(ad,c,w,z0,z1,r,g,f,d,m):
    ic=rdk(c,w,z0,z1,r); dis=rdk(c,w+g,z0-g,z1+g,r+g); n=len(ic); V=[];F=[]
    for a,b in zip(ic,dis):
        L=lambda t:(a[0]*(1-t)+b[0]*t,a[1]*(1-t)+b[1]*t); V+=[f(*a,-.01),f(*a,d*.75),f(*L(.22),d),f(*L(.72),d),f(*b,d*.55),f(*b,0)]
    for i in range(n):
        for j in range(5): k=i*6+j; q=((i+1)%n)*6+j; F.append((k,k+1,q+1,q))
    o=mesh(ad,V,F,m,og=.8); ic_=Vector(f(0,0,1))-Vector(f(0,0,0)); t=sum(p.normal.dot(ic_)*p.area for p in o.data.polygons)
    if t<0: o.data.flip_normals()
Z0,Z1=.80,2.32
def cita_(f,a,b,c,d):
    for q in((a,b,c,c+.008),(a,b,d-.008,d),(a,a+.008,c,d),(b-.008,b,c,d)): blk('altinc',f,q[0],q[1],0,.014,q[2],q[3],AL,0)
def cephe(f,L,P,panolar=[],altb=None):
    q=[rdk(c,w,Z0,Z1,.16) for c,w in P]; levha('duvar',[(0,0),(L,0),(L,H1),(0,H1)],q,MA,f,og=1.1)
    for (c,w),k in zip(P,q):
        soveler('sove',k,f,0,-.10,MA); cerc('cerceve',c,w,Z0,Z1,.16,.055,f,.030,EB); cerc('altinc',c,w-.004,Z0+.004,Z1-.004,.156,.012,f,.036,AL)
        cerc('cerceve',c,w-.035,Z0+.035,Z1-.035,.125,.04,lambda s,z,d,f=f:f(s,z,d-.085),.03,MA); blk('cerceve',f,c-w,c+w,-.085,-.055,1.90,1.925,MA,.004); blk('altinc',f,c-w,c+w,-.057,-.050,1.908,1.917,AL,0)
        blk('denizlik',f,c-w-.07,c+w+.07,-.02,.075,Z0-.065,Z0-.035,EB,.008)
    blk('supur',f,0,L,0,.025,0,.11,EB,.006); blk('altinc',f,0,L,0,.028,.11,.118,AL,0)
    blk('cita',f,0,L,0,.030,.685,.705,EB,.006); blk('altinc',f,0,L,0,.022,.675,.685,AL,0)
    serit('kusak',0,L,2.415,2.565,f,.006,KU,.60)
    blk('cita',f,0,L,0,.035,H1-.045,H1+.01,EB,.008); blk('altinc',f,0,L,0,.030,H1-.055,H1-.045,AL,0); blk('cita',f,0,L,0,.022,2.40,2.415,EB,.004)
    for s0,s1 in panolar: w=min(s1-s0,.50); c=(s0+s1)/2; pano('pano',c-w/2*.98,c+w/2*.98,.985,2.195 if 0 else .985+(w*.98)*2,f,.008,PN); cita_(f,c-w/2,c+w/2,.975,.995+(w*.98)*2)
    if altb:
        for s0,s1 in altb: pano('altpano',s0+.02,s1-.02,.15,.15+min(.49,(s1-s0-.04)/2),f,.008,AP); cita_(f,s0+.012,s1-.012,.142,.158+min(.49,(s1-s0-.04)/2))
PW=.56; PY=[-3.05,-1.45,.15]; PYS=[(y-YF,PW) for y in PY]+[(1.50-YF,.32)]; ARA=[-2.25,-.65,.93]
cephe(SOL,LS,PYS,[(y-YF-.20,y-YF+.20) for y in ARA],[(y-YF-.52,y-YF+.52) for y in PY]+[(y-YF-.24,y-YF+.24) for y in ARA])
cephe(SAG,LS,[(LS-c,w) for c,w in PYS][::-1],[(YS-y-.20,YS-y+.20) for y in ARA],[(YS-y-.52,YS-y+.52) for y in PY]+[(YS-y-.24,YS-y+.24) for y in ARA])
for f,L in ARK: cephe(f,L,[(L/2,L/2-.085)])
for x,y in BAY:
    torna('dikme',[(.045,0),(.045,H1)],EB,(x,y,0),12); torna('altinc',[(.045,.12),(.050,.13),(.050,.15),(.045,.16)],AL,(x,y,0),12); torna('altinc',[(.045,2.37),(.050,2.38),(.050,2.395),(.045,2.405)],AL,(x,y,0),12)
levha('duvar',[(-X,0),(X,0),(X,H1+RISE),(-X,H1+RISE)],[],MA,ONF,og=1.1); pano('pano',-.38,.38,.35,1.87,ONF,.03,PN); pano('pano',-1.5,-.9,.6,1.8,ONF,.02,PN); pano('pano',.9,1.5,.6,1.8,ONF,.02,PN)
# --- zemin, tavan
zem=[(-X,YF),(X,YF)]+BAY[::-1]; o=mesh('zemin',[(x,y,0) for x,y in zem],[tuple(range(len(zem)))],HL,og=1.28)
if o.data.polygons[0].normal.z<0: o.data.flip_normals()
NU=20; prof=[(math.cos(pi*i/NU),math.sin(pi*i/NU)) for i in range(NU+1)]; prf=lambda t:max(t,0)**.80
V=[];F=[]
for y in(YF,YS):
    for c,s in prof: V.append((-X*c,y,H1+RISE*prf(s)))
for i in range(NU): F.append((i,i+1,NU+2+i,NU+1+i))
o=mesh('tavan',V,F,KR,duz=False)
if sum(p.normal.z for p in o.data.polygons)>0: o.data.flip_normals()
V=[];F=[]; N2=10
for j in range(N2+1):
    u=pi/2*j/N2
    for x,y in BAY: V.append((x*math.cos(u),YS+(y-YS)*math.cos(u),H1+RISE*prf(math.sin(u))))
for j in range(N2):
    for i in range(5): a=j*6+i; F.append((a,a+1,a+7,a+6))
o=mesh('tavan',V,F,KR)
if sum(p.normal.z for p in o.data.polygons)>0: o.data.flip_normals()
def kaburga(yol,nrm,w,d,m,ad='kaburga'):
    V=[];F=[]; n=len(yol); b=Vector(nrm).normalized()
    for i,p in enumerate(yol):
        p=Vector(p); t=(Vector(yol[min(n-1,i+1)])-Vector(yol[max(0,i-1)])).normalized(); ic=t.cross(b).normalized()
        if ic.dot(Vector((0,min(p.y,YS),1.0))-p)<0: ic=-ic
        for a,e in((-w/2,0),(-w/2,d*.8),(-w*.36,d),(w*.36,d),(w/2,d*.8),(w/2,0)): V.append(p+b*a+ic*e)
    for i in range(n-1):
        for k in range(5): a=i*6+k; F.append((a,a+1,a+7,a+6))
    o=mesh(ad,V,F,m,og=.8); t=sum(p.normal.dot(Vector((0,min(p.center.y,YS),1.0))-p.center)*p.area for p in o.data.polygons)
    if t<0: o.data.flip_normals()
for y in[-3.62]+ARA+[YS]:
    for w,d,m in((.13,.030,EB),(.035,.038,AL)): kaburga([(-X*c,y,H1+RISE*prf(s)) for c,s in prof],(0,1,0),w,d,m)
for i in range(1,5):
    x,y=BAY[i]; nr=Vector((-(y-YS),x,0))
    for w,d,m in((.10,.026,EB),(.028,.034,AL)): kaburga([(x*math.cos(u),YS+(y-YS)*math.cos(u),H1+RISE*prf(math.sin(u))) for u in[pi/2*j/14 for j in range(14)]],nr,w,d,m)
for sx in(-1,1):
    for c in(.72,.40): z=H1+RISE*prf(math.sqrt(1-c*c)); kutu('altinc',sx*X*c-.006,sx*X*c+.006,YF,YS,z-.010,z+.01,AL)
# --- lambalar
LAM=[]
def tavanlamba(x,y,s):
    z=H1+RISE
    for r0,r1,a,b in((.40,.40,0,-.045),(.30,.30,-.045,-.105),(.20,.20,-.105,-.175),(.10,.085,-.175,-.265)):
        torna('cam',[(r0*s,a*s),(r1*s,b*s)],BZ,(x,y,z),40,uvk=(max(1,round(6*r0/.4)),.5)); torna('cam',[(r1*s,b*s),(0.001,b*s)],BZ,(x,y,z),40,uvk=(4,.2)); torna('altinl',[(r1*s-.004,(b+.004)*s),(r1*s+.010,(b+.002)*s),(r1*s+.010,(b-.010)*s),(r1*s-.006,(b-.012)*s)],AL,(x,y,z),40)
    torna('altinl',[(.44*s,0),(.44*s,-.012*s),(.40*s,-.014*s)],AL,(x,y,z),40); torna('altinl',[(.03*s,-.262*s),(.034*s,-.275*s),(.016*s,-.30*s),(.0001,-.335*s)],AL,(x,y,z),20); LAM.append(['tavan',x,y,z-.30*s,s])
tavanlamba(0,.05,1.0); tavanlamba(0,-1.75,.8); tavanlamba(0,YS,.55)
def aplik(f,s):
    z=1.52; V=[];F=[];n=14
    for h,r,d in((-.02,.030,.05),(.05,.060,.075),(.13,.105,.085),(.19,.135,.070)):
        for i in range(n+1): a=pi*i/n; V.append(f(s+r*math.cos(a),z+h,d*math.sin(a)+.012))
    for j in range(3):
        for i in range(n): a=j*(n+1)+i; F.append((a,a+1,a+n+2,a+n+1))
    o=mesh('cam',V,F,BZ,duz=False); u=o.data.uv_layers[0].data
    for p in o.data.polygons:
        for li in p.loop_indices: v=o.data.loops[li].vertex_index; u[li].uv=(v%(n+1)/n,.2+v//(n+1)*.2)
    ic=Vector(f(0,0,1))-Vector(f(0,0,0))
    if sum(p.normal.dot(ic)*p.area for p in o.data.polygons)<0: o.data.flip_normals()
    for a,b,d1,d,e in((-.022,.022,.03,-.16,-.02),(-.040,.040,.055,-.045,-.02),(-.030,.030,.045,-.075,-.05)): blk('altinl',f,s+a,s+b,0,d1,z+d,z+e,AL,.004)
    LAM.append(['aplik',*f(s,z+.08,.16),1])
for y in ARA: aplik(SOL,y-YF); aplik(SAG,YS-y)
# --- arka sedir
def yastik4(ad,Q,h,m,uv=.5,nx=18,ny=12,us=5):
    Q=[Vector(q) for q in Q]; nr=(Q[1]-Q[0]).cross(Q[3]-Q[0]).normalized(); W=(Q[1]-Q[0]).length; D=(Q[3]-Q[0]).length; V=[];F=[];U=[]
    for s in(1,-1):
        for j in range(ny+1):
            for i in range(nx+1):
                a,b=i/nx,j/ny; p=(Q[0]*(1-a)+Q[1]*a)*(1-b)+(Q[3]*(1-a)+Q[2]*a)*b; u,v=2*a-1,2*b-1; e=max(0,1-abs(u)**us)**.42*max(0,1-abs(v)**us)**.42; V.append(p+nr*(s*h/2*e)); U.append((a*W/uv,b*D/uv))
    n=(nx+1)*(ny+1)
    for s in(0,1):
        for j in range(ny):
            for i in range(nx): a=s*n+j*(nx+1)+i; q=(a,a+1,a+nx+2,a+nx+1); F.append(q if s==0 else q[::-1])
    return yumusak(ad,V,F,m,U)
def yumusak(ad,V,F,m,U,duzelt=False):
    me=bpy.data.meshes.new(ad); me.from_pydata(V,[],F); me.materials.append(m); ul=me.uv_layers.new(name='UVMap')
    for l in me.loops: ul.data[l.index].uv=U[l.vertex_index]
    for p in me.polygons: p.use_smooth=True
    if duzelt: b=bmesh.new(); b.from_mesh(me); bmesh.ops.recalc_face_normals(b,faces=b.faces[:]); b.to_mesh(me); b.free()
    o=bpy.data.objects.new(ad,me); col.objects.link(o); NES.append(o); o['yum']=1; return o
def ice(t): return [(x*(1-t/X),YS+(y-YS)*(1-t/BD)) for x,y in BAY]
def tek(ad,V,m,yon,og=1.2):
    o=mesh(ad,V,[(0,1,2,3)],m,og=og)
    if o.data.polygons[0].normal.dot(Vector(yon))<0: o.data.flip_normals()
DI,IC_,A13,A06=ice(.07),ice(.50),ice(.13),ice(.06); cz=lambda p,q,t:(p[0]*(1-t)+q[0]*t,p[1]*(1-t)+q[1]*t)
for i in range(5):
    A,B,C,D=DI[i],DI[i+1],IC_[i+1],IC_[i]; n=(Vector((0,YS-1))-(Vector(C)+Vector(D))/2).normalized(); n3=(*n,0); g=.006
    tek('sedir',[(*D,.0),(*C,.0),(*C,.30),(*D,.30)],EB,n3); tek('sedir',[(*A,.30),(*B,.30),(*C,.30),(*D,.30)],EB,(0,0,1))
    yastik4('minder',[(*cz(D,C,g),.375),(*cz(D,C,1-g),.375),(*cz(A,B,1-g),.375),(*cz(A,B,g),.375)],.17,LC,nx=22)
    yastik4('sirt',[(*cz(A13[i],A13[i+1],g),.43),(*cz(A13[i],A13[i+1],1-g),.43),(*cz(A06[i],A06[i+1],1-g),.735),(*cz(A06[i],A06[i+1],g),.735)],.11,LC,nx=22)
    for z0,z1 in((.245,.262),(.05,.062)): q=[Vector(D)+n*.006,Vector(C)+n*.006]; tek('altinc',[(*q[0],z0),(*q[1],z0),(*q[1],z1),(*q[0],z1)],AL,n3)
def kirlent(x,y,z,rz,m,s=.36,rx=62):
    M=Matrix.Translation((x,y,z))@Matrix.Rotation(rz,4,'Z')@Matrix.Rotation(math.radians(rx),4,'X'); yastik4('kirlent',[M@Vector((a*s/2,b*s/2,0)) for a,b in((-1,-1),(1,-1),(1,1),(-1,1))],.13,m,uv=.5 if m is not HL else 1.28,us=6)
kirlent(-1.28,2.16,.60,.95,KF); kirlent(.60,2.55,.62,-.22,KF); kirlent(1.28,2.14,.60,-.95,KF); kirlent(-.52,2.57,.62,.25,HL,.33)
# --- masa
ZM=.734; R=.555
torna('masak',[(R-.012,0),(R-.003,-.004),(R,-.012),(R,-.042),(R-.006,-.048),(R-.10,-.055),(.10,-.060)],EB,(0,0,ZM),64); torna('altinm',[(R+.0005,-.018),(R+.004,-.020),(R+.004,-.034),(R+.0005,-.036)],AL,(0,0,ZM),64)
P=[((R-.012)*math.cos(2*pi*i/64),(R-.012)*math.sin(2*pi*i/64)) for i in range(64)]; mesh('masa',[(x,y,ZM) for x,y in P],[tuple(range(64))],MU,uv=[(.5+x/(R-.012)*.476,.5+y/(R-.012)*.476) for x,y in P])
V=[];F=[];n=96
for z,r in((.12,.135),(.60,.115),(.64,.135),(.675,.20)):
    for i in range(n): a=2*pi*i/n; q=r*(1-.085*(abs(math.sin(a*8))**.6 if r<.15 else .3)); V.append((q*math.cos(a),q*math.sin(a),z))
for j in range(3):
    for i in range(n): F.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i))
mesh('masak',V,F,MA,og=.6)
for r,z0,z1 in((.34,0,.035),(.285,.035,.065),(.225,.065,.095),(.17,.095,.125)): torna('masak',[(r,z0),(r,z1-.004),(r-.004,z1),(.05,z1)],EB,(0,0,0),48); torna('altinm',[(r+.0005,z1-.016),(r+.003,z1-.014),(r+.003,z1-.006),(r+.0005,z1-.004)],AL,(0,0,0),48)
for z in(.135,.60): torna('altinm',[(.12,z-.008),(.142,z-.006),(.142,z+.006),(.11,z+.008)],AL,(0,0,0),48)
# --- koltuk: kanalli fici koltuk
def koltuk(x0,y0,rz):
    M=Matrix.Translation((x0,y0,0))@Matrix.Rotation(rz,4,'Z'); bz=len(NES)
    NK=15; DZ=.285; RA=.338; TOP=2*DZ+pi*RA; nn=NK*10; V=[];F=[];U=[]
    def yol(t):
        q=t*TOP
        if q<DZ: return Vector((RA,-DZ+q)),Vector((1,0))
        if q>TOP-DZ: return Vector((-RA,-(q-(TOP-DZ)))),Vector((-1,0))
        a=(q-DZ)/RA; return Vector((RA*math.cos(a),RA*math.sin(a))),Vector((math.cos(a),math.sin(a)))
    kes=[(.275,.30),(.272,.46),(.276,.62),(.290,.78),(.315,.90),(.345,.955),(.378,.95),(.398,.90),(.405,.70),(.400,.40),(.392,.12)]
    for i in range(nn+1):
        t=i/nn; p,nr_=yol(t); o_=abs(2*t-1); H=.80-.22*max(0,(o_-.15)/.85)**1.25; kn=abs(math.sin(pi*NK*t))**.55; uc=min(1,min(t,1-t)/.03)
        for j,(r,h) in enumerate(kes):
            b=.028*(kn-1); rr=r-b if j<5 else r+b*(.5 if j<8 else 0); rr=(rr-.338)*(.5+.5*uc**.5); c=p+nr_*rr; V.append((c.x,c.y,h*H if h>.14 else .10)); U.append((t*3.2,j*.10))
    m=len(kes)
    for i in range(nn):
        for j in range(m-1): k=i*m+j; F.append((k,k+1,k+m+1,k+m))
    F.append(tuple(range(m))); F.append(tuple(nn*m+j for j in range(m))); yumusak('koltuk',V,F,KF,U,True)
    V=[];F=[];U=[]; nr,na=10,48
    for s in(1,-1):
        for j in range(nr+1):
            q=j/nr; e=max(0,1-q**7)**.45
            for i in range(na):
                a=2*pi*i/na; x=math.cos(a); y=math.sin(a); k=1/max(abs(x)**3+abs(y)**3,1e-6)**(1/3) if y<0 else 1; V.append((x*k*.262*q,y*k*(.262 if y>0 else .315)*q,.385+s*.075*e+(.012*(1-q*q) if s>0 else 0))); U.append((x*q*.6,y*q*.6))
    n=(nr+1)*na
    for s in(0,1):
        for j in range(nr):
            for i in range(na): a=s*n+j*na+i; b=s*n+j*na+(i+1)%na; F.append((a,a+na,b+na,b) if s==0 else (a,b,b+na,a+na))
    yumusak('koltuk',V,F,KF,U)
    na=40; P=[tuple(yol(i/na)[0]+yol(i/na)[1]*.05) for i in range(na+1)]; nP=len(P)
    o=mesh('koltuka',[(x,y,z) for z in(.03,.115) for x,y in P],[(i,(i+1)%nP,nP+(i+1)%nP,nP+i) for i in range(nP)]+[tuple(range(nP,2*nP))],EB); b=bmesh.new(); b.from_mesh(o.data); bmesh.ops.recalc_face_normals(b,faces=b.faces[:]); b.to_mesh(o.data); b.free()
    mesh('altink',[(x*1.012,y*1.012,z) for z in(.090,.104) for x,y in P],[(i,(i+1)%nP,nP+(i+1)%nP,nP+i) for i in range(nP)],AL)
    yastik4('koltuk',[(-.285,-.262,.115),(.285,-.262,.115),(.285,-.262,.35),(-.285,-.262,.35)],.05,KF)
    for o in NES[bz:]: o.matrix_world=M@o.matrix_world
koltuk(0,.99,0); koltuk(0,-1.02,pi)
# --- sehpalar, masa lambalari, kalla zambaklari
def sehpa(x,y,r=.21,h=.56):
    torna('masak',[(r-.006,0),(r,-.006),(r,-.024),(r-.008,-.030),(.03,-.034)],EB,(x,y,h),40); torna('masak',[(0.001,0),(r-.006,0)],EB,(x,y,h),40); torna('altinm',[(r+.0005,-.008),(r+.003,-.010),(r+.003,-.019),(r+.0005,-.021)],AL,(x,y,h),40)
    torna('altinm',[(.016,.03),(.016,h-.03)],AL,(x,y,0),20); torna('masak',[(.15,0),(.15,.016),(.12,.022),(.12,.034),(.08,.040),(.08,.052),(.02,.056)],EB,(x,y,0),40)
def masalamba(x,y,z):
    torna('altinl',[(.075,0),(.075,.010),(.058,.016),(.058,.026),(.040,.032),(.012,.040),(.010,.20),(.022,.215),(.010,.23),(.008,.30)],AL,(x,y,z),32); torna('cam',[(.130,.235),(.138,.245),(.134,.285),(.112,.335),(.070,.372),(.020,.385)],BZ,(x,y,z),40,uvk=(5,1)); torna('altinl',[(.022,.383),(.018,.395),(.006,.405),(.010,.418),(.0001,.428)],AL,(x,y,z),20); LAM.append(['masa',x,y,z+.29,1])
sehpa(-1.42,1.42); masalamba(-1.42,1.42,.56); sehpa(1.42,1.42); masalamba(1.42,1.42,.56)
def kalla(x,y,z,yat,don,h):
    M=Matrix.Translation((x,y,z))@Matrix.Rotation(don,4,'Z'); bz=len(NES); n=12; P=[Vector((yat*h*(i/n)**2,0,h*i/n)) for i in range(n+1)]; V=[];F=[]
    for p in P:
        for k in range(7): a=2*pi*k/7; V.append(p+Vector((.0045*math.cos(a),.0045*math.sin(a),0)))
    for i in range(n):
        for k in range(7): F.append((i*7+k,i*7+(k+1)%7,(i+1)*7+(k+1)%7,(i+1)*7+k))
    mesh('kalla',V,F,YS_,duz=False); d=(P[-1]-P[-2]).normalized(); T=Matrix.Translation(P[-1])@d.to_track_quat('Z','Y').to_matrix().to_4x4()
    V=[];F=[];nu,nv=20,10
    for j in range(nv+1):
        q=j/nv
        for i in range(nu+1):
            a=-pi*1.12+2*pi*1.12*i/nu; uc=(1+math.cos(a))/2; r=.006+.044*q**1.9+.020*q**4*uc; zz=.095*q+.050*q**2*uc-.016*q**5; V.append(T@Vector((r*math.cos(a)*(1+.02*i/nu),r*math.sin(a)*(1+.10*i/nu),zz)))
    for j in range(nv):
        for i in range(nu): a=j*(nu+1)+i; F.append((a,a+1,a+nu+2,a+nu+1))
    o=mesh('kalla',V,F,BEYC,duz=False); s=o.modifiers.new('s','SOLIDIFY'); s.thickness=.0016
    V=[];F=[]
    for j in range(7):
        q=j/6; r=.0055*(1-q**4)+.0002
        for k in range(8): a=2*pi*k/8; V.append(T@Vector((r*math.cos(a),r*math.sin(a),.015+.075*q)))
    for j in range(6):
        for k in range(8): F.append((j*8+k,j*8+(k+1)%8,(j+1)*8+(k+1)%8,(j+1)*8+k))
    mesh('kalla',V,F,SR,duz=False)
    for o in NES[bz:]: o.matrix_world=M
def vazo(x,y,z,s=1):
    torna('krom',[(.001,.0),(.050*s,.0),(.052*s,.012),(.040*s,.018),(.046*s,.05),(.062*s,.15),(.070*s,.23),(.066*s,.245),(.060*s,.24),(.05*s,.15)],EB,(x,y,z),32)
    for a,r in((.05,.047),(.15,.063),(.20,.0675),(.232,.0705)): torna('altinm',[(r*s-.002,a-.005),(r*s+.002,a-.004),(r*s+.002,a+.004),(r*s-.002,a+.005)],AL,(x,y,z),32)
for x,y,r in((-.40,-.19,.6),(.40,.19,-2.5)):
    torna('porselen',[(.0001,.003),(.036,.003),(.062,.013),(.066,.016),(.062,.0165),(.036,.008),(.0001,.008)],PO,(x,y,ZM),40); torna('altinm',[(.063,.0155),(.0668,.0165),(.063,.0175)],AL,(x,y,ZM),40)
    torna('porselen',[(.020,.008),(.021,.012),(.032,.030),(.038,.058),(.0395,.062),(.0375,.061),(.031,.032),(.001,.016)],PO,(x,y,ZM),36); torna('altinm',[(.0380,.0615),(.0398,.0635),(.0376,.0632)],AL,(x,y,ZM),36); torna('kahve',[(0.0001,.052),(.0355,.052)],KH,(x,y,ZM),36)
    bpy.ops.mesh.primitive_torus_add(major_radius=.0145,minor_radius=.0028,major_segments=20,minor_segments=8,location=(x+.047*math.cos(r),y+.047*math.sin(r),ZM+.038),rotation=(pi/2,0,r)); o=bpy.context.object; o.name='porselen'; o.data.materials.append(PO); NES.append(o); bpy.ops.object.shade_smooth()
vazo(-1.50,1.27,.56,.9)
for i in range(7): a=i*2.4; r_=.015+.008*i**.5; kalla(-1.50+r_*math.cos(a),1.27+r_*math.sin(a),.72,.22+.10*(i%3),a,.22+.05*random.random())
yukle('binoculars',(1.34,1.30,.56),.85,2.2,kirp=.4)
# --- perdeler
def perde(f,s0,s1,yon):
    V=[];F=[];n=34;h=16
    for j in range(h+1):
        t=j/h; z=.72+t*(2.39-.72); b=1-.55*math.exp(-((z-1.16)/.26)**2)-.10*(1-t)
        for i in range(n+1): u=i/n; s=(s0+(s1-s0)*u*b) if yon>0 else (s1-(s1-s0)*(1-u)*b); V.append(f(s,z,.055+.020*math.sin(u*pi*2*4.5+z)*(.5+.5*b)))
    for j in range(h):
        for i in range(n): a=j*(n+1)+i; F.append((a,a+1,a+n+2,a+n+1))
    o=mesh('perde',V,F,LC,duz=False,og=.5); ic_=Vector(f(0,0,1))-Vector(f(0,0,0))
    if sum(p.normal.dot(ic_) for p in o.data.polygons)<0: o.data.flip_normals()
    s=s0+(s1-s0)*.22 if yon>0 else s1-(s1-s0)*.22; blk('altinc',f,s-(s1-s0)*.26,s+(s1-s0)*.26,.028,.085,1.105,1.135,AL,.006)
for f,g in((SOL,lambda y:y-YF),(SAG,lambda y:YS-y)):
    for y in PY:
        c=g(y); perde(f,c-PW-.07,c-PW+.16,1); perde(f,c+PW-.16,c+PW+.07,-1); blk('perdek',f,c-PW-.10,c+PW+.10,.0,.10,2.355,2.40,EB,.008); blk('altinc',f,c-PW-.10,c+PW+.10,.10,.104,2.362,2.372,AL,0)
# --- disarisi
ZG=-1.15
mesh('kar',[(-160,-60,ZG),(160,-60,ZG),(160,400,ZG),(-160,400,ZG)],[(0,1,2,3)],KA,og=7)
for s in(-1,1):
    o=mesh('kar',[(s*a,y,ZG+z) for y in(-60,400) for a,z in((1.7,.02),(2.6,.22),(5,.35),(9,0))],[(0,1,5,4),(1,2,6,5),(2,3,7,6)],KA,og=5,duz=False)
    if o.data.polygons[0].normal.z<0: o.data.flip_normals()
    kutu('ray',s*.72-.035,s*.72+.035,YS+BD+.2,400,ZG+.05,ZG+.17,DM)
for i in range(170): y=YS+BD+.5+i*.62; kutu('travers',-1.25,1.25,y,y+.24,ZG-.02,ZG+.055,TR)
from struct import unpack as _u
dw,dh=_u('>II',open(O+'h/dag_d.png','rb').read(24)[16:24]); FG=40; RR=390; GZ=1.45; zalt=GZ+RR*math.tan(math.radians(-4.2)); zh=RR*math.radians(FG)*dh/(dw/2); V=[];F=[];uv=[]; n=110
for i in range(n+1): a=math.radians(-110+i*2); V+=[(RR*math.sin(a),RR*math.cos(a),zalt),(RR*math.sin(a),RR*math.cos(a),zalt+zh)]
ua=lambda a:(a+31+FG/2)/(2*FG)
for i in range(n): a0=-110+i*2; a1=a0+2; F.append((2*i,2*i+2,2*i+3,2*i+1)); uv+=[(ua(a0),0),(ua(a1),0),(ua(a1),1),(ua(a0),1)]
o=mesh('dag',V,F,DG)
for i,c in enumerate(uv): o.data.uv_layers[0].data[i].uv=c
random.seed(5); EN=[]
for i in range(3): w_,h_=unpack('>II',open(O+'h/agac%d.png'%i,'rb').read(24)[16:24]); EN.append(w_/h_)
def agac(x,y,h,i):
    w=h*EN[i]; d=Vector((1.5-x,-2.4-y,0)).normalized(); e=Vector((-d.y,d.x,0))*(1 if random.random()<.5 else -1); p=Vector((x,y,ZG-.15)); up=Vector((0,0,h)); mesh('agac',[p-e*w/2,p+e*w/2,p+e*w/2+up,p-e*w/2+up],[(0,1,2,3)],AG[i],uv=[(0,0),(1,0),(1,1),(0,1)])
for s in(-1,1):
    for k in range(420):
        y=random.uniform(-20,230); x=s*random.uniform(8,75); h=random.uniform(5,10)*(.7 if abs(x)<14 else 1); d=math.hypot(x-1.4,y+2.4); az=math.degrees(math.atan2(x-1.4,y+2.4)); el=(h-2.6)/d
        if -50<az<12 and el>.062 and random.random()>.03: continue
        if random.random()<.35 and d<60: continue
        agac(x,y,h,random.randrange(3))
for k in range(8): y=4+k*34; x=-4.6; kutu('direk',x-.09,x+.09,y-.09,y+.09,ZG,ZG+6.6,TR); kutu('direk',x-.8,x+.8,y-.05,y+.05,ZG+5.9,ZG+6.05,TR)
exec(open(K_+'tren_yil.py',encoding='utf8').read())
json.dump(LAM,open(O+'lamba.json','w')); bpy.ops.wm.save_as_mainfile(filepath=O+'oda.blend'); print('nesne',len(NES))
