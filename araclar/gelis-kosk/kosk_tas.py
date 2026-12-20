# Köşk taş seti (mm). Çıktı: kosk/set/taslar.blend
import os
K_=os.path.dirname(os.path.abspath(__file__)).replace('\\','/')+'/'; s=open(K_+'tas_kur.py',encoding='utf8').read(); exec(s[:s.index("# PİYON")].replace('range(1,7): t=pi*i/6','range(1,5): t=pi*i/4').replace("AH,PR,KE=mat('ahsap'),mat('pirinc'),mat('kece')","AH,PR,KE,KU=mat('govde'),mat('altin'),mat('kece'),mat('kusak')").replace("    me=bpy.data.meshes.new(ad); bm.to_mesh(me); bm.free(); me.materials.append(m); o=bpy","    if sum((f.normal.x*f.calc_center_median().x+f.normal.y*f.calc_center_median().y)*f.calc_area() for f in bm.faces)<0: bmesh.ops.reverse_faces(bm,faces=bm.faces[:])\n    me=bpy.data.meshes.new(ad); bm.to_mesh(me); bm.free(); me.materials.append(m); o=bpy"))
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(max(0,min(1,(x-a)/(b-a))))
def dilim(z0,z1,n,d,bur=0,yum=3.):
    """z0..z1 arası dışbükey dilimler; bur: milimetrede dönme"""
    def f(r,z,a):
        w=ss(z0,z0+yum,z)*(1-ss(z1-yum,z1,z)); return r*(1+d*.35*w-d*w*(1-abs(math.sin(n*(a+bur*(z-z0))/2)))**1.5),z
    return f
def kusakuv(o,n):
    for d in o.data.uv_layers[0].data: d.uv.x*=1   # doku şeridinde 8 tekrar hazır
    return o
def taban2(R,h=6.):
    """keçe, altın çember, çini kuşaklı ayak, kaval silme. Gövdenin başlayacağı z ve yarıçap döner"""
    z1=4.6; z2=z1+h; r1,r2=R-1.0,R-2.4
    L=[torna('kece',[('L',0,0),('L',R-.5,0),('B',R-.5,1.2,.5),('L',0,1.2)],KE),
       torna('cember',[('L',R-1.8,1.2),('L',R-.1,1.2),('B',R-.1,3.2,.45),('L',R-1.0,3.5),('B',r1,z1,.6),('L',r1-.6,z1)],PR,48),
       kusakuv(torna('kusak',[('L',r1-.2,z1),('Q',r1+.2,z1+h*.5,r2,z2,6)],KU,48),round(R/2.1)),
       torna('cember',[('L',r2-.5,z2-.1),('L',r2+.1,z2),('B',r2,z2+1.2,.8),('L',r2-1.6,z2+1.3)],PR,48)]
    return L,r2-1.0,z2+1.1
def bur(o,k,z0):
    for v in o.data.vertices:
        a=k*(v.co.z-z0); c,q=math.cos(a),math.sin(a); v.co.x,v.co.y=v.co.x*c-v.co.y*q,v.co.x*q+v.co.y*c
    return o
def halka(r,z,h=1.5,k=.9,seg=40): return torna('halka',[('L',r-1.4,z),('L',r,z),('B',r,z+h,k),('L',r-1.4,z+h)],PR,seg)
def damla(z,r,h,m=PR,seg=20,alt=.5):
    P=[('L',r*alt*.6,z)]+[('L',r*math.sin(pi*t)**.8*(1-.35*t)+.02,z+h*t) for t in [i/14 for i in range(2,14)]]+[('L',0,z+h)]; return torna('damla',P,m,seg)
SEG=72
# PİYON: küçük dilimli kubbe
L,r,z=taban2(15.5,4.6); u=z+18.5
L+=[torna('g',[('L',r,z),('Q',r*.62,z+3.2,5.6,z+12.5,12),('Q',5.0,z+16.5,6.2,u)],AH,SEG,dilim(z+.5,u-.5,12,.15)),halka(8.0,u,2.0),
    torna('g',[('L',5.4,u+1.9),('L',5.2,u+3.0),('Q',9.2,u+4.2,9.0,u+9.2,9),('Q',8.6,u+14.2,1.2,u+17.2,11),('L',0,u+17.4)],AH,SEG,dilim(u+3.2,u+17.5,12,.16)),damla(u+16.6,2.1,5.2)]
bitir('p',L)
# KALE: hisar burcu
L,r,z=taban2(18.5,6); u=z+25
g=torna('g',[('L',r,z),('Q',r*.80,z+3,r*.70,z+11,10),('L',r*.66,u-3),('Q',r*.68,u,r*.84,u+1.6,6),('L',r*.86,u+10.8),('B',r*.80,u+11.5,.5),('L',r*.62,u+11.5),('L',r*.60,u+6.6),('L',0,u+6.8)],AH,64)
for i in range(8):
    a=pi/8+i*pi/4; kes(g,blok(math.cos(a)*r*.8,math.sin(a)*r*.8,u+10.2,10,3.6,6.4,Matrix.Rotation(a,4,'Z')))
def nis(a,rd,z0,w,h,der):
    P=[(-w/2,0),(w/2,0)]+[(w/2*math.cos(pi/2*t)**.75,h*.62+h*.38*math.sin(pi/2*t)) for t in [i/6 for i in range(0,7)]]+[(-w/2*math.cos(pi/2*t)**.75,h*.62+h*.38*math.sin(pi/2*t)) for t in [i/6 for i in range(5,-1,-1)]]
    bm=bmesh.new(); v=[bm.verts.new((rd-der,x,zz)) for x,zz in P]; f=bm.faces.new(v); q=bmesh.ops.extrude_face_region(bm,geom=[f]); bmesh.ops.translate(bm,vec=(12,0,0),verts=[e for e in q['geom'] if isinstance(e,bmesh.types.BMVert)]); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.transform(Matrix.Rotation(a,4,'Z')); bmesh.ops.translate(bm,vec=(0,0,z0),verts=bm.verts)
    me=bpy.data.meshes.new('nis'); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new('nis',me); sc.collection.objects.link(o); me.materials.append(PR); return o
for i in range(4): kes(g,nis(i*pi/2+pi/4,r*.68,z+9.5,5.0,10.5,1.6))
for i in range(4):   # niş içi altın pencere
    a=i*pi/2+pi/4; o=nis(a,r*.68-11.1,z+10.0,3.6,9.4,1.6); L.append(o)
L+=[g,kusakuv(torna('kusak',[('L',r*.845,u+2.6),('L',r*.862,u+6.6)],KU,48),6),halka(r*.875,u+1.4,1.2),halka(r*.885,u+6.5,1.0)]
for o in L:
    if not o.data.uv_layers: o.data.uv_layers.new(name='UV')
bitir('r',L)
# FİL: sivri külah, burmalı dilim, eğik kesik
L,r,z=taban2(17.5,5.6); u=z+29
L+=[torna('g',[('L',r,z),('Q',r*.52,z+4.5,5.7,z+20,13),('Q',5.2,z+26,6.8,u)],AH,SEG,dilim(z+.5,u-.5,12,.15)),halka(10.2,u,2.1),torna('g',[('L',6.6,u+2),('L',6.6,u+4.0)],AH,48),halka(7.6,u+3.6,1.5)]; y=u+5
g=torna('g',[('L',5.6,y),('Q',10.6,y+3,9.6,y+9.5,10),('Q',8.2,y+17.5,1.5,y+25,14),('L',0,y+25.3)],AH,SEG,dilim(y+.8,y+25.5,12,.13)); bur(g,-.03,y)
kes(g,blok(7.0,0,y+14.4,14,30,1.7,Matrix.Rotation(math.radians(-50),4,'Y'))); L+=[g,damla(y+24.2,2.3,7.2)]
bitir('b',L)
def govde2(R,H):
    L,r,z=taban2(R,6.8); u=z+H
    L+=[torna('g',[('L',r,z),('Q',r*.52,z+5.5,6.9,u-10,14),('Q',6.4,u-3,8.2,u)],AH,SEG,dilim(z+.5,u-.5,14,.14)),halka(12.6,u,2.3),kusakuv(torna('kusak',[('L',10.4,u+2.2),('L',10.0,u+6.2)],KU,48),6),halka(10.9,u+6.1,1.4)]; return L,u+7.4
# VEZİR: lale
L,y=govde2(20.5,33)
def yaprak(ic):
    """6 yapraklı lale: kadeh yüzeyi, ağız kenarı uçlanır"""
    P=[('L',7.4,y),('Q',13.6,y+3.2,12.6,y+11.5,12),('Q',12.0,y+16.5,13.8,y+21.5,9),('L',12.6,y+21.4),('Q',10.6,y+16,10.8,y+11,8),('Q',10,y+5,0,y+4.6,8)]
    def f(r_,z_,a):
        t=ss(y+8,y+21.5,z_); q=abs(math.sin(3*a+ic)); d=1-.13*ss(y+1,y+9,z_)*(1-q)**1.6; return r_*d*(1+.05*t*q),z_-t*8.5*(1-q)**1.15
    return torna('g',P,AH,96,f)
L+=[yaprak(0),torna('g',[('L',3.0,y+4),('Q',2.2,y+10,3.4,y+14),('L',0,y+14.2)],AH,24)]; L+=[damla(y+13.2,5.2,12.5,PR,24,1.)]
bitir('q',L)
# ŞAH: kavuk + sorguç
L,y=govde2(21,36)
L+=[bur(torna('g',[('L',7.6,y-.2),('Q',14.6,y+1.0,14.4,y+7.0,10),('Q',14.0,y+13.4,7.6,y+14.6,10)],AH,98,dilim(y+.4,y+15.5,14,.17,0,2.5)),-.062,y),halka(8.4,y+13.9,1.6),
    torna('g',[('L',7.2,y+15.2),('Q',7.4,y+21.5,1.6,y+23.2,10),('L',0,y+23.4)],AH,64,dilim(y+15.4,y+24,8,.14)),halka(2.9,y+22.4,1.4,1.,24)]
def tuy():   # yelpaze sorguç
    bm=bmesh.new(); t0=y+23.6
    P=[]
    for i in range(5):
        a=math.radians(-56+28*i); u_=13.4 if i==2 else 11.8 if i in(1,3) else 9.4
        for j in range(9):
            t=j/8; P_=(math.sin(a)*u_*t,math.cos(a)*u_*t)
        Q=[]
        for s_ in(1,-1):
            for j in range(9) if s_==1 else range(7,0,-1):
                t=j/8; w=2.25*math.sin(pi*(t*.80+.06))**.9*s_*(1 if t<.999 else 0); Q.append((math.sin(a)*u_*t+math.cos(a)*w,math.cos(a)*u_*t-math.sin(a)*w))
        v=[bm.verts.new((x,-.75-.12*abs(i-2)*0,zz+t0)) for x,zz in Q]; f=bm.faces.new(v); q=bmesh.ops.extrude_face_region(bm,geom=[f]); bmesh.ops.translate(bm,vec=(0,1.5,0),verts=[e for e in q['geom'] if isinstance(e,bmesh.types.BMVert)])
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.loops.layers.uv.new('UV'); me=bpy.data.meshes.new('tuy'); bm.to_mesh(me); bm.free(); me.materials.append(PR); o=bpy.data.objects.new('tuy',me); sc.collection.objects.link(o); return o
def top_(x,yy,zz,r,m=PR):
    bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=16,v_segments=10,radius=r); bmesh.ops.translate(bm,vec=(x,yy,zz),verts=bm.verts); bm.loops.layers.uv.new('UV'); me=bpy.data.meshes.new('top'); bm.to_mesh(me); bm.free(); me.materials.append(m); o=bpy.data.objects.new('top',me); sc.collection.objects.link(o); return o
L+=[tuy(),top_(0,0,y+25.0,2.3)]
bitir('k',L)
# AT
q=s[s.index("# AT 71 mm"):s.index("bpy.ops.wm.save_as")].replace("e,g,z=taban(18.5,71)","e,r_t,z=taban2(18.5,6); g=[('L',r_t,z)]")
q=q[:q.index("g+=[('L',13.2,z+.1)")]
exec(q)
g=[('L',r_t,z-.1),('Q',r_t-.6,z+1.6,13.0,z+2.0),('L',0,z+2.2)]
at=h.data; zt=max(v.co.z for v in at.vertices); print('at ust',zt,[round(min(v.co[i] for v in at.vertices),1) for i in range(3)],[round(max(v.co[i] for v in at.vertices),1) for i in range(3)])
# alın sorgucu: başın tepe noktasında
tp=max(at.vertices,key=lambda v:v.co.z).co.copy(); tepe=[v.co for v in at.vertices if v.co.z>zt-9]; kx=0
p0=min((v.co for v in at.vertices if abs(v.co.x)<1.2 and v.co.z>zt-12),key=lambda c:abs(c.z-(zt-5.5))-c.y*-.0)
d=damla(0,2.0,7.5); d.data.transform(Matrix.Translation((0,p0.y,p0.z-.8))@Matrix.Rotation(math.radians(8),4,'X'))
bitir('n',[torna('g',g,AH),h]+e+[halka(12.6,z+1.4,2.0,1.),d])
bpy.ops.wm.save_as_mainfile(filepath=K_+'kosk/set/taslar.blend')
