import bpy,math,random,os,sys
from mathutils import Vector,Matrix
from mathutils.geometry import tessellate_polygon
K_=os.path.dirname(os.path.abspath(__file__)).replace('\\','/')+'/'; O=K_+'kosk/'
src=open(K_+'kur.py',encoding='utf8').read(); bas=src[:src.index("A=mal('ahsap'")].replace("+'/oda/'","+'/kosk/'"); exec(bas)
src2=src[src.index("NES=[]"):src.index("X,YB,YF,ZT=")]; exec(src2)
i0=src.index("def yukle("); exec(src[i0:src.index("ZM=.734")])
pi=math.pi; X,YB,YF,ZT=2.9,3.0,-3.7,3.75
CV=mal('ceviz','h/ceviz_d.png',ro=.38); PK=mal('doseme','t/laminate_floor_02_Diffuse.jpg','t/laminate_floor_02_nor_gl.jpg','t/laminate_floor_02_Rough.jpg'); HL=mal('hali','h/hali_d.png','h/hali_n.png',ro=.95)
CY=mal('yildiz','h/yildiz_d.png',ro=.13); CI=mal('yildizik','h/yildizik_d.png',ro=.13); CC=mal('cinar','h/cinar_d.png',ro=.13); CZ=mal('vazo','h/vazo_d.png',ro=.13); CB=mal('bordur','h/bordur_d.png',ro=.13)
KP=mal('kapak','h/kapak_d.png','h/kapak_n.png',arm='h/kakma_a.png',ns=.8); KA=mal('kakma','h/kakma_d.png','h/kakma_n.png',arm='h/kakma_a.png',ns=.8); TV=mal('tavan','h/tavan_d.png','h/tavan_n.png',arm='h/tavan_a.png',ns=.9); KL=mal('kalem','h/kalem_d.png',ro=.85); SV=mal('siva','h/siva_d.png',ro=.9)
RV=mal('revzen','h/revzen_d.png',ro=.3); MU=mal('masaust','h/masaust_d.png',arm='h/masaust_a.png'); CT=mal('cintemani','h/cintemani_d.png',ro=.92); KF=mal('kadife',renk=(.015,.15,.18),ro=.95); MR=mal('mermer','h/mermer_d.png',r='t/marble_01_Rough.jpg')
AL=mal('altin',renk=(.80,.52,.20),ro=.26,me=1); FN=mal('fener','h/fener_d.png',ro=.3); CAY=mal('cay',renk=(.30,.045,.004),ro=.04); PO=mal('porselen',renk=(.82,.80,.76),ro=.12); KI=mal('kirmizi',renk=(.45,.012,.015),ro=.45); YS=mal('yesil',renk=(.06,.16,.04),ro=.55)
TG=mal('is',renk=(.035,.028,.024),ro=.95); OD=mal('odun',renk=(.10,.055,.03),ro=.9); KOR=mal('kor',renk=(.05,.02,.01),em=(1,.22,.03),ems=9)
BG=mal('bogaz','h/bogaz_d.png'); 
t=BG.node_tree; b=t.nodes['Principled BSDF']; q=[n for n in t.nodes if n.type=='TEX_IMAGE'][0]; t.links.new(q.outputs[0],b.inputs['Emission Color']); b.inputs['Base Color'].default_value=(0,0,0,1); [t.links.remove(l) for l in list(b.inputs['Base Color'].links)]; b.inputs['Emission Strength'].default_value=2.0
for m_,s in((RV,1.9),(FN,3.6)):
    t=m_.node_tree; b=t.nodes['Principled BSDF']; q=[n for n in t.nodes if n.type=='TEX_IMAGE'][0]; t.links.new(q.outputs[0],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=s
def torna(ad,P,m,yer=(0,0,0),seg=32,duz=False,don=0,uvk=(1,1),yay=2*pi):
    V=[];F=[];uv=[]; L=[0]; n=len(P)
    for a,b in zip(P,P[1:]): L.append(L[-1]+math.dist(a,b))
    for r,z in P:
        for s in range(seg+1): a=don+yay*s/seg; V.append((yer[0]+r*math.cos(a),yer[1]+r*math.sin(a),yer[2]+z))
    for i in range(n-1):
        for s in range(seg): a=i*(seg+1)+s; F.append((a,a+1,a+seg+2,a+seg+1)); uv+=[(s/seg*uvk[0],L[i]/L[-1]*uvk[1]),((s+1)/seg*uvk[0],L[i]/L[-1]*uvk[1]),((s+1)/seg*uvk[0],L[i+1]/L[-1]*uvk[1]),(s/seg*uvk[0],L[i+1]/L[-1]*uvk[1])]
    o=mesh(ad,V,F,m,uv=None,duz=duz); u=o.data.uv_layers[0].data
    if len(u)==len(uv):
        for i,c in enumerate(uv): u[i].uv=c
    c=Vector((yer[0],yer[1],0)); t=0
    for p in o.data.polygons: d=p.center-c; d.z=0; t+=p.normal.dot(d.normalized())*p.area if d.length>1e-5 else 0
    if t<0: o.data.flip_normals()
    return o
def kemer(c,w,z0,zs,zt,n=14,k=.30):
    R=1+k; h=math.sqrt(R*R-k*k); a1=math.acos(k/R); P=[(c-w,z0),(c+w,z0)]
    for i in range(n+1): a=a1*i/n; P.append((c+w*(R*math.cos(a)-k),zs+(zt-zs)*R*math.sin(a)/h))
    for i in range(n-1,-1,-1): a=a1*i/n; P.append((c-w*(R*math.cos(a)-k),zs+(zt-zs)*R*math.sin(a)/h))
    return P
def levha(ad,dis,delik,m,f,d=0,og=1.,uvf=None):
    """duvar düzleminde delikli levha; f(s,z,d)->konum"""
    L=[dis]+delik; T=tessellate_polygon([[Vector((a,b,0)) for a,b in q] for q in L]); D=[p for q in L for p in q]
    V=[f(a,b,d) for a,b in D]; o=mesh(ad,V,[tuple(t) for t in T],m); me=o.data; me.update(); ic=Vector(f(0,0,1))-Vector(f(0,0,0))
    for p in me.polygons:
        if p.normal.dot(ic)<0: p.flip()
    me.update(); uvf=uvf or (lambda s,z:(s/og,z/og))
    for p in me.polygons:
        for li in p.loop_indices: me.uv_layers[0].data[li].uv=uvf(*D[me.loops[li].vertex_index])
    return o
def soveler(ad,P,f,d0,d1,m,og=.8,kapali=True,ters=False):
    """kemer kenarından derine inen yüzey"""
    n=len(P); V=[f(a,b,d) for d in(d0,d1) for a,b in P]; F=[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n if kapali else n-1)]
    o=mesh(ad,V,F,m,og=og); me=o.data; cx=sum(a for a,b in P)/n; cz=sum(b for a,b in P)/n; C=Vector(f(cx,cz,(d0+d1)/2))
    for p in me.polygons:
        w=(C-p.center); 
        if (p.normal.dot(w)<0)!=ters: p.flip()
    me.update(); return o
def pervaz(ad,c,w,z0,zs,zt,g,f,d,m,alt=False):
    """kemer çevresinde kabartma çerçeve: g genişlik, d çıkıntı"""
    ic=kemer(c,w,z0,zs,zt)[1:]+[(c-w,z0)]; dis=kemer(c,w+g,z0,zs,zt+g*1.15)[1:]+[(c-w-g,z0)]; n=len(ic); V=[];F=[]
    for a,b in zip(ic,dis):
        m1=(a[0]*.7+b[0]*.3,a[1]*.7+b[1]*.3); m2=(a[0]*.3+b[0]*.7,a[1]*.3+b[1]*.7); V+= [f(*a,0),f(*a,d*.7),f(*m1,d),f(*m2,d),f(*b,d*.6),f(*b,0)]
    for i in range(n-1):
        for j in range(5): k=i*6+j; F.append((k,k+1,k+7,k+6))
    o=mesh(ad,V,F,m,og=.8); me=o.data; ic_=Vector(f(0,0,1))-Vector(f(0,0,0))
    t=sum(p.normal.dot(ic_)*p.area for p in me.polygons)
    if t<0: me.flip_normals()
    return o
def serit(ad,s0,s1,z0,z1,f,d,m,rep,dik=False):
    """bordür: boyuna tekrar"""
    n=max(1,round((z1-z0 if dik else s1-s0)/rep)); uv=None
    uv=[(0,0),(0,1),(n,1),(n,0)] if dik else [(0,0),(n,0),(n,1),(0,1)]
    o=mesh(ad,[f(s0,z0,d),f(s1,z0,d),f(s1,z1,d),f(s0,z1,d)],[(0,1,2,3)],m); u=o.data.uv_layers[0].data; me=o.data
    for li,c in enumerate(uv): u[li].uv=c
    ic=Vector(f(0,0,1))-Vector(f(0,0,0))
    if me.polygons[0].normal.dot(ic)<0: me.flip_normals()
    return o
def pano(ad,s0,s1,z0,z1,f,d,m,uv=((0,0),(1,0),(1,1),(0,1))):
    o=mesh(ad,[f(s0,z0,d),f(s1,z0,d),f(s1,z1,d),f(s0,z1,d)],[(0,1,2,3)],m); me=o.data
    for li,c in enumerate(uv): me.uv_layers[0].data[li].uv=c
    ic=Vector(f(0,0,1))-Vector(f(0,0,0))
    if me.polygons[0].normal.dot(ic)<0: me.flip_normals()
    return o
def blk(ad,f,s0,s1,d0,d1,z0,z1,m,pah=.006,og=1.2):
    p=f(s0,z0,d0); q=f(s1,z1,d1); lo=[min(p[i],q[i]) for i in range(3)]; hi=[max(p[i],q[i]) for i in range(3)]; return kutu(ad,lo[0],hi[0],lo[1],hi[1],lo[2],hi[2],m,pah,og)
FA=lambda s,z,d:(s,YB-d,z); FS=lambda s,z,d:(-X+d,s,z); FR=lambda s,z,d:(X-d,s,z); FO=lambda s,z,d:(s,YF+d,z)
# --- zemin, halı, tavan
mesh('zemin',[(-X,YF,0),(X,YF,0),(X,YB,0),(-X,YB,0)],[(0,1,2,3)],PK,og=1.6)
hw,hh=1.42,2.73; hy=-.55; o=kutu('hali',-hw,hw,hy-hh,hy+hh,.001,.016,HL)
for p in o.data.polygons:
    for li in p.loop_indices: x,y,z=o.data.vertices[o.data.loops[li].vertex_index].co; o.data.uv_layers[0].data[li].uv=((x+hw)/2/hw,(y-hy+hh)/2/hh)
mesh('tavan',[(-X,YF,ZT),(-X,YB,ZT),(X,YB,ZT),(X,YF,ZT)],[(0,1,2,3)],TV,og=1.45)
for a in((-X,X,YF,YF+.22),(-X,X,YB-.22,YB),(-X,-X+.22,YF,YB),(X-.22,X,YF,YB)): kutu('tkiris',a[0],a[1],a[2],a[3],ZT-.10,ZT,CV,.012)
for a in((-X+.22,X-.22,YF+.22,YF+.25),(-X+.22,X-.22,YB-.25,YB-.22),(-X+.22,-X+.25,YF+.22,YB-.22),(X-.25,X-.22,YF+.22,YB-.22)): kutu('taltin',a[0],a[1],a[2],a[3],ZT-.045,ZT,AL,.008)
# tavan göbeği
torna('gobek',[(1.00,0),(1.0,-.05),(.97,-.075),(.92,-.08),(.90,-.05),(.88,-.04)],CV,(0,0,ZT),16,True,pi/16,(8,1)); torna('gobeka',[(.88,-.04),(.87,-.055),(.85,-.055),(.84,-.035)],AL,(0,0,ZT),16,True,pi/16)
torna('gobeki',[(.50,-.05),(.48,-.07),(.44,-.07),(.40,-.05)],CV,(0,0,ZT),16,True,pi/16,(8,1)); GB=levha('gobeki',[(.85*math.cos(pi/16+i*pi/8),.85*math.sin(pi/16+i*pi/8)) for i in range(16)],[],KP,lambda s,z,d:(s,z,ZT-.042-d),og=1.16,uvf=lambda s,z:(s/1.16+.625,z/1.16+.625))
for r in(.46,.13): torna('gobeka',[(r+.02,-.065),(r+.01,-.10),(r-.01,-.10),(r-.02,-.065)],AL,(0,0,ZT),32)
# --- duvar üstü: kalem işi + küçük revzen pencereler, bordür kuşağı, korniş
ZC=2.62
def duvar(f,a,b,P,R,cini=CI,og=.94,PN=[]):
    levha('duvar',[(a,0),(b,0),(b,ZC),(a,ZC)],[kemer(*p) for p in P],SV,f,og=1.4); blk_=[]
    # süpürgelik: kemer boşluklarını atlayarak
    D_=sorted((c-w-.0,c+w+.0) for c,w,z,*_ in P if z<.2); x=a
    for p,q in D_+[(b,b)]:
        if p-x>.02: blk('supur',f,x,p,0,.03,0,.14,MR,.008,og=1.4)
        x=q
    for s0,s1,z0,z1 in PN:
        g=.085; n0,n1,m0,m1=s0+g,s1-g,z0+g,z1-g; pano('cini',n0,n1,m0,m1,f,.012,cini,((n0/og,m0/og),(n1/og,m0/og),(n1/og,m1/og),(n0/og,m1/og)))
        serit('cbord',s0,s1,z0,m0,f,.013,CB,.227); serit('cbord',s0,s1,m1,z1,f,.013,CB,.227); serit('cbord',s0,n0,m0,m1,f,.0125,CB,.227,True); serit('cbord',n1,s1,m0,m1,f,.0125,CB,.227,True)
        for q in((s0-.014,s1+.014,z0-.014,z0),(s0-.014,s1+.014,z1,z1+.014),(s0-.014,s0,z0,z1),(s1,s1+.014,z0,z1)): blk('saltin',f,q[0],q[1],0,.020,q[2],q[3],AL,.003)
    rk=[kemer(c,.30,2.86,3.14,3.40) for c in R]; levha('ust',[(a,ZC+.16),(b,ZC+.16),(b,ZT),(a,ZT)],rk,SV,f,og=1.4)
    serit('kusak',a,b,ZC,ZC+.16,f,.012,CB,.43); blk('silme',f,a,b,0,.035,ZC+.155,ZC+.195,CV,.008); blk('silme',f,a,b,0,.028,ZC-.03,ZC+.005,CV,.006); blk('saltin',f,a,b,0,.018,ZC-.045,ZC-.03,AL,.004)
    for c,q in zip(R,rk):
        soveler('sove',q,f,0,-.14,SV); n=pano('revzen',c-.31,c+.31,2.85,3.41,f,-.13,RV,((0,0),(1,0),(1,.5),(0,.5))); pervaz('rpervaz',c,.30,2.86,3.14,3.40,.045,f,.022,AL); blk('silme',f,c-.36,c+.36,0,.035,2.82,2.86,CV,.006)
    for z0,z1,d in((ZT-.20,ZT-.10,.06),(ZT-.24,ZT-.20,.035)): blk('korn',f,a,b,0,d,z0,z1,CV,.01)
    blk('saltin',f,a,b,0,.045,ZT-.255,ZT-.24,AL,.004)
# --- ARKA: üç büyük pencere, altında sedir
PX=[-1.80,0,1.80]; PW=.66; ZP=(.98,1.86,2.46)
duvar(FA,-X,X,[(c,PW,*ZP) for c in PX],PX)
for c in PX:
    pass
for c in PX:
    q=kemer(c,PW,*ZP); soveler('sove',q,FA,0,-.26,MR); pervaz('pervaz',c,PW,*ZP,.085,FA,.04,MR); blk('denizlik',FA,c-PW-.10,c+PW+.10,-.26,.10,ZP[0]-.05,ZP[0],MR,.012,og=1.4)
    for s in(-1,1): blk('dograma',FA,c+s*(PW-.02)-.028,c+s*(PW-.02)+.028,-.20,-.14,ZP[0],ZP[1],CV,.006)
    blk('dograma',FA,c-.022,c+.022,-.19,-.15,ZP[0],ZP[2],CV,.006)
    blk('dograma',FA,c-PW,c+PW,-.20,-.14,ZP[0],ZP[0]+.055,CV,.006); blk('dograma',FA,c-PW,c+PW,-.195,-.145,ZP[1]-.025,ZP[1]+.025,CV,.006); blk('dograma',FA,c-PW,c+PW,-.18,-.155,1.42,1.445,CV,.004)
    for i in(-1,1): blk('dograma',FA,c+i*PW/2-.009,c+i*PW/2+.009,-.18,-.155,ZP[0],ZP[1]+.42,CV,.004)
# pencereler arası vazolu çini pano
for c in(-.90,.90):
    w=.205; pano('pano',c-w,c+w,1.42,1.42+2*w*2048/1268*1.0,FA,.012,CZ)
# sedir
sd=.80; kutu('sedir',-X,X,YB-sd+.06,YB,0,.30,CV,0)
for i in range(8): x0=-X+i*2*X/8; kutu('sedirk',x0+.03,x0+2*X/8-.03,YB-sd+.045,YB-sd+.06,.07,.25,KP,.0,og=1.0); 
kutu('sedir',-X,X,YB-sd+.03,YB-sd+.07,.0,.05,CV,.008); kutu('saltin',-X,X,YB-sd+.035,YB-sd+.06,.275,.295,AL,.004)
def yastik(ad,cx,cy,cz,w,d,h,m,rx=0,rz=0,uv=1.,sis=.5,nx=20,ny=12):
    """yumuşak yastık: süperelips kabartma"""
    V=[];F=[]; U=[]
    for s in(1,-1):
        for j in range(ny+1):
            for i in range(nx+1):
                u,v=2*i/nx-1,2*j/ny-1; e=max(0,(1-abs(u)**5))**.45*max(0,(1-abs(v)**5))**.45
                kr=1-.035*(abs(u)*abs(v))**2; V.append((u*w/2*kr*(1-.02*(1-abs(v))),v*d/2*kr,s*h/2*e*(1+.05*math.sin(u*3.1+cx*7)*math.cos(v*2.3)))); U.append(((u+1)/2*w/uv,(v+1)/2*d/uv))
    n=(nx+1)*(ny+1)
    for s in(0,1):
        for j in range(ny):
            for i in range(nx): a=s*n+j*(nx+1)+i; q=(a,a+1,a+nx+2,a+nx+1); F.append(q if s==0 else q[::-1])
    me=bpy.data.meshes.new(ad); me.from_pydata(V,[],F); me.materials.append(m); ul=me.uv_layers.new(name='UVMap')
    for l in me.loops: ul.data[l.index].uv=U[l.vertex_index]
    for p in me.polygons: p.use_smooth=True
    o=bpy.data.objects.new(ad,me); col.objects.link(o); o.matrix_world=Matrix.Translation((cx,cy,cz))@Matrix.Rotation(rz,4,'Z')@Matrix.Rotation(rx,4,'X'); NES.append(o); o['yum']=1; return o
for i in range(3): yastik('minder',-X+(i+.5)*2*X/3,YB-sd/2+.02,.375,2*X/3-.015,sd-.05,.19,KF,nx=40,ny=16)
for i in range(6): yastik('sirt',-X+(i+.5)*2*X/6,YB-.13,.665,2*X/6-.03,.42,.20,CT,math.radians(78),0,uv=.62)
for x,y,rz,m in((-2.45,YB-.36,.35,CT),(-.52,YB-.37,-.12,KF),(.95,YB-.36,.22,CT),(2.40,YB-.38,-.4,KF)): yastik('kirlent',x,y,.62,.42,.40,.15,m,math.radians(62),rz,uv=.5)
# --- SOL: çini ocak (yaşmaklı), iki yanda kakma dolap kapağı
OC=.10; duvar(FS,YF,YB,[(OC,.46,.0,.78,1.10),(-1.75,.42,.10,1.55,1.98),(1.62,.40,.10,1.55,1.98)],[-2.75,-1.75,1.62,2.5],PN=[(-3.2,-2.36,.24,2.42),(-1.16,-.72,.24,2.42),(.92,1.05+.0,.24,.25) if 0 else (2.10,2.92,.24,2.42)])
def dolap(f,c,w,z0,zs,zt):
    q=kemer(c,w,z0,zs,zt); soveler('sove',q,f,0,-.07,CV); pervaz('kpervaz',c,w,z0,zs,zt,.075,f,.035,CV); levha('kapak',q,[],KP,f,-.055,og=.84)
    blk('kapakd',f,c-.018,c+.018,-.055,-.025,z0,zt-.03,CV,.005); blk('kapakd',f,c-w,c+w,-.055,-.03,zs-.02,zs+.02,CV,.005)
    for s in(-1,1): p=f(c+s*.06,1.02,-.03); bpy.ops.mesh.primitive_torus_add(major_radius=.035,minor_radius=.006,major_segments=20,minor_segments=8,location=p,rotation=(0,pi/2,0)); o=bpy.context.object; o.data.materials.append(AL); NES.append(o); bpy.ops.object.shade_smooth()
dolap(FS,-1.75,.42,.10,1.55,1.98); dolap(FS,1.62,.40,.10,1.55,1.98)
def ocak(f,c):
    q=kemer(c,.46,0,.78,1.10); P=q[1:]+[q[0]]; soveler('ocak',P,f,0,-.34,TG,kapali=False); levha('ocak',q,[],TG,f,-.34); pervaz('ocakm',c,.46,0,.78,1.10,.15,f,.09,MR)
    pf=lambda s,z,d:f(s,z,d)
    # mermer tabla (yarım sekizgen) ve külah
    def yarim(ad,P,m,uvk): 
        V=[];F=[];uv=[];n=8; L=[0]
        for a,b in zip(P,P[1:]): L.append(L[-1]+math.dist(a,b))
        for r,z in P:
            for i in range(n+1): a=pi*i/n; V.append(f(c+r*math.cos(a)*1.05,z,r*math.sin(a)*.80))
        for j in range(len(P)-1):
            for i in range(n): k=j*(n+1)+i; F.append((k,k+1,k+n+2,k+n+1)); uv+=[(i/n*uvk[0],L[j]/L[-1]*uvk[1]),((i+1)/n*uvk[0],L[j]/L[-1]*uvk[1]),((i+1)/n*uvk[0],L[j+1]/L[-1]*uvk[1]),(i/n*uvk[0],L[j+1]/L[-1]*uvk[1])]
        o=mesh(ad,V,F,m); [setattr(o.data.uv_layers[0].data[i],'uv',e) for i,e in enumerate(uv)]; C=Vector(f(c,0,0)); t=0
        for p in o.data.polygons: d=p.center-C; d.z=0; t+=p.normal.dot(d)*p.area
        if t<0: o.data.flip_normals()
        return o
    yarim('ocakm',[(.0,1.24),(.60,1.24),(.66,1.27),(.70,1.33),(.70,1.38),(.665,1.40)],MR,(2,1)); yarim('ocakk',[(.65,1.40),(.655,1.56)],CB,(5,1)); yarim('saltin',[(.655,1.56),(.685,1.575),(.655,1.595)],AL,(1,1))
    yarim('ocakk',[(.65,1.595),(.60,1.75),(.47,2.05),(.32,2.33),(.17,2.58),(.10,2.72)],SV,(2,2)); yarim('ocakk',[(.606,1.752),(.478,2.052)],CI,(3,.5)); yarim('saltin',[(.608,1.748),(.618,1.755),(.604,1.765)],AL,(1,1)); yarim('saltin',[(.482,2.046),(.492,2.053),(.474,2.064)],AL,(1,1)); yarim('saltin',[(.10,2.70),(.135,2.73),(.10,2.77),(.075,2.79),(.10,2.83),(.05,2.90),(.012,3.02),(.0,3.04)],AL,(1,1))
    blk('taban',f,c-.72,c+.72,-.34,.52,0,.05,MR,.010,og=1.5)
ocak(FS,OC); xb=-X
for i,(x,y,z,r,u,d,e) in enumerate([(-.06,0,.13,.048,.52,pi/2+.1,0),(-.17,.02,.12,.052,.50,pi/2-.14,0),(-.12,-.04,.22,.040,.45,pi/2+.35,.12),(-.10,.1,.26,.032,.36,pi/2-.5,-.2)]):
    bpy.ops.mesh.primitive_cylinder_add(vertices=14,radius=r,depth=u,location=(xb+x,OC+y,z),rotation=(0,pi/2+e,d)); o=bpy.context.object; o.data.materials.append(OD); NES.append(o); bpy.ops.object.shade_smooth_by_angle(angle=.8)
for i in range(40): y,x=random.uniform(-.26,.26),random.uniform(-.26,-.02); s=random.uniform(.012,.028); kutu('kor',xb+x-s,xb+x+s,OC+y-s,OC+y+s,.05,.05+s*1.3,KOR)
# --- SAĞ: ortada büyük kakma kapı, yanlarda nişler
duvar(FR,YF,YB,[(.10,.62,.0,1.78,2.32),(-1.45,.36,.80,1.62,2.02),(1.55,.36,.80,1.62,2.02)],[-2.6,-1.45,.10,1.55],cini=CI,PN=[(-3.2,-2.0,.24,2.42),(-.94,-.66,.24,2.42) if 0 else (2.08,2.92,.24,2.42)])
q=kemer(.10,.62,0,1.78,2.32); soveler('sove',q,FR,0,-.10,MR); pervaz('pervaz',.10,.62,0,1.78,2.32,.11,FR,.05,MR); levha('kapak',q,[],KP,FR,-.085,og=1.24,uvf=lambda s,z:((s-.10)/1.24+.5,z/1.24)); blk('kapakd',FR,.08,.12,-.085,-.045,0,2.30,CV,.006)
for z in(.03,.90,1.75): blk('kapakd',FR,-.50,.70,-.085,-.055,z,z+.06,CV,.006)
SUS=[]
for c in(-1.45,1.55):
    q=kemer(c,.36,.80,1.62,2.02); soveler('nis',q,FR,0,-.24,SV); levha('nis',q,[],KL,FR,-.24,og=.5); pervaz('pervaz',c,.36,.80,1.62,2.02,.06,FR,.035,MR); blk('nisraf',FR,c-.42,c+.42,-.24,.06,.765,.80,MR,.008,og=1.4); blk('nisraf',FR,c-.36,c+.36,-.24,-.02,1.385,1.405,CV,.004)
# --- ÖN duvar (yalnız yansımada)
duvar(FO,-X,X,[],[-1.8,0,1.8])
for c in(-1.9,0,1.9): pano('pano',c-.62,c+.62,1.05,2.29,FO,.012,CC)
# --- MASA: sekizgen, sedef kakmalı
ZM=.734
def sekiz(ap,don=pi/8): R=ap/math.cos(pi/8); return [(R*math.cos(don+i*pi/4),R*math.sin(don+i*pi/4)) for i in range(8)]
def masa(x0,y0,zt,ap,kal,govde,m_ust,uv_ap,rz=0,cep=.60):
    M=Matrix.Translation((x0,y0,0))@Matrix.Rotation(rz,4,'Z'); bz=len(NES)
    P=[(ap-.010,zt),(ap-.002,zt-.004),(ap,zt-.010),(ap,zt-kal*.55),(ap-.010,zt-kal*.72),(ap-.022,zt-kal),(govde,zt-kal)]
    V=[];F=[]
    for a,z in P: V+=[(x,y,z) for x,y in sekiz(a)]
    o=mesh('masak',V,[(j*8+(i+1)%8,j*8+i,(j+1)*8+i,(j+1)*8+(i+1)%8) for j in range(len(P)-1) for i in range(8)],CV,og=1.)
    for p in o.data.polygons:
        d=p.center.copy(); d.z=0
        if p.normal.dot(d.normalized()+Vector((0,0,.0)))<-.05: p.flip()
    Q=sekiz(ap-.010); mesh('masa',[(x,y,zt) for x,y in Q],[tuple(range(8))],m_ust,uv=[(.5+x/uv_ap/2,.5+y/uv_ap/2) for x,y in Q])
    # sekiz yan yüz: kemerli ayak boşluğu
    S=sekiz(govde); zu=zt-kal
    for i in range(8):
        A,B=Vector((*S[i],0)),Vector((*S[(i+1)%8],0)); e=(B-A); w=e.length; e.normalize(); nr=Vector((A.x+B.x,A.y+B.y,0)).normalized()
        f=lambda s,z,d,A=A,e=e,nr=nr:tuple(A+e*s+nr*d+Vector((0,0,z))); kw=w*cep/2; K_=kemer(w/2,kw,0,zu*.40,zu*.66)
        dis=[(0,0),(w/2-kw,0)]+K_[:1:-1]+[(w/2+kw,0),(w,0),(w,zu),(0,zu)]; dis=[p for j,p in enumerate(dis) if j==0 or math.dist(p,dis[j-1])>1e-5]
        levha('masay',dis,[],KA,f,0,og=w*1.02/1*1.0,uvf=lambda s,z,w=w:(s/w*.5+.0,z/w*.5)); levha('masai',[(a,b) for a,b in dis],[],CV,lambda s,z,d,f=f:f(s,z,-.018-d),0)
        soveler('masak',K_[2:],f,0,-.018,CV,kapali=False)
        for s in(0,w): p=f(s,0,0); kutu('masak',p[0]-.010,p[0]+.010,p[1]-.010,p[1]+.010,0,zu,CV,.004)
        blk2=[f(0,zu-.03,.0),f(w,zu-.03,.0),f(w,zu-.03,.010),f(0,zu-.03,.010),f(0,zu,.0),f(w,zu,.0),f(w,zu,.014),f(0,zu,.014)]; mesh('saltin',blk2,[(3,2,6,7),(0,1,2,3)],AL)
    for o in NES[bz:]: o.matrix_world=M@o.matrix_world
masa(0,0,ZM,.515,.045,.375,MU,.58)
masa(-1.62,1.72,.50,.23,.022,.175,KA,.46,pi/8); masa(1.72,1.62,.50,.23,.022,.175,KA,.46,0)
# --- koltuklar
yukle('ArmChair_01',(0,.97,.016),1,0,d='h/koltuk_d.png',arm='h/koltuk_a.png'); yukle('ArmChair_01',(0,-1.0,.016),1,pi,d='h/koltuk_d.png',arm='h/koltuk_a.png')
# --- ince belli çay bardakları
for x,y in((-.375,-.17),(.375,.17)):
    torna('porselen',[(0,.002),(.030,.002),(.052,.010),(.056,.014),(.052,.0135),(.030,.006),(0,.006)],PO,(x,y,ZM),40); torna('saltin',[(.0545,.0125),(.0568,.0148),(.0545,.0152)],AL,(x,y,ZM),40)
    torna('cay',[(0,.008),(.0195,.009),(.0225,.016),(.0215,.026),(.0165,.040),(.0155,.048),(.0185,.062),(.0215,.074),(.0,.074)],CAY,(x,y,ZM),32); torna('saltin',[(.0219,.0745),(.0226,.0775),(.0221,.0800),(.0213,.0775)],AL,(x,y,ZM),32); torna('saltin',[(.0155,.0435),(.0163,.0455),(.0155,.0475)],AL,(x,y,ZM),32)
# --- sehpalar üstü
yukle('brass_vase_02',(-1.62,1.72,.50),.72,.8); yukle('carved_wooden_plate',(1.72,1.62,.50),1.15); 
for i,(dx,dy,dz,r) in enumerate([(-.055,.02,.015,.4),(.05,.045,.015,2.1),(.02,-.06,.015,4.),(.005,.005,.085,1.)]): yukle('food_pomegranate_01',(1.72+dx,1.62+dy,.50+dz),.85,r,kirp=.5)
def lale(x,y,z,h,yat,don,m):
    c=Matrix.Translation((x,y,z))@Matrix.Rotation(don,4,'Z')@Matrix.Rotation(yat,4,'Y'); bz=len(NES); torna('lale',[(.0035,0),(.003,h*.5),(.0035,h)],YS,(0,0,0),8)
    for k in range(6):
        V=[];F=[];a0=k*pi/3; rr=1 if k%2 else .9
        for j in range(9):
            t=j/8; r=(.0045+.030*math.sin(min(1,t*1.25)*pi/2)*(1-.42*t**3))*rr; w_=.024*math.sin(pi*(t*.86+.07))**.8*(1-t**6); 
            for i in(-2,-1,0,1,2): a=a0+i/2*w_/max(r,.012); V.append((r*math.cos(a)*(1-.04*i*i/4),r*math.sin(a),h+.088*t))
        for j in range(8):
            for i in range(4): q=j*5+i; F.append((q,q+1,q+6,q+5))
        o=mesh('lale',V,F,m,duz=False); s=o.modifiers.new('s','SOLIDIFY'); s.thickness=.0015
    for k in range(2):
        V=[];F=[];a0=1+k*2.9
        for j in range(9):
            t=j/8; r=.006+.07*t**1.6; zz=h*.95*t*(1-.14*t); w_=.016*math.sin(pi*(t*.9+.08)); d=(math.cos(a0),math.sin(a0)); 
            for i in(-1,0,1): V.append((d[0]*r-d[1]*w_*i,d[1]*r+d[0]*w_*i,zz+(.004 if i else 0)))
        for j in range(8):
            for i in(0,1): q=j*3+i; F.append((q,q+1,q+4,q+3))
        o=mesh('lale',V,F,YS,duz=False); s=o.modifiers.new('s','SOLIDIFY'); s.thickness=.0015
    for o in NES[bz:]: o.matrix_world=c
NX=X-.0+.10
yukle('antique_ceramic_vase_01',(NX,1.55,1.405),.80,kirp=.5); yukle('brass_vase_01',(NX,1.43,.80),.62,kirp=.35); yukle('brass_vase_04',(NX,1.68,.80),1.2)
yukle('brass_vase_02',(NX,-1.45,1.405),.8); yukle('antique_ceramic_vase_01',(NX,-1.50,.80),.75,kirp=.5)
# ocağın yanında büyük vazoda laleler (sol köşe, sedir önü)
yukle('antique_ceramic_vase_01',(-2.42,2.42-.42,0),1.15,kirp=.8)
for i in range(13): a=i*2.4; r=.018+.042*math.sqrt(i/13); lale(-2.42+r*math.cos(a),2.0+r*math.sin(a),.40,.24+.07*random.random(),.10+.36*(r/.06)*random.uniform(.6,1),a,KI)
# --- fenerler: ortada büyük, çevresinde altı küçük
import json; FEN=[]
def fener(x,y,z,s,seg=8):
    """z: gövde merkezi. pirinç iskelet + renkli cam"""
    L=lambda P:[(r*s,h*s) for r,h in P]
    torna('cam',L([(.060,-.115),(.098,-.075),(.105,0),(.098,.075),(.060,.115)]),FN,(x,y,z),seg,True,pi/seg,(seg/2,1.6))
    torna('fenera',L([(.0,-.185),(.010,-.18),(.014,-.165),(.006,-.15),(.016,-.14),(.050,-.128),(.066,-.118),(.064,-.108)]),AL,(x,y,z),24); torna('fenera',L([(.064,.108),(.074,.114),(.072,.126),(.066,.150),(.048,.185),(.026,.205),(.012,.212),(.010,.232),(.018,.242),(.010,.256),(.0,.258)]),AL,(x,y,z),24)
    for i in range(seg):
        a=pi/seg+i*2*pi/seg; V=[];F=[]
        for r,h in L([(.060,-.115),(.098,-.075),(.105,0),(.098,.075),(.060,.115)]):
            for da,dr in((-.05,0),(0,.007*s),(.05,0)): V.append((x+(r+dr)*math.cos(a+da),y+(r+dr)*math.sin(a+da),z+h))
        for j in range(4):
            for k in(0,1): q=j*3+k; F.append((q,q+1,q+4,q+3))
        o=mesh('fenera',V,F,AL); t=sum(p.normal.dot(Vector((math.cos(a),math.sin(a),0)))*p.area for p in o.data.polygons)
        if t<0: o.data.flip_normals()
    bpy.ops.mesh.primitive_cylinder_add(vertices=6,radius=.0035,depth=ZT-.08-(z+.255*s),location=(x,y,(ZT-.08+z+.255*s)/2)); o=bpy.context.object; o.data.materials.append(AL); NES.append(o); FEN.append([x,y,z,s])
fener(0,0,2.52,1.75)
for i in range(6): a=i*pi/3+.3; fener(.46*math.cos(a),.46*math.sin(a),2.66+(.20 if i%2 else 0),.92)
for x in(-.90,.90): fener(x,YB-.42,2.36,1.05)
fener(-2.35,-1.0,2.35,1.1); fener(2.35,-.75,2.35,1.1)
json.dump(FEN,open(O+'fener.json','w'))
# --- dışarısı
D=YB+6.5; pw=9.8; w=pw*2.12; h=pw*2/3; zh=1.62; xs=-8.5; mesh('bogaz',[(xs,D,zh-h*.345),(xs+w,D,zh-h*.345),(xs+w,D,zh+h*.655),(xs,D,zh+h*.655)],[(0,1,2,3)],BG,uv=[(0,0),(1,0),(1,1),(0,1)])
bpy.ops.wm.save_as_mainfile(filepath=O+'oda.blend'); print('nesne',len(NES))
