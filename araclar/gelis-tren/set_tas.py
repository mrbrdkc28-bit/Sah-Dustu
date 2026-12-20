# Ekspres (art deco) ve Yılbaşı taş setleri, mm. kullanım: blender -b -P set_tas.py -- ekspres|yilbasi
import os,sys,random
K_=os.path.dirname(os.path.abspath(__file__)).replace('\\','/')+'/'; SET=sys.argv[sys.argv.index('--')+1]
s=open(K_+'tas_kur.py',encoding='utf8',errors='replace').read()
exec(s[:s.index("# P",s.index("def bitir"))].replace('range(1,7): t=pi*i/6','range(1,5): t=pi*i/4').replace("    me=bpy.data.meshes.new(ad); bm.to_mesh(me); bm.free(); me.materials.append(m); o=bpy","    if sum((f.normal.x*f.calc_center_median().x+f.normal.y*f.calc_center_median().y)*f.calc_area() for f in bm.faces)<0: bmesh.ops.reverse_faces(bm,faces=bm.faces[:])\n    me=bpy.data.meshes.new(ad); bm.to_mesh(me); bm.free(); me.materials.append(m); o=bpy"))
random.seed(7); ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(max(0,min(1,(x-a)/(b-a))))
G,I,M,KC=mat('ana'),mat('ikinci'),mat('metal'),mat('kece')
def nesne(ad,bm,m,duzelt=True):
    if duzelt: bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    if not bm.loops.layers.uv: bm.loops.layers.uv.new('UV')
    for f in bm.faces: f.smooth=True
    me=bpy.data.meshes.new(ad); bm.to_mesh(me); bm.free(); me.materials.append(m); o=bpy.data.objects.new(ad,me); sc.collection.objects.link(o); return o
def elips(x,y,z,rx,ry,rz,m,don=None,u=24,v=14):
    bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=u,v_segments=v,radius=1); bmesh.ops.scale(bm,vec=(rx,ry,rz),verts=bm.verts)
    if don is not None: bm.transform(don)
    bmesh.ops.translate(bm,vec=(x,y,z),verts=bm.verts); return nesne('e',bm,m)
def tup(P,R,m,n=10,kapak=True):
    """yol boyunca boru; R sayı ya da liste"""
    P=[Vector(p) for p in P]; R=R if isinstance(R,(list,tuple)) else [R]*len(P); bm=bmesh.new(); H=[]; up=Vector((0,1,.13)).normalized()
    for i,p in enumerate(P):
        t=(P[min(len(P)-1,i+1)]-P[max(0,i-1)]).normalized(); a=t.cross(up); a=a.normalized() if a.length>1e-3 else Vector((1,0,0)); b=a.cross(t).normalized(); up=b
        H.append([bm.verts.new(p+(a*math.cos(2*pi*k/n)+b*math.sin(2*pi*k/n))*R[i]) for k in range(n)])
    for i in range(len(P)-1):
        for k in range(n): bm.faces.new((H[i][k],H[i][(k+1)%n],H[i+1][(k+1)%n],H[i+1][k]))
    if kapak: bm.faces.new(H[0]); bm.faces.new(H[-1])
    return nesne('t',bm,m)
def egri(P,n=8):
    """Catmull-Rom"""
    P=[Vector(p) for p in P]; Q=[P[0]*2-P[1]]+P+[P[-1]*2-P[-2]]; o=[]
    for i in range(1,len(Q)-2):
        a,b,c,d=Q[i-1:i+3]
        for j in range(n): t=j/n; o.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return o+[P[-1]]
def halka(r,z,h=1.5,k=.9,seg=40,m=None): return torna('halka',[('L',r-1.6,z),('L',r,z),('B',r,z+h,k),('L',r-1.6,z+h)],m or M,seg)
def simit(R,r,z,m,seg=48,f=None): return torna('simit',[('L',R,z-r)]+[('L',R+r*math.sin(t),z-r*math.cos(t)) for t in [pi*i/8 for i in range(1,16)]]+[('L',R,z-r)],m,seg,f)
def cokgen(n,yum=0):
    """kesiti n-kenarlı yap"""
    def f(r,z,a): q=2*pi/n; b=(a%q)-q/2; return r*(math.cos(q/2)/math.cos(b)*(1-yum)+yum),z
    return f
def yiv(n,d,z0,z1):
    def f(r,z,a): w=ss(z0,z0+2,z)*(1-ss(z1-2,z1,z)); return r*(1-d*w*(abs(math.cos(n*a/2))**3)),z
    return f
def duzcizim(P,kal,m,yer=(0,0,0),don=None):
    """x-z düzleminde kapalı çizim, y yönünde kalınlık"""
    bm=bmesh.new(); v=[bm.verts.new((x,-kal/2,z)) for x,z in P]; f=bm.faces.new(v); q=bmesh.ops.extrude_face_region(bm,geom=[f]); bmesh.ops.translate(bm,vec=(0,kal,0),verts=[e for e in q['geom'] if isinstance(e,bmesh.types.BMVert)])
    if don is not None: bm.transform(don)
    bmesh.ops.translate(bm,vec=yer,verts=bm.verts); return nesne('d',bm,m)
def kaydet():
    for o in sc.objects:
        if o.type=='MESH' and not o.data.uv_layers: o.data.uv_layers.new(name='UV')
    d=K_+'tren/set/%s.blend'%SET; bpy.ops.wm.save_as_mainfile(filepath=d)
def at_yap(R,tabani):
    """hazır at başı, verilen tabanla; (nesne, z) döner"""
    e,r_t,z=tabani(R); q=s[s.index("# AT 71 mm"):s.index("bpy.ops.wm.save_as",s.index("# AT 71 mm"))].replace("e,g,z=taban(18.5,71); ",""); q=q[:q.index("g+=[('L',13.2,z+.1)")]
    d=dict(globals()); d.update(e=e,g=[],z=z,AH=G); exec(q,d); return d['h'],e,z
if SET=='ekspres':
    def tabanE(R,k=3,h=2.5):
        """basamaklı gökdelen tabanı, her basamakta krom çizgi"""
        L=[torna('kece',[('L',0,0),('L',R-.5,0),('B',R-.5,1.2,.5),('L',0,1.2)],KC),torna('c',[('L',R-2,1.2),('L',R,1.2),('L',R,3.2),('L',R-2,3.2)],M,64)]; z=3.2; r=R-.5
        for i in range(k):
            L+=[torna('g',[('L',r-3,z),('L',r,z),('L',r,z+h-.4),('L',r-.4,z+h),('L',max(r-6,.1),z+h)],G if i%2==0 else I,64)]; z+=h; r-=R*.105
            L+=[torna('c',[('L',r-1.5,z-.1),('L',r+.5,z-.1),('L',r+.5,z+.65),('L',r-1.5,z+.65)],M,64)]; z+=.6
        return L,r,z
    # PİYON: yivli gövde, basamaklı mermi baş
    L,r,z=tabanE(15.2,2,2.3); u=z+15
    L+=[torna('g',[('L',r,z),('Q',r*.62,z+2,5.6,z+11,10),('L',5.4,u)],G,96,yiv(12,.13,z,u)),halka(8.4,u,1.4),torna('i',[('L',7.2,u+1.4),('L',7.2,u+2.6)],I,48),halka(8.4,u+2.6,1.2),
        torna('g',[('L',7.6,u+3.8),('Q',8.6,u+10,5.6,u+14.4,10),('Q',3.6,u+16.8,0,u+17.4,8)],G,56),halka(8.05,u+7.4,.9,.5),halka(7.3,u+10.6,.9,.5)]
    bitir('p',L)
    # KALE: geri çekilen sekizgen gökdelen
    L,r,z=tabanE(18.2,3); c8=cokgen(8); u=z
    for rr,h,m in((r*1.0,15,G),(r*.86,8,G)):
        L+=[torna('g',[('L',rr-2,u),('L',rr,u),('L',rr,u+h),('L',rr-4,u+h)],m,64,c8)]
        for k in range(8):
            a=(k+.5)*pi/4; w=rr*math.sin(pi/8)
            for dx in(-.48,0,.48): L.append(duzcizim([(-.55,0),(.55,0),(.55,h-2.2),(0,h-1.2),(-.55,h-2.2)],1.0,M if dx==0 else I,(0,0,0),Matrix.Rotation(a+pi/2,4,'Z')@Matrix.Translation((dx*w,-rr*math.cos(pi/8),u+.4))))
        u+=h; L+=[torna('c',[('L',rr-5,u-.1),('L',rr+.5,u-.1),('L',rr+.5,u+.8),('L',rr-5,u+.8)],M,64,c8)]; u+=.7
    g=torna('g',[('L',r*.78,u),('L',r*1.08,u+3.2),('L',r*1.08,u+11),('L',r*.74,u+11),('L',r*.72,u+6),('L',0,u+6)],G,64,c8)
    for i in range(8): a=i*pi/4; kes(g,blok(math.cos(a)*r*.95,math.sin(a)*r*.95,u+10,10,3.4,6.4,Matrix.Rotation(a,4,'Z')))
    L+=[g,torna('c',[('L',r*1.0,u+3.0),('L',r*1.12,u+3.0),('L',r*1.12,u+3.9),('L',r*1.0,u+3.9)],M,64,c8)]; bitir('r',L)
    # FİL: aerodinamik mermi, üç krom yüzgeç, eğik kesik
    L,r,z=tabanE(17.2,3,2.3); u=z+25
    L+=[torna('g',[('L',r,z),('Q',r*.55,z+3,5.8,z+18,12),('L',5.6,u)],G,96,yiv(12,.13,z,u)),halka(10.2,u,1.6),torna('i',[('L',8.4,u+1.6),('L',8.4,u+3)],I,48),halka(9.6,u+3,1.3)]; y=u+4.3
    g=torna('g',[('L',7.2,y),('Q',11,y+6,8.4,y+14,12),('Q',5.4,y+22,.6,y+29,14),('L',0,y+29.2)],G,72); kes(g,blok(7.5,0,y+14.2,14,30,1.7,Matrix.Rotation(math.radians(-50),4,'Y'))); L+=[g,halka(9.9,y+3.0,.9,.5),halka(10.0,y+5.4,.9,.5)]
    for i in range(3): a=pi/3+2*pi*i/3; L.append(duzcizim([(5.0,y+1),(10.9,y+1),(11.4,y+6),(9.8,y+14),(6.2,y+22),(2.0,y+29),(.4,y+31.5),(.2,y+20)],1.0,M,(0,0,0),Matrix.Rotation(a,4,'Z')))
    bitir('b',L)
    def govdeE(R,H,n=14):
        L,r,z=tabanE(R,4,2.4); u=z+H
        L+=[torna('g',[('L',r,z),('Q',r*.60,z+4,7.4,u-9,14),('L',7.0,u)],G,112,yiv(n,.13,z,u)),halka(12.2,u,1.6),torna('i',[('L',10.4,u+1.6),('L',10.4,u+3.2)],I,64),halka(11.6,u+3.2,1.3)]; return L,u+4.5
    # VEZİR: güneş ışını taç
    L,y=govdeE(20.2,31)
    L+=[torna('g',[('L',8.2,y),('Q',10,y+5,9.4,y+10),('L',0,y+10.5)],G,64),torna('c',[('L',2,y+9),('Q',4,y+16,2.6,y+20),('L',0,y+20.4)],M,32),elips(0,0,y+22.4,3.7,3.7,3.7,M)]
    for i in range(12):
        a=2*pi*i/12; b=i%2==0; h=17 if b else 12.5; L.append(duzcizim([(-1.5,0),(1.5,0),(3.1,h),(0,h+3.2 if b else h+1.6),(-3.1,h)],1.5,G if b else M,(0,0,0),Matrix.Rotation(a,4,'Z')@Matrix.Translation((0,-8.7,y+.6))@Matrix.Rotation(math.radians(17),4,'X')))
    L.append(halka(10.3,y+2.2,1.2)); bitir('q',L)
    # ŞAH: kemer kemer daralan kule ve iğne
    L,y=govdeE(20.8,33)
    zz=y
    for i,(rr,h) in enumerate(((11.4,10.5),(9.0,8.0),(6.7,6.6),(4.5,5.4))):
        L+=[torna('c',[('L',rr-3,zz-.1),('L',rr+.7,zz-.1),('L',rr+.7,zz+.9),('L',rr-3,zz+.9)],M,64),torna('g',[('L',rr-.6,zz+.8),('L',rr,zz+1.2),('L',rr,zz+h-1.1),('L',rr-.9,zz+h-.1),('L',rr-1.6,zz+h),('L',max(rr-4,.5),zz+h)],G,64)]
        n=(12,10,8,6)[i]
        for k in range(n):
            a=2*pi*k/n; t=1.15-.15*i; L.append(duzcizim([(-t/2,0),(t/2,0),(t/2,h-3.4),(0,h-1.7),(-t/2,h-3.4)],1.1,M if k%2==0 or i else I,(0,0,0),Matrix.Rotation(a,4,'Z')@Matrix.Translation((0,-rr+.15,zz+1.0))))
        zz+=h
    zz-=1.8
    L+=[torna('c',[('L',3.4,zz+1.5),('Q',1.6,zz+6,1.1,zz+10),('L',0,zz+10)],M,24)]; k=zz+9
    L+=[duzcizim([(-.9,0),(.9,0),(1.3,3.2),(4.2,2.7),(4.2,5.7),(1.3,5.2),(1.7,9),(-1.7,9),(-1.3,5.2),(-4.2,5.7),(-4.2,2.7),(-1.3,3.2)],2.0,M,(0,0,k))]; bitir('k',L)
    # AT: yontulmuş, keskin düzlemli
    h,e,z=at_yap(18.2,lambda R:tabanE(R,3))
    d=h.modifiers.new('d','DECIMATE'); d.ratio=.085; uygula(h); h.data.materials.clear(); h.data.materials.append(G)
    L=e+[h,halka(13.2,z-.2,2.2),torna('i',[('L',12.6,z+2),('L',12.2,z+3.4)],I,48),halka(12.9,z+3.4,1.1)]; o=bitir('n',L)
    b=bmesh.new(); b.from_mesh(o.data)
    for q in b.edges: q.smooth=not(len(q.link_faces)==2 and q.calc_face_angle(0)>math.radians(16 if q.link_faces[0].material_index==[m.name for m in o.data.materials].index('ana') and min(v.co.z for v in q.verts)>z+5 else 38))
    b.to_mesh(o.data); b.free(); kaydet()
else:
    A,KR,TN,SY,TU,AV,SK,GY,KF=mat('agac'),mat('kar'),mat('ten'),mat('siyah'),mat('turuncu'),mat('alev'),mat('seker'),mat('geyik'),mat('kaftan')
    def seker(R,r,z,n=14,yol=None):
        """burgulu akide şekeri halkası"""
        o=[]
        bm=bmesh.new(); N=n*6; K=10; H=[]
        for i in range(N):
            a=2*pi*i/N; H.append([bm.verts.new(((R+r*math.cos(b))*math.cos(a),(R+r*math.cos(b))*math.sin(a),z+r*math.sin(b))) for b in [2*pi*k/K+i*2*pi/K*.5 for k in range(K)]])
        F=[[],[]]; kay=int(round(N*.5))%K
        for i in range(N):
            for k in range(K):
                j=(i+1)%N; s_=kay if j==0 else 0; f=bm.faces.new((H[i][k],H[j][(k+s_)%K],H[j][(k+1+s_)%K],H[i][(k+1)%K])); f.material_index=0 if ((k+0)%K)<K//2 else 1
        o=nesne('seker',bm,SK); o.data.materials.append(KR); return o
    def tabanY(R,h=5.):
        z=3.0; L=[torna('kece',[('L',0,0),('L',R-.5,0),('B',R-.5,1.2,.5),('L',0,1.2)],KC),torna('c',[('L',R-2,1.2),('L',R-.1,1.2),('B',R-.1,3.0,.5),('L',R-2,3.0)],M,56),seker(R-2.7,2.3,5.0,max(10,round(R*.9))),torna('g',[('L',R-3.2,3),('L',R-3.2,6.6),('L',R-4,7.0)],G,48),torna('c',[('L',R-5,6.9),('L',R-3.3,6.9),('B',R-3.3,8.2,.8),('L',R-5,8.2)],M,56)]
        return L,R-4.0,8.1
    def karli(P,seg=72,d=.05,fa=0,h=1.0,m=None):
        """kar yığını: kenarı dalgalı"""
        zt=max(p[-1] for p in P); zb=min(p[-1] for p in P)
        return torna('kar',P,m or KR,seg,lambda r,z,a:(r*(1+d*math.sin(5*a+fa)+d*.6*math.sin(8*a+1.7+fa)),z-h*(1-ss(zb,zb+3,z))*(.6+.5*math.sin(5*a+fa)+.4*math.sin(9*a+fa))))
    def kurk(R,r,z): return simit(R,r,z,KR,72,lambda q,zz,a:(q*(1+.018*math.sin(17*a)+.014*math.sin(29*a+zz)),zz+.25*math.sin(23*a+q)))
    def yildiz(z,R,m=M,kal=3.,n=5,don=0):
        bm=bmesh.new(); P=[bm.verts.new(((R if i%2==0 else R*.44)*math.sin(pi*i/n),0,z+(R if i%2==0 else R*.44)*math.cos(pi*i/n))) for i in range(2*n)]; a=bm.verts.new((0,-kal,z)); b=bm.verts.new((0,kal,z))
        for i in range(2*n): bm.faces.new((P[i],P[(i+1)%(2*n)],a)); bm.faces.new((P[(i+1)%(2*n)],P[i],b))
        bm.transform(Matrix.Rotation(don,4,'Z')); return nesne('yildiz',bm,m)
    # PİYON: ağaç topu
    L,r,z=tabanY(15.4); u=z+12; c=u+10.2; Rr=10.2
    L+=[torna('g',[('L',r,z),('Q',6.4,z+2.5,5.4,z+8.5,9),('Q',5.2,u-1,7.2,u+1.6,6)],G,56),halka(7.2,z+8.6,1.6),karli([('L',r+.3,z),('Q',r*.92,z+2.4,6.3,z+3.4,8),('L',5,z+3.2)],64,.045,1,.5),
        torna('top',[('L',0,c-Rr)]+[('L',Rr*math.sin(t),c-Rr*math.cos(t)) for t in [pi*i/28 for i in range(1,28)]]+[('L',0,c+Rr)],G,64)]
    L+=[torna('c',[('L',Rr*math.cos(b)-.3,c+Rr*math.sin(b)-.5),('L',Rr*math.cos(b)+.35,c+Rr*math.sin(b)-.5),('L',Rr*math.cos(b)+.35,c+Rr*math.sin(b)+.5),('L',Rr*math.cos(b)-.3,c+Rr*math.sin(b)+.5)],M,64) for b in(-.30,.30)]
    for i in range(12): a=2*pi*i/12; L.append(elips(math.cos(a)*Rr*.985,math.sin(a)*Rr*.985,c,1.35,1.35,1.35,KR,None,12,8))
    L+=[torna('c',[('L',3.4,c+Rr-1.2),('L',3.6,c+Rr+1.8),('L',3.0,c+Rr+2.2),('L',0,c+Rr+2.3)],M,24,lambda r,z,a:(r*(1+.05*math.cos(12*a)),z)),tup([(1.9*math.sin(t),0,c+Rr+4.0-1.9*math.cos(t)) for t in [2*pi*i/18 for i in range(19)]],.52,M,8,False)]; bitir('p',L)
    # KALE: karlı burç, kapı çelengi
    L,r,z=tabanY(18.4); u=z+25; tugla=lambda r,z,a:(r,z)
    g=torna('g',[('L',r,z),('Q',r*.86,z+3,r*.80,z+9,8),('L',r*.77,u-2),('L',r*.94,u+2),('L',r*.94,u+11),('L',r*.70,u+11),('L',r*.68,u+6),('L',0,u+6)],G,64)
    for i in range(6): a=i*pi/3; kes(g,blok(math.cos(a)*r*.85,math.sin(a)*r*.85,u+10.4,11,4.4,7.4,Matrix.Rotation(a,4,'Z')))
    L+=[g,halka(r*.98,u+1.2,1.4),karli([('L',r+.4,z),('Q',r*.95,z+2.8,r*.80,z+4.2,8),('L',r*.7,z+4)],72,.04,0,.6),torna('kar',[('L',0,u+7.4),('Q',r*.4,u+7.2,r*.70,u+6.2)],KR,40)]
    for i in range(6): a=i*pi/3+pi/6; L.append(elips(math.cos(a)*r*.82,math.sin(a)*r*.82,u+11.2,3.1,4.6,1.9,KR,Matrix.Rotation(a,4,'Z'),18,10)); L.append(elips(math.cos(a)*r*.935,math.sin(a)*r*.935,u+9.6,.9,1.3,1.8,KR,Matrix.Rotation(a+.3,4,'Z'),10,8))
    def celenk(don,zz,R,rd):
        o=[]; T=Matrix.Rotation(don,4,'Z')@Matrix.Translation((0,-rd,zz))
        for i in range(26): a=2*pi*i/26; o.append(elips(*(T@Vector((R*math.cos(a),0,R*math.sin(a)))),1.5,.95,.72,A,Matrix.Rotation(don,4,'Z')@Matrix.Rotation(-a+(.7 if i%2 else -.7)+pi/2,4,'Y'),8,6))
        for i in range(5): a=2*pi*i/5+.3; o.append(elips(*(T@Vector((R*math.cos(a),-1.0,R*math.sin(a)))),.75,.75,.75,M,None,8,6))
        for q in(-1,1): o.append(elips(*(T@Vector((q*1.5,-1.1,-R-.2))),1.6,.6,.95,SK,Matrix.Rotation(don,4,'Z')@Matrix.Rotation(q*.45,4,'Y'),10,8)); o.append(tup([T@Vector((0,-1.1,-R)),T@Vector((q*1.0,-1.2,-R-2)),T@Vector((q*1.7,-.9,-R-3.8))],.55,SK,6))
        return o
    for d in(0,pi): L+=celenk(d,z+14.5,4.3,r*.80+.2)
    bitir('r',L)
    # FİL: mum
    L,r,z=tabanY(17.2); u=z+6
    L+=[torna('g',[('L',r,z),('Q',r*.96,z+2,r*.92,z+3),('Q',r*.6,z+3.4,r*.62,z+5.4),('Q',r*.80,u+.2,r*.96,u+2.2),('L',r*.88,u+2.8),('Q',r*.6,u+1.4,0,u+1.2)],M,56)]
    H=44; RM=7.3
    def mum(r,z,a): k=1+.030*math.sin(a*5)*ss(u+6,u+H,z); return r*k,z-(2.2*math.cos(a-.6)+.8*math.sin(3*a))*ss(u+H-5,u+H,z)*(r/RM)
    L+=[torna('g',[('L',RM+.4,u+1),('L',RM,u+6),('L',RM-.3,u+H-1.6),('Q',RM-.2,u+H,RM-1.6,u+H,5),('Q',3.5,u+H-1.6,0,u+H-2.2,6)],G,64,mum)]
    for i,(a,l,w) in enumerate([(.2,9,1.5),(1.2,17,1.7),(2.0,7,1.3),(2.9,13,1.6),(3.9,20,1.6),(4.7,8,1.4),(5.5,14,1.5)]):
        zt=u+H-1-2.2*math.cos(a-.6); P=[(math.cos(a)*(RM-.9),math.sin(a)*(RM-.9),zt),(math.cos(a)*(RM+.2),math.sin(a)*(RM+.2),zt-l*.35),(math.cos(a)*(RM+.2),math.sin(a)*(RM+.2),zt-l*.8),(math.cos(a)*(RM+.3),math.sin(a)*(RM+.3),zt-l)]; L+=[tup(egri(P,5),[w*.7]+[w*.75]*14+[w],G,8),elips(math.cos(a)*(RM+.4),math.sin(a)*(RM+.4),zt-l,w*1.15,w*1.15,w*1.6,G,None,12,8)]
    L+=[tup([(0,0,u+H-3),(0,0,u+H+1.5),(.5,0,u+H+3.5)],.55,SY,8),torna('alev',[('L',0,u+H+1.0),('Q',3.4,u+H+2.4,2.9,u+H+6.2,8),('Q',2.2,u+H+10,0,u+H+14.5,9)],AV,28)]
    for i in range(7):   # çobanpüskülü
        a=2*pi*i/7; T=Matrix.Rotation(a,4,'Z')@Matrix.Translation((RM+3.2,0,u+3.4))@Matrix.Rotation(-.35,4,'Y'); P=[]; n=24
        for j in range(n): t=2*pi*j/n; q=1 if j%4 else .72; P.append((5.0*math.cos(t)*(q if abs(math.cos(t))<.95 else 1.1),2.6*math.sin(t)*(1.25 if j%4==2 else .85)))
        bm=bmesh.new(); V=[bm.verts.new((x,y,.35*abs(y)-.05*x*x*.4)) for x,y in P]; c0=bm.verts.new((0,0,0)); c1=bm.verts.new((0,0,-.7));
        for j in range(n): bm.faces.new((V[j],V[(j+1)%n],c0)); bm.faces.new((V[(j+1)%n],V[j],c1))
        bm.transform(T); L.append(nesne('yap',bm,A)); b=a+pi/7; L.append(elips(math.cos(b)*(RM+1.8),math.sin(b)*(RM+1.8),u+4.6,1.45,1.45,1.45,M if i%2 else SK,None,12,8))
    bitir('b',L)
    # VEZİR: süslü çam
    L,r,z=tabanY(20.2); u=z+7
    L+=[torna('g',[('L',r,z),('Q',r*.55,z+1.6,5.6,u,9),('L',4.6,u+8)],G,48),karli([('L',r+.4,z),('Q',r*.9,z+3.2,r*.35,z+4.4,9),('L',3,z+4.6)],72,.04,.5,.6)]
    kat=[(17.0,0,18),(14.6,11,17),(12.0,21.5,15.5),(9.2,31,14),(6.2,39.5,13)]; zb=u+2
    for i,(R,dz,h) in enumerate(kat):
        n=11-i; f=lambda r,z_,a,n=n,i=i,zk=zb+dz:(r*(1+.10*math.cos(n*a+i)*(1-ss(zk,zk+7,z_))),z_-1.7*max(0,math.cos(n*a+i))*(1-ss(zk,zk+5,z_)))
        L+=[torna('agac',[('L',R*.25,zb+dz+2.2),('Q',R*.7,zb+dz+1.6,R,zb+dz,7),('Q',R*.62,zb+dz+h*.30,R*.16,zb+dz+h,14)],A,88,f)]
        L+=[torna('kar',[('L',R*1.0,zb+dz-.25),('L',R*1.02,zb+dz+.15),('Q',R*.88,zb+dz+h*.12,R*.72,zb+dz+h*.235,7),('L',R*.69,zb+dz+h*.22)],KR,88,lambda r,z_,a,f=f,n=n,i=i,zk=zb+dz,h=h:(lambda q:(q[0]*1.012,q[1]-(1-.5*(1+math.cos(n*a+i)))*0+(ss(zk+h*.10,zk+h*.235,z_))*(-1.3+1.1*math.cos(n*a+i))))(f(r,z_,a)))]
        for j in range(n-3):
            a=2*pi*j/(n-3)+i*.7+.2; q=R*.80; zz=zb+dz+h*.115; L.append(elips(math.cos(a)*q,math.sin(a)*q,zz+.8,1.75-.12*i,1.75-.12*i,1.75-.12*i,SK if (i+j)%2 else M,None,14,10))
    zt=zb+39.5+13; L+=[torna('c',[('L',1.6,zt-2.5),('L',1.2,zt+1.0),('L',0,zt+1.2)],M,16),yildiz(zt+5.2,7.4,M,2.5),yildiz(zt+5.2,5.2,M,2.0,5,pi/2)]; bitir('q',L)
    # ŞAH: Noel Baba (yüzü -y)
    L,r,z=tabanY(20.8); R0=15.0
    on=lambda a:max(0,-math.sin(a))
    L+=[torna('g',[('L',R0,z+1),('Q',R0*1.04,z+12,12.2,z+26,12),('Q',11.6,z+34,11.2,z+41,8),('Q',10.2,z+48,5.5,z+50.5,8),('L',0,z+51)],KF,72,lambda r,z_,a:(r*(1+.07*on(a)**2*ss(z+6,z+18,z_)*(1-ss(z+30,z+44,z_))+.018*math.sin(9*a)*(1-ss(z+4,z+24,z_))),z_)),kurk(R0+.1,2.3,z+2.0),torna('g',[('L',r+.2,z-.2),('L',r-2,z+.8),('L',4,z+1)],KR,48)]
    kem=z+25.5; L+=[torna('k',[('L',11.6,kem-1.7),('L',13.3,kem-1.7),('L',13.2,kem+1.7),('L',11.5,kem+1.7)],SY,72,lambda r,z_,a:(r*(1+.07*on(a)**2),z_))]
    L+=[tup([(-2.6,-14.3,kem-2.4),(2.6,-14.3,kem-2.4),(2.6,-14.2,kem+2.4),(-2.6,-14.2,kem+2.4),(-2.6,-14.3,kem-2.4)],.75,M,8)]
    # önden inen kürk şerit
    P=[];
    for t in [i/12 for i in range(13)]: zz=z+4+t*18; P.append((0,-(R0*(1-.10*t)+.6+1.0*ss(0,.8,t)*.6),zz))
    L.append(tup(P,1.75,KR,10));
    for sx in(-1,1):
        K1=egri([(sx*5.0,.4,z+43),(sx*10.4,-.6,z+43.2),(sx*14.6,-2.4,z+37.0),(sx*13.6,-8.6,z+32.0),(sx*7.8,-12.6,z+33.4)],7); n=len(K1); L.append(tup(K1,[2.4+2.3*ss(0,.35,i/(n-1))-.9*ss(.55,1,i/(n-1)) for i in range(n)],KF,14)); L+=[elips(sx*7.9,-12.5,z+33.4,2.5,3.6,3.6,KR,Matrix.Rotation(sx*-.5,4,'Z'),18,12),elips(sx*5.2,-13.8,z+33.9,2.7,2.5,2.7,SY,None,16,10)]
    # şeker baston (ortada tutulan)
    B=[(0,-16.4,z+3.5),(0,-16.6,z+42)]+[(3.2-3.2*math.cos(t),-16.8,z+42+3.4*math.sin(t)) for t in [pi*i/8 for i in range(1,9)]]+[(6.4,-16.8,z+39.5)]
    Q=[];
    for a,b in zip(B,B[1:]):
        a,b=Vector(a),Vector(b); n=max(1,int((b-a).length/1.5)); Q+=[a+(b-a)*i/n for i in range(n)]
    Q.append(Vector(B[-1])); bm=bmesh.new(); H=[]
    for i,p in enumerate(Q):
        t=(Q[min(len(Q)-1,i+1)]-Q[max(0,i-1)]).normalized(); a=Vector((0,1,0)); b=t.cross(a).normalized(); H.append([bm.verts.new(p+(a*math.cos(2*pi*k/10+i*.42)+b*math.sin(2*pi*k/10+i*.42))*1.15) for k in range(10)])
    for i in range(len(H)-1):
        for k in range(10): f=bm.faces.new((H[i][k],H[i][(k+1)%10],H[i+1][(k+1)%10],H[i+1][k])); f.material_index=0 if k<5 else 1
    bm.faces.new(H[0]); bm.faces.new(H[-1]); o=nesne('baston',bm,SK); o.data.materials.append(KR); L.append(o)
    hz=z+55.5; L+=[elips(0,-.6,hz,7.6,7.4,7.6,TN),elips(0,-8.0,hz-.6,1.75,1.7,1.6,TN,None,14,10)]
    for sx in(-1,1): L+=[elips(sx*2.7,-7.15,hz+.9,.80,.55,.95,SY,None,10,8),elips(sx*2.8,-7.0,hz+3.2,1.7,.8,.55,KR,Matrix.Rotation(sx*.25,4,'Y'),12,8),elips(sx*2.5,-7.7,hz-2.1,2.9,1.5,1.25,KR,Matrix.Rotation(sx*-.28,4,'Y'),16,10)]
    # sakal: kademeli bukleler
    bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=40,v_segments=26,radius=1)
    for v in bm.verts:
        c=v.co; a=math.atan2(c.x,-c.y); w=1+.07*math.sin(a*9+c.z*5)+.04*math.sin(a*15-c.z*8); v.co=Vector((c.x*7.9*w*(1-.35*ss(.1,-1,c.z)*0-.30*max(0,-c.z)**2),c.y*5.8*w-3.2-6.2*ss(0,-.9,c.z),c.z*(13.0 if c.z<0 else 4.2)*w+hz-4.2))
    L.append(nesne('sakal',bm,KR)); L.append(elips(0,.8,hz-1,8.2,7.0,6.8,KR,None,30,18))
    L.append(kurk(7.6,2.3,hz+6.2)); P=egri([(0,0,hz+5.5),(0,.3,hz+11),(1.6,1.2,hz+17.5),(6.4,2.2,hz+20.0),(10.2,2.4,hz+14.5)],7); n=len(P); L.append(tup(P,[7.6*(1-i/(n-1))**.62*(1-.12*math.sin(pi*i/(n-1)))+1.0 for i in range(n)],KF,24)); L.append(elips(10.6,2.4,hz+12.2,3.3,3.3,3.3,KR,None,20,14))
    # sırtında hediye çuvalı
    L+=[elips(0,12.4,z+30,9.0,7.0,11.5,I,None,28,18),torna('i',[('L',3.0,0),('Q',2.2,2.4,4.8,5.2),('L',3.6,4.6),('L',0,3)],I,28,lambda r,z_,a:(r*(1+.08*math.sin(8*a)),z_))]; L[-1].data.transform(Matrix.Translation((0,11.2,z+39.6))); b=simit(3.0,.8,0,M,24); b.data.transform(Matrix.Translation((0,11.2,z+41.4))); L.append(b); bitir('k',L)
    # AT: ren geyiği
    h,e,z=at_yap(18.4,tabanY); at=h.data; zt=max(v.co.z for v in at.vertices); h.data.materials.clear(); h.data.materials.append(GY)
    on_=max(at.vertices,key=lambda v:-.86*v.co.y-.5*v.co.z if v.co.z>z+7 else -1e9).co.copy(); print('burun',on_,'tepe',zt)
    bz=[v.co for v in at.vertices if abs(v.co.x)<3 and v.co.z>zt-14 and v.co.z<zt-3]; ty=sum(v.y for v in bz)/len(bz); tz=zt-8.5
    L=e+[h,halka(13.0,z-.2,2.0)]
    for sx in(-1,1):
        an=egri([(sx*2.6,ty,tz),(sx*6.0,ty+2.0,tz+7),(sx*11.5,ty+3.2,tz+13),(sx*12.2,ty+1.0,tz+21),(sx*8.8,ty-2.0,tz+27)],7); n=len(an); L.append(tup(an,[1.75-1.15*i/(n-1) for i in range(n)],M,10))
        for k,d in((6,(sx*1.2,-7.0,5.0)),(14,(sx*6.0,-1.5,5.6)),(20,(sx*-4.6,-1.2,5.2)),(21,(sx*5.6,.5,4.8))): p=an[min(k,n-1)]; d=Vector(d); L.append(tup(egri([p,p+d*.5+Vector((0,0,-.6)),p+d],5),[1.15,1.1,1.05,1.0,.95,.85,.8,.7,.6,.5,.35],M,8))
    L.append(elips(0,on_.y+.1,on_.z+1.2,2.5,2.2,2.2,SK,None,18,12))
    # boyunda kar kürkü ve çıngıraklar
    L+=[kurk(12.4,2.5,z+3.6)]
    for i in range(7): a=-pi/2+(i-3)*.42; L.append(elips(13.6*math.cos(a),13.6*math.sin(a),z+6.6,1.75,1.75,1.75,M,None,12,8))
    bitir('n',L); kaydet()
