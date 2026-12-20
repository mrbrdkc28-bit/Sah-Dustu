# Kütüphane taş seti: milimetre ölçüsünde (şah 95 mm). Çıktı: set/taslar.blend
import bpy,bmesh,math,os
from mathutils import Vector,Matrix
S=os.path.dirname(os.path.abspath(__file__)).replace('\\','/')+'/'; pi=math.pi
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
def mat(ad):
    m=bpy.data.materials.new(ad); m.use_nodes=True; return m
AH,PR,KE=mat('ahsap'),mat('pirinc'),mat('kece')
def profil(P):
    """P: ('L',r,z) doğru, ('Q',kr,kz,r,z) eğri, ('B',r,z) dışa yuvarlak boncuk, ('C',r,z) içe oluk, ('X',r,z) köşe kırık doğru"""
    o=[]; r,z=P[0][1:]; o.append((r,z))
    for c in P[1:]:
        if c[0]=='L': r,z=c[1:]; o.append((r,z))
        elif c[0]=='Q':
            a,b,r1,z1=c[1:5]; n=c[5] if len(c)>5 else 10
            for i in range(1,n+1): t=i/n; o.append(((1-t)**2*r+2*t*(1-t)*a+t*t*r1,(1-t)**2*z+2*t*(1-t)*b+t*t*z1))
            r,z=r1,z1
        else:
            r1,z1=c[1:3]; k=c[3] if len(c)>3 else 1.; m=Vector(((r+r1)/2,(z+z1)/2)); d=Vector((r1-r,z1-z)); L=d.length/2; e=d.normalized(); n=Vector((e.y,-e.x))*(1 if c[0]=='B' else -1)
            for i in range(1,7): t=pi*i/6; p=m-e*L*math.cos(t)+n*L*k*math.sin(t); o.append((p.x,p.y))
            r,z=r1,z1
    return o
def torna(ad,P,m,seg=48,sekil=None):
    pr=[]; 
    for p in profil(P):
        if not pr or math.hypot(p[0]-pr[-1][0],p[1]-pr[-1][1])>1e-4: pr.append(p)
    bm=bmesh.new(); uv=bm.loops.layers.uv.new('UV'); L=[0]
    for a,b in zip(pr,pr[1:]): L.append(L[-1]+math.hypot(b[0]-a[0],b[1]-a[1]))
    H=[]
    for r,z in pr:
        ring=[]
        for s in range(seg+1):
            a=2*pi*s/seg; rr,zz=(sekil(r,z,a) if sekil else (r,z)); ring.append(bm.verts.new((max(rr,1e-4)*math.cos(a),max(rr,1e-4)*math.sin(a),zz)))
        H.append(ring)
    for i in range(len(pr)-1):
        for s in range(seg):
            f=bm.faces.new((H[i][s],H[i][s+1],H[i+1][s+1],H[i+1][s])); f.smooth=True
            for l,(u,v) in zip(f.loops,((s,i),(s+1,i),(s+1,i+1),(s,i+1))): l[uv].uv=(u/seg,L[v]/L[-1])
    bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=2e-3)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    me=bpy.data.meshes.new(ad); bm.to_mesh(me); bm.free(); me.materials.append(m); o=bpy.data.objects.new(ad,me); sc.collection.objects.link(o); return o
def uygula(o):
    d=bpy.context.evaluated_depsgraph_get(); d.update(); me=bpy.data.meshes.new_from_object(o.evaluated_get(d)); o.modifiers.clear(); o.data=me; return o
def kes(o,k):
    m=o.modifiers.new('b','BOOLEAN'); m.object=k; m.operation='DIFFERENCE'; m.solver='EXACT'; uygula(o); bpy.data.objects.remove(k); return o
def blok(x,y,z,sx,sy,sz,rot=None):
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1); bmesh.ops.scale(bm,vec=(sx,sy,sz),verts=bm.verts)
    if rot is not None: bm.transform(rot)
    bmesh.ops.translate(bm,vec=(x,y,z),verts=bm.verts); me=bpy.data.meshes.new('k'); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new('k',me); sc.collection.objects.link(o); me.materials.append(AH); return o
def taban(R,h):
    """keçe + pirinç çember + çift kademeli taban. Gövdenin başlayacağı noktayı verir"""
    k=R/21
    return [torna('kece',[('L',0,0),('L',R-.5,0),('B',R-.5,1.2,.5),('L',0,1.2)],KE),
            torna('cember',[('L',R-1.6,1.2),('L',R-.1,1.2),('B',R-.1,3.0,.35),('L',R-1.6,3.0)],PR)], \
           [('L',R-1.2,2.9),('L',R-.5,3.1),('B',R-.5,7.6*k+1.2,.55),('L',R-1.7,7.8*k+1.2),('L',R-1.7,8.6*k+1.2),('Q',R-1.6,13.2*k+1.2,R*.66,14.6*k+1.2),('L',R*.655,15.3*k+1.2),('B',R*.60,17.6*k+1.2,.9)], 17.6*k+1.2
def yaka(r,z):
    """pirinç yaka halkası"""
    return torna('yaka',[('L',r-1.2,z),('L',r,z),('B',r,z+1.5,.9),('L',r-1.2,z+1.5)],PR)
def bitir(ad,L):
    for o in bpy.context.selected_objects: o.select_set(False)
    for o in L: o.select_set(True)
    bpy.context.view_layer.objects.active=L[0]; bpy.ops.object.join(); o=bpy.context.object; o.name=ad; o.data.name=ad
    bm=bmesh.new(); bm.from_mesh(o.data)
    for e in bm.edges: e.smooth=not(len(e.link_faces)==2 and e.calc_face_angle(0)>math.radians(38))
    for f in bm.faces: f.smooth=True
    bm.to_mesh(o.data); bm.free(); print('TAS',ad,[round(v,1) for v in o.dimensions],sum(len(p.vertices)-2 for p in o.data.polygons)); return o
# PİYON 50 mm
e,g,z=taban(15.5,50)
g+=[('Q',6.2,z+3.5,5.4,z+12.5,11),('Q',5.2,z+16,6.0,z+17)]; u=z+17
g+=[('L',9.0,u+.5),('B',8.8,u+2.6),('L',6.4,u+3.2),('L',5.4,u+3.4)]; y=u+3.4
R=8.1; c0=y+math.sqrt(R*R-25)-.2
g+=[('L',5.0,y+.2)]+[('L',R*math.sin(a),c0-R*math.cos(a)) for a in [math.asin(5.0/R)+(pi-math.asin(5.0/R))*i/14 for i in range(1,15)]]
bitir('p',e+[torna('g',g,AH)]+[yaka(7.0,u+2.8)])
# KALE 57 mm
e,g,z=taban(18.5,57)
g+=[('Q',9.6,z+4,8.9,z+15,11),('Q',8.8,z+19,10.6,z+21)]; u=z+21
ust=[('L',12.4,u+.4),('B',12.6,u+2.8,.8),('L',11.3,u+3.2),('Q',11.4,u+6,13.2,u+7.4),('L',13.6,u+16.4),('B',12.8,u+17.2,.5),('L',10.0,u+17.2),('L',9.6,u+11.6),('Q',5,u+12.6,0,u+12.8)]
o=torna('g',g+ust,AH)
for i in range(6):
    a=pi/6+i*pi/3; kes(o,blok(math.cos(a)*12,math.sin(a)*12,u+16.2,9,4.0,7.0,Matrix.Rotation(a,4,'Z')))
bitir('r',e+[o,yaka(12.5,u+2.7)])
# FİL 74 mm
e,g,z=taban(17.5,74)
g+=[('Q',6.6,z+5,5.9,z+21,12),('Q',5.8,z+27,7.0,z+29)]; u=z+29
g+=[('L',11.0,u+.4),('B',10.8,u+2.6),('L',8.0,u+3.2),('B',8.0,u+5.6,.8),('L',6.2,u+6.0)]; y=u+6
g+=[('Q',5.8,y+1.2,7.4,y+3.0),('Q',11.4,y+8.4,7.0,y+15.2,12),('Q',4.2,y+19.2,1.9,y+20.6)]
o=torna('g',g+[('L',0,y+20.9)],AH)
kes(o,blok(6.4,0,y+14.2,14,30,1.5,Matrix.Rotation(math.radians(-52),4,'Y')))
t=y+20.2; bitir('b',e+[o,yaka(9.0,u+2.9),torna('top',[('L',1.7,t),('L',1.9,t+.6)]+[('L',2.9*math.sin(a),t+3.0-2.9*math.cos(a)) for a in [.7+(pi-.7)*i/9 for i in range(1,10)]],PR,24)])
# VEZİR 88 mm
def govde(h,k=1.):
    e,g,z=taban(20.5 if h<90 else 21,h); u=z+(34 if h<90 else 37)
    g+=[('Q',8.0,z+6,6.9,u-9,13),('Q',6.7,u-2.5,8.2,u)]
    g+=[('L',13.2,u+.5),('B',13.0,u+3.0),('L',9.6,u+3.7),('B',9.6,u+6.3,.8),('L',7.6,u+6.9)]; return e,g,u
e,g,u=govde(88); y=u+6.9
Rm=12.6
g+=[('Q',7.4,y+8,Rm,y+17.6,11),('B',Rm-.9,y+18.8,.6),('L',Rm-2.4,y+17.4),('Q',Rm-4,y+15.8,Rm-5,y+15.6),('Q',6.6,y+20.4,2.2,y+21.2)]
def tac(r,zz,a):
    if zz>y+12 and r>Rm-3.6:
        w=min(1,(zz-y-12)/5.6); d=abs(math.sin(a*4.5)); return r*(1+.035*w*d),zz-2.5*w*(1-d)**1.6+.6*w*d
    return r,zz
o=torna('g',g+[('L',0,y+21.4)],AH,90,tac); t=y+20.9
bitir('q',e+[o,yaka(10.6,u+3.3),torna('top',[('L',2.0,t),('L',2.0,t+.7)]+[('L',3.3*math.sin(a),t+3.3-3.3*math.cos(a)) for a in [.65+(pi-.65)*i/9 for i in range(1,10)]],PR,24)])
# ŞAH 99 mm
e,g,u=govde(95); y=u+6.9
g+=[('Q',7.4,y+7,11.6,y+16.2,11),('B',11.4,y+18.4,.7),('L',10.4,y+18.8),('Q',8.6,y+22.4,3.2,y+23.4)]
o=torna('g',g+[('L',0,y+23.6)],AH); t=y+23.2
def hac():
    P=[]; n=10
    for q in range(4):
        a0=pi/2*q
        for (x,yy) in [(1.25,1.25),(1.75,3.0),(2.9,4.75),(2.5,5.15),(1.3,4.95),(0,4.9),(-1.3,4.95),(-2.5,5.15),(-2.9,4.75),(-1.75,3.0)][::-1]:
            P.append((x*math.cos(a0)+yy*math.sin(a0),yy*math.cos(a0)-x*math.sin(a0)))
    bm=bmesh.new(); v=[bm.verts.new((x,-1.0,z)) for x,z in P]; f=bm.faces.new(v); r=bmesh.ops.extrude_face_region(bm,geom=[f]); bmesh.ops.translate(bm,vec=(0,2.0,0),verts=[q for q in r['geom'] if isinstance(q,bmesh.types.BMVert)]); bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    bmesh.ops.bevel(bm,geom=[q for q in bm.edges if abs((q.verts[0].co-q.verts[1].co).y)<1e-4],offset=.32,segments=2,affect='EDGES',profile=.6); bmesh.ops.translate(bm,vec=(0,0,t+7.0),verts=bm.verts)
    bm.loops.layers.uv.new('UV'); me=bpy.data.meshes.new('hac'); bm.to_mesh(me); bm.free(); me.materials.append(PR); o=bpy.data.objects.new('hac',me); sc.collection.objects.link(o); return o
bitir('k',e+[o,yaka(10.6,u+3.3),torna('ayak',[('L',3.1,t),('B',3.0,t+1.3,.8),('Q',1.6,t+1.7,1.3,t+3.0),('L',0,t+3.1)],PR,24),hac()])
# AT 71 mm
bpy.ops.import_scene.gltf(filepath=S+'oda/m/horse_head/horse_head.gltf'); h=[o for o in bpy.context.selected_objects if o.type=='MESH'][0]
h.data.transform(h.matrix_world); h.parent=None; h.matrix_world=Matrix.Identity(4)
bm=bmesh.new(); bm.from_mesh(h.data)
seen=set(); par=[]
for v in bm.verts:
    if v in seen: continue
    st=[v]; seen.add(v); pc=[]
    while st:
        q=st.pop(); pc.append(q)
        for ed in q.link_edges:
            w=ed.other_vert(q)
            if w not in seen: seen.add(w); st.append(w)
    par.append(pc)
print('parca',[(len(p),round(min(v.co.z for v in p),3),round(max(v.co.z for v in p),3)) for p in par])
for p in par:
    if max(v.co.z for v in p)<.08: bmesh.ops.delete(bm,geom=p,context='VERTS')
bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5)
ZK=.212
bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(0,0,ZK),plane_no=(0,0,1),clear_inner=True)
SN={v for v in bm.verts if abs(v.co.z-ZK)<1e-5}
# başı boyuna doğru topla (satranç atı duruşu)
pv=Vector((0,-.055,.335))
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(max(0,min(1,(x-a)/(b-a))))
for v in bm.verts:
    d=v.co-pv; s=(-d.y*.80+d.z*.60)
    w=0 if v in SN else sm(-.03,.06,s); a=math.radians(26)*w; y,z=d.y,d.z
    v.co=pv+Vector((d.x,y*math.cos(a)-z*math.sin(a),y*math.sin(a)+z*math.cos(a)))
# sınır halkaları
be=[q for q in bm.edges if q.is_boundary and all(v in SN for v in q.verts)]; hal=[]; kal=set(be)
while kal:
    ed=kal.pop(); lo=[ed.verts[0],ed.verts[1]]
    while True:
        nx=[q for q in lo[-1].link_edges if q in kal]
        if not nx: break
        kal.discard(nx[0]); w=nx[0].other_vert(lo[-1])
        if w is lo[0]: break
        lo.append(w)
    hal.append(lo)
hal.sort(key=len,reverse=True); print('halka',[len(x) for x in hal]); lo=hal[0]
cx=sum(v.co.x for v in lo)/len(lo); cy=(min(v.co.y for v in lo)+max(v.co.y for v in lo))/2; print('kesit',cx,cy,max(v.co.x for v in lo)-min(v.co.x for v in lo),max(v.co.y for v in lo)-min(v.co.y for v in lo))
OL=158.; e,g,z=taban(18.5,71); ZB=z-1.0; UZ=17.0
for v in bm.verts: v.co=Vector(((v.co.x-cx)*OL*.92,(v.co.y-cy)*OL*.93,(v.co.z-ZK)*OL+ZB+UZ))
on=lo; N=12; org=[(v.co.copy()) for v in lo]; Rb=11.6
for i in range(1,N+1):
    t=i/N; yeni=[]; q=sm(0,1,t); bel=1-.10*math.sin(pi*t)
    for c in org:
        a=math.atan2(c.y,c.x); p=Vector((c.x,c.y,0)).lerp(Vector((math.cos(a)*Rb,math.sin(a)*Rb,0)),q)*bel; yeni.append(bm.verts.new((p.x,p.y,ZB+UZ*(1-t))))
    for j in range(len(on)): 
        k=(j+1)%len(on); bm.faces.new((on[j],on[k],yeni[k],yeni[j]))
    on=yeni
bmesh.ops.recalc_face_normals(bm,faces=bm.faces); me=bpy.data.meshes.new('at'); bm.to_mesh(me); bm.free(); bpy.data.objects.remove(h); me.materials.clear(); me.materials.append(AH)
for p in me.polygons: p.material_index=0
h=bpy.data.objects.new('at',me); sc.collection.objects.link(h)
g+=[('L',13.2,z+.1),('L',0,z+.4)]
bitir('n',[torna('g',g,AH),h]+e+[torna('yaka',[('L',12.2,z),('B',12.2,z+2.2,1.),('L',11.2,z+2.2)],PR)])
bpy.ops.wm.save_as_mainfile(filepath=S+'set/taslar.blend')
