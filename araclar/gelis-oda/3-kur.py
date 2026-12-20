import bpy,math,random,os,sys
from mathutils import Vector,Matrix
O=os.path.dirname(os.path.abspath(__file__)).replace('\\','/')+'/oda/'
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; col=sc.collection
random.seed(11)
def img(p,nc=False):
    i=bpy.data.images.load(O+p,check_existing=True); 
    if nc: i.colorspace_settings.name='Non-Color'
    return i
def mal(ad,d=None,n=None,r=None,arm=None,renk=(.8,.8,.8),ro=.6,me=0,ns=1,em=None,ems=0):
    m=bpy.data.materials.new(ad); m.use_nodes=True; t=m.node_tree; b=t.nodes['Principled BSDF']; L=t.links.new
    def tx(p,nc): q=t.nodes.new('ShaderNodeTexImage'); q.image=img(p,nc); return q
    b.inputs['Base Color'].default_value=(*renk,1); b.inputs['Roughness'].default_value=ro; b.inputs['Metallic'].default_value=me
    if d: L(tx(d,False).outputs[0],b.inputs['Base Color'])
    if n: q=t.nodes.new('ShaderNodeNormalMap'); q.inputs[0].default_value=ns; L(tx(n,True).outputs[0],q.inputs[1]); L(q.outputs[0],b.inputs['Normal'])
    if r: L(tx(r,True).outputs[0],b.inputs['Roughness'])
    if arm: s=t.nodes.new('ShaderNodeSeparateColor'); L(tx(arm,True).outputs[0],s.inputs[0]); L(s.outputs[1],b.inputs['Roughness']); L(s.outputs[2],b.inputs['Metallic'])
    if em: b.inputs['Emission Color'].default_value=(*em,1); b.inputs['Emission Strength'].default_value=ems
    return m
A=mal('ahsap','h/ahsap_d.png','t/european_walnut_veneer_04_nor_gl.jpg',ro=.34,ns=.5)
PK=mal('parke','t/herringbone_parquet_Diffuse.jpg','t/herringbone_parquet_nor_gl.jpg','t/herringbone_parquet_Rough.jpg')
HL=mal('hali','h/hali_d.png',ro=.95); KG=mal('kagit','h/kagit_d.png','t/floral_jacquard_nor_gl.jpg',ro=.7,ns=.6)
MR=mal('mermer','t/marble_01_Diffuse.jpg',r='t/marble_01_Rough.jpg'); TG=mal('tugla','t/brick_wall_04_Diffuse.jpg','t/brick_wall_04_nor_gl.jpg','t/brick_wall_04_Rough.jpg')
SV=mal('siva',renk=(.62,.56,.46),ro=.9); AL=mal('altin',renk=(.72,.45,.16),ro=.32,me=1); DM=mal('demir',renk=(.02,.02,.022),ro=.5,me=.6)
KF=mal('kadife',renk=(.11,.012,.018),ro=.95); KT=mal('kitap','h/kitap_d.png',arm='h/kitap_a.png'); SF=mal('sayfa',renk=(.55,.45,.30),ro=.9)
OD=mal('odun','t/bark_brown_01_Diffuse.jpg','t/bark_brown_01_nor_gl.jpg',ro=.9); TB=mal('tablo','h/tablo_d.png',ro=.45); CAY=mal('caysivi',renk=(.20,.045,.006),ro=.04)
GC=mal('gece',renk=(0,0,0),em=(.10,.20,.48),ems=1.1); KOR=mal('kor',renk=(.05,.02,.01),em=(1,.22,.03),ems=9)
NES=[]
def mesh(ad,V,F,m,uv=None,duz=True,og=1.2,donus=False):
    me=bpy.data.meshes.new(ad); me.from_pydata(V,[],F); me.materials.append(m); me.validate(); me.update(); u=me.uv_layers.new(name='UVMap')
    for p in me.polygons:
        n=p.normal; k=max(range(3),key=lambda i:abs(n[i]))
        for li in p.loop_indices:
            if uv: u.data[li].uv=uv[li]; continue
            x,y,z=me.vertices[me.loops[li].vertex_index].co
            a=(y,z) if k==0 else (x,z) if k==1 else (x,y)
            if donus: a=(a[1],a[0])
            u.data[li].uv=(a[0]/og,a[1]/og)
        p.use_smooth=not duz
    o=bpy.data.objects.new(ad,me); col.objects.link(o); NES.append(o); return o
def yonelt(o,yon):
    me=o.data; y=Vector(yon); t=sum(p.normal.dot(y)*p.area for p in me.polygons)
    if t<0: me.flip_normals()
    return o
def kutu(ad,x0,x1,y0,y1,z0,z1,m,pah=.0,og=1.2,yon=None):
    V=[(x,y,z) for z in(z0,z1) for y in(y0,y1) for x in(x0,x1)]
    F=[(0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)]
    if yon is None: yon=(z1-z0)>max(x1-x0,y1-y0)    # ahşabın damarı uzun kenar boyunca
    o=mesh(ad,V,F,m,og=og,donus=yon)
    if pah:
        b=o.modifiers.new('b','BEVEL'); b.width=pah; b.segments=2; b.harden_normals=False
    return o
def profil(ad,P,x0,x1,m,eksen='x',ters=1,og=1.2,yer=(0,0)):
    """P: (çıkıntı,z) kesiti; duvar boyunca uzatılır. eksen x: duvar y=yer, çıkıntı -y yönü*ters"""
    V=[];F=[]
    for s in(x0,x1):
        for c,z in P: V.append((s,yer[0]-ters*c,z) if eksen=='x' else (yer[0]+ters*c,s,z))
    n=len(P)
    for i in range(n-1): F.append((i,i+1,n+i+1,n+i))
    return yonelt(mesh(ad,V,F,m,og=og),(0,-ters,-.2) if eksen=='x' else (ters,0,-.2))
X,YB,YF,ZT=2.9,3.0,-3.7,3.3
# zemin, halı, tavan
mesh('zemin',[(-X,YF,0),(X,YF,0),(X,YB,0),(-X,YB,0)],[(0,1,2,3)],PK,og=1.7)
hw,hh=1.16,1.64; o=kutu('hali',-hw,hw,-hh,hh,0.001,.016,HL)
for p in o.data.polygons:
    for li in p.loop_indices:
        x,y,z=o.data.vertices[o.data.loops[li].vertex_index].co; o.data.uv_layers[0].data[li].uv=((x+hw)/2/hw,(y+hh)/2/hh)
mesh('tavan',[(-X,YF,ZT),(-X,YB,ZT),(X,YB,ZT),(X,YF,ZT)],[(0,1,2,3)],SV)
for y in(-2.6,-.95,.95,2.3): kutu('kiris',-X,X,y-.09,y+.09,ZT-.16,ZT,A,.012)
for x in(-1.45,1.45): kutu('kiris',x-.07,x+.07,YF,YB,ZT-.12,ZT,A,.012)
# duvarlar
W=1.02
def duvar(ad,a,b,f,bos=None):
    """a..b boyunca; f(s,z,d)->konum (d: odaya doğru)"""
    def yuz(s0,s1,z0,z1,m,d=0,og=1.2,don=False): mesh(ad,[f(s0,z0,d),f(s1,z0,d),f(s1,z1,d),f(s0,z1,d)],[(0,1,2,3)],m,og=og,donus=don)
    par=[(a,b)] if not bos else [(a,bos[0]),(bos[1],b)]
    for s0,s1 in par: yuz(s0,s1,W,ZT,KG,og=.9); lambri(ad,s0,s1,f)
    if bos: yuz(bos[0],bos[1],bos[3],ZT,KG,og=.9); yuz(bos[0],bos[1],0,bos[2],A,don=True)
def blok(ad,f,s0,s1,d0,d1,z0,z1,m,pah=.006):
    p=f(s0,z0,d0); q=f(s1,z1,d1); lo=[min(p[i],q[i]) for i in range(3)]; hi=[max(p[i],q[i]) for i in range(3)]
    return kutu(ad,lo[0],hi[0],lo[1],hi[1],lo[2],hi[2],m,pah)
def lambri(ad,s0,s1,f):
    blok(ad,f,s0,s1,0,.02,0,W,A,0); blok(ad,f,s0,s1,0,.045,0,.15,A,.01); blok(ad,f,s0,s1,0,.04,W-.06,W-.015,A,.008); blok(ad,f,s0,s1,0,.065,W-.02,W+.012,A,.008)
    n=max(1,round((s1-s0)/.55)); g=(s1-s0)/n
    for i in range(n):
        u0,u1=s0+i*g+.06,s0+(i+1)*g-.06; z0,z1=.22,W-.13; t=.028
        for q in((u0,u1,z0,z0+t),(u0,u1,z1-t,z1),(u0,u0+t,z0,z1),(u1-t,u1,z0,z1)): blok(ad,f,q[0],q[1],.015,.042,q[2],q[3],A,.009)
        blok(ad,f,u0+.06,u1-.06,.015,.034,z0+.06,z1-.06,A,.012)
PEN=(-.35,1.15,.45,2.75)
duvar('dsol',YF,YB,lambda s,z,d:(-X+d,s,z),PEN)
duvar('dsag',YF,YB,lambda s,z,d:(X-d,s,z)); duvar('don',-X,X,lambda s,z,d:(s,YF+d,z)); duvar('darka',-X,X,lambda s,z,d:(s,YB-d,z))
K=[(0,ZT-.24),(.02,ZT-.24),(.03,ZT-.20),(.07,ZT-.15),(.10,ZT-.08),(.15,ZT-.05),(.16,ZT-.02),(.16,ZT)]
profil('kornis',K,-X,X,A,'x',1,yer=(YB,)); profil('kornis',K,YF,YB,A,'y',1,yer=(-X,)); profil('kornis',K,YF,YB,A,'y',-1,yer=(X,)); profil('kornis',K,-X,X,A,'x',-1,yer=(YF,))
# pencere
p0,p1,z0,z1=PEN
mesh('gece',[(-X-.16,p0,z0),(-X-.16,p1,z0),(-X-.16,p1,z1),(-X-.16,p0,z1)],[(0,1,2,3)],GC)
for a in((-X-.16,-X+.05,p0-.09,p0,z0-.05,z1+.09),(-X-.16,-X+.05,p1,p1+.09,z0-.05,z1+.09),(-X-.16,-X+.07,p0-.12,p1+.12,z1,z1+.12),(-X-.16,-X+.13,p0-.12,p1+.12,z0-.06,z0)): kutu('pencere',*a,A,.01)
for i in range(1,4): y=p0+(p1-p0)*i/4; kutu('pencere',-X-.13,-X-.09,y-.014-(.012 if i==2 else 0),y+.014+(.012 if i==2 else 0),z0,z1,A,.004)
for z in(.95,1.45,1.95,2.3): kutu('pencere',-X-.13,-X-.09,p0,p1,z-.013,z+.013,A,.004)
def perde(y0,y1,s):
    V=[];F=[];n=90;h=14
    for j in range(h+1):
        t=j/h; z=.02+t*2.92; b=1-.42*math.exp(-((z-1.15)/.35)**2)   # bağlı bel
        for i in range(n+1):
            u=i/n; yy=(y0+(y1-y0)*u*b) if s>0 else (y1-(y1-y0)*(1-u)*b); V.append((-X+.16+.045*math.sin(u*math.pi*2*7.5+.5*math.sin(z*2))*(.6+.4*b)+.012*math.sin(u*47+z*3),yy,z))
    for j in range(h):
        for i in range(n): a=j*(n+1)+i; F.append((a,a+1,a+n+2,a+n+1))
    o=mesh('perde',V,F,KF,duz=False,og=1); m=o.modifiers.new('s','SOLIDIFY'); m.thickness=.006
perde(p0-.50,p0+.22,1); perde(p1-.22,p1+.50,-1)
bpy.ops.mesh.primitive_cylinder_add(vertices=16,radius=.022,depth=2.9,location=(-X+.16,(p0+p1)/2,2.97),rotation=(math.pi/2,0,0)); o=bpy.context.object; o.data.materials.append(AL); NES.append(o)
for y in((p0+p1)/2-1.47,(p0+p1)/2+1.47):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=10,radius=.045,location=(-X+.16,y,2.97)); o=bpy.context.object; o.data.materials.append(AL); NES.append(o)
# şömine
yb=YB-.38; cw=1.0; ow,oh=.50,.80
for a in((-cw,-ow-.2),(ow+.2,cw)): kutu('baca',a[0],a[1],yb,YB,0,ZT-.1,A,0)
kutu('baca',-ow-.2,ow+.2,yb,YB,1.02,ZT-.1,A,0)
kutu('taban',-cw+.02,cw-.02,yb-.48,YB,0,.05,MR,.008,og=1.5)
for s in(-1,1):
    x0,x1=sorted((s*ow,s*(ow+.22))); kutu('somine',x0,x1,yb-.07,yb+.02,.05,oh+.02,MR,.008,og=1.5)
    kutu('somine',x0-.012,x1+.012,yb-.095,yb,.05,.20,MR,.008,og=1.5); kutu('somine',x0+.045,x1-.045,yb-.088,yb,.27,oh-.08,MR,.014,og=1.5)
kutu('somine',-ow-.22,ow+.22,yb-.07,yb+.02,oh,1.04,MR,.008,og=1.5); kutu('somine',-ow+.02,ow-.02,yb-.088,yb,oh+.05,.99,MR,.014,og=1.5)
profil('somine',[(0,1.02),(.09,1.02),(.10,1.045),(.14,1.07),(.17,1.10),(.17,1.12)],-ow-.30,ow+.30,MR,yer=(yb,),og=1.5)
kutu('raf',-ow-.36,ow+.36,yb-.23,yb+.02,1.115,1.16,MR,.012,og=1.5); ZR=1.16
ob=.36   # ocak içi
V=[(-ow,yb,.05),(ow,yb,.05),(ow-.1,yb+ob,.05),(-ow+.1,yb+ob,.05),(-ow,yb,oh),(ow,yb,oh),(ow-.1,yb+ob,oh),(-ow+.1,yb+ob,oh)]
mesh('ocak',V,[(0,1,2,3),(1,5,6,2),(3,2,6,7),(0,3,7,4),(4,7,6,5)],TG,og=.9)
for s in(-.3,-.1,.1,.3): kutu('izgara',s-.012,s+.012,yb+.03,yb+.30,.12,.145,DM)
for y in(.04,.28): kutu('izgara',-.36,.36,yb+y-.012,yb+y+.012,.10,.125,DM)
for s in(-.35,.35): kutu('izgara',s-.014,s+.014,yb+.02,yb+.05,.05,.34,DM)
for i,(x,y,z,r,u,d,e) in enumerate([(0,.10,.20,.052,.62,.1,0),(.02,.23,.19,.058,.58,-.14,0),(-.04,.17,.29,.045,.52,.35,.12),(.1,.14,.33,.036,.42,-.5,-.2)]):
    bpy.ops.mesh.primitive_cylinder_add(vertices=14,radius=r,depth=u,location=(x,yb+y,z),rotation=(0,math.pi/2+e,d)); o=bpy.context.object; o.data.materials.append(OD); NES.append(o); bpy.ops.object.shade_smooth_by_angle(angle=.8)
for i in range(46): x,y=random.uniform(-.3,.3),random.uniform(.05,.28); s=random.uniform(.012,.03); kutu('kor',x-s,x+s,yb+y-s,yb+y+s,.125,.125+s*1.3,KOR)
# tablo + altın çerçeve
def cerceve(cx,cz,w,h,y,kal,im):
    P=[(0,0),(.012,.030),(.035,.036),(.05,.022),(.065,.026),(.085,.052),(.10,.050),(.11,.0)]
    V=[];F=[];n=len(P)
    for ux,uz in((-1,-1),(1,-1),(1,1),(-1,1)):
        for d,c in P: V.append((cx+ux*(w/2+d*kal),y-c*kal,cz+uz*(h/2+d*kal)))
    for k in range(4):
        for i in range(n-1): a=k*n+i; b=(k+1)%4*n+i; F.append((a,b,b+1,a+1))
    yonelt(mesh('cerceve',V,F,AL,og=.5),(0,-1,0)); mesh('tablo',[(cx-w/2,y-.004,cz-h/2),(cx+w/2,y-.004,cz-h/2),(cx+w/2,y-.004,cz+h/2),(cx-w/2,y-.004,cz+h/2)],[(0,1,2,3)],im,uv=[(0,0),(1,0),(1,1),(0,1)])
cerceve(0,2.12,1.16,.852,yb-.005,1.25,TB)
# şömine yanı gömme kitaplık
def kitap(x,y,z,w,d,h,i,egik=0):
    V=[];F=[];uv=[];s=5
    for zz in(z,z+h):
        for k in range(s+1): t=-1+2*k/s; V.append((x+w/2+t*w/2,y-.35*w*(1-t*t),zz))
        V+= [(x+w,y+d,zz),(x,y+d,zz)]
    n=s+3; u0,v0=(i%8)/8,1-(i//8+1)/4
    for k in range(s): F.append((k,k+1,n+k+1,n+k)); uv+=[(u0+(k/s)*.125,v0+.002),(u0+((k+1)/s)*.125,v0+.002),(u0+((k+1)/s)*.125,v0+.248),(u0+(k/s)*.125,v0+.248)]
    for a,b in((s,s+1),(s+2,0)): F.append((a,b,n+b,n+a)); uv+=[(u0+.02,v0+.10),(u0+.03,v0+.10),(u0+.03,v0+.12),(u0+.02,v0+.12)]
    if egik:
        c,q=math.cos(egik),math.sin(egik); V=[(x+(a-x)*c+(e-z)*q,b,z+(e-z)*c-(a-x)*q) for a,b,e in V]
    o=mesh('kitap',V,F,KT,uv=uv)
    g=.004; zz=z+h-g
    if not egik: mesh('sayfa',[(x+g,y+g,zz),(x+w-g,y+g,zz),(x+w-g,y+d-g,zz),(x+g,y+d-g,zz)],[(0,1,2,3)],SF)
def kitaplik(x0,x1,yon):
    y0=YB-.33; kutu('kdolap',x0,x1,YB-.42,YB,0,.80,A,0); kutu('kdolap',x0,x1,YB-.45,YB,.80,.84,A,.010); kutu('kdolap',x0,x1,YB-.44,YB,0,.12,A,.01)
    n=2; g=(x1-x0)/n
    for i in range(n):
        u0,u1=x0+i*g+.04,x0+(i+1)*g-.04; yy=YB-.42
        for q in((u0,u1,.17,.21),(u0,u1,.72,.76),(u0,u0+.04,.17,.76),(u1-.04,u1,.17,.76)): kutu('kdolap',q[0],q[1],yy-.018,yy,q[2],q[3],A,.007)
        kutu('kdolap',u0+.075,u1-.075,yy-.014,yy,.245,.685,A,.012)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=10,ring_count=6,radius=.014,location=((u1-.02) if i==0 else (u0+.02),yy-.03,.47)); o=bpy.context.object; o.data.materials.append(AL); NES.append(o)
    kutu('karka',x0,x1,YB-.02,YB-.01,.84,2.85,A)
    for i in range(n+1): x=x0+i*g; a=.028; xa=min(max(x-a,x0),x1-2*a); kutu('kdikme',xa,xa+2*a,y0-.02,YB,.84,2.85,A,.006); kutu('kdikme',xa+.014,xa+2*a-.014,y0-.03,y0,.95,2.75,A,.005)
    kutu('kust',x0,x1,y0-.02,YB,2.78,ZT-.1,A,.0); profil('kust',[(0,2.80),(.02,2.80),(.03,2.84),(.07,2.88),(.075,2.92)],x0,x1,A,yer=(y0-.02,))
    R=[.84,1.20,1.54,1.88,2.20,2.50]
    for z in R[1:]: kutu('kraf',x0,x1,y0,YB-.01,z-.025,z,A,.004)
    sus=[]
    for ri,z in enumerate(R):
        ust=(R+[2.78])[ri+1]-.025
        for i in range(n):
            a,b=x0+i*g+.032,x0+(i+1)*g-.032; bosluk=(yon,ri,i) in SUS
            if bosluk: sus.append(((a+b)/2,z,SUS[(yon,ri,i)])); continue
            x=a+random.uniform(0,.02); cilt=0; ki=0
            while x<b-.02:
                if cilt<=0: cilt=random.choice([1,2,3,4,6]); ki=random.randrange(32); w=random.uniform(.024,.052); h=min(random.uniform(.20,.29),ust-z-.02); d=random.uniform(.17,.22)
                if x+w>b: break
                if random.random()<.035 and x+w+.09<b: kitap(x+.004,y0+.03,z,w,d,h*.96,ki,.16); x+=w+.06; cilt=0; continue
                kitap(x,y0+random.uniform(.015,.035),z,w-.001,d,h,ki); x+=w; cilt-=1
    return sus
SUS={(-1,1,1):'bust',(-1,3,0):'vazo',(1,1,0):'at',(1,3,1):'aslan',(-1,4,1):'pirinc',(1,0,1):'kadeh'}
S=kitaplik(-X,-cw,-1)+kitaplik(cw,X,1)
# modeller
def yukle(k,yer,olcek=1,ry=0,sec=None,d=None,arm=None,kirp=None):
    es=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=O+'m/'+k+'/'+k+'.gltf'); yeni=[o for o in bpy.data.objects if o not in es]; out=[]
    for o in yeni:
        if o.type!='MESH' or (sec and o.name.split('.')[0] not in sec): bpy.data.objects.remove(o); continue
        out.append(o)
    bpy.context.view_layer.update(); M=Matrix.Translation(Vector(yer))@Matrix.Rotation(ry,4,'Z')@Matrix.Scale(olcek,4)
    for o in out:
        w=o.matrix_world.copy(); 
        if sec: w.translation=Vector((0,0,w.translation.z if 'lid' in o.name else 0))
        o.parent=None; o.matrix_world=M@w; o['m']=k; NES.append(o)
        if kirp: q=o.modifiers.new('d','DECIMATE'); q.ratio=kirp
        for s in o.material_slots:
            if d: 
                for nn in s.material.node_tree.nodes:
                    if nn.type=='TEX_IMAGE' and 'diff' in nn.image.name: nn.image=img(d)
                    elif nn.type=='TEX_IMAGE' and 'arm' in nn.image.name and arm: nn.image=img(arm,True)
    return out
ZM=.734
yukle('round_wooden_table_01',(0,0,0),.7303)
yukle('GreenChair_01',(0,.80,.016),1,0,d='h/koltuk_d.png',arm='h/koltuk_a.png'); yukle('GreenChair_01',(0,-.86,.016),1,math.pi,d='h/koltuk_d.png',arm='h/koltuk_a.png')
yukle('Chandelier_03',(0,0,ZT),1.0,kirp=.6)
for x,y,r in((-.365,-.19,.7),(.365,.19,-2.4)):
    yukle('tea_set_01',(x,y,ZM),.95,0,['tea_set_01_saucer_circular_03']); yukle('tea_set_01',(x,y,ZM+.006),.95,r,['tea_set_01_cup_small_01'])
    bpy.ops.mesh.primitive_circle_add(vertices=28,radius=.0385,fill_type='NGON',location=(x,y,ZM+.058)); o=bpy.context.object; o.data.materials.append(CAY); NES.append(o)
yukle('tea_set_01',(-.40,.10,ZM),.85,2.2,['tea_set_01_teapot_01','tea_set_01_teapot_01_lid'],kirp=.7)
yukle('mantel_clock_01',(0,yb-.10,ZR),.82,0,kirp=.5)
bpy.context.view_layer.update()
def kutuboy(os):
    P=[o.matrix_world@Vector(c) for o in os for c in o.bound_box]; return [min(p[i] for p in P) for i in range(3)],[max(p[i] for p in P) for i in range(3)]
import json
es=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=O+'m/brass_candleholders/brass_candleholders.gltf'); bpy.context.view_layer.update()
for o in [o for o in bpy.data.objects if o not in es]: print('MUM',o.name,o.type,[round(v,3) for v in o.location],[round(v,3) for v in o.dimensions]); bpy.data.objects.remove(o)
print('SUS',S)
H={'bust':('marble_bust_01',.30),'vazo':('antique_ceramic_vase_01',.27),'at':('horse_head',.29),'aslan':('lion_head',.27),'pirinc':('brass_vase_03',.25),'kadeh':('brass_goblets',.22)}
for x,z,n in S:
    k,h=H[n]; os_=yukle(k,(0,0,0),1,0); bpy.context.view_layer.update(); lo,hi=kutuboy(os_); s=min(h/(hi[2]-lo[2]),.26/max(hi[1]-lo[1],.01)); M=Matrix.Translation((x,YB-.19,z))@Matrix.Scale(s,4)@Matrix.Translation((-(lo[0]+hi[0])/2,-(lo[1]+hi[1])/2,-lo[2]))
    for o in os_:
        o.matrix_world=M@o.matrix_world; t=sum(len(p.vertices)-2 for p in o.data.polygons)
        if t>5000: q=o.modifiers.new('d','DECIMATE'); q.ratio=5000/t
yukle('vintage_grandfather_clock_01',(X-.27,1.9,0),1,-math.pi/2)
bpy.ops.wm.save_as_mainfile(filepath=O+'oda.blend'); print('nesne',len(NES))
