# Yılbaşı süsleri (yalnız aralık-ocak): tren_kur.py içinden exec edilir. Nesne adları Y_ ile başlar
_b0=len(NES); random.seed(11)
YD=mal('yildal','h/yildal.png',ro=.65); _q=[n for n in YD.node_tree.nodes if n.type=='TEX_IMAGE'][0]; YD.node_tree.links.new(_q.outputs[1],YD.node_tree.nodes['Principled BSDF'].inputs['Alpha'])
YK=mal('yilkirmizi',renk=(.42,.008,.014),ro=.16); YA=mal('yilaltin',renk=(.86,.57,.20),ro=.16,me=1); YL=mal('yillaci',renk=(.018,.045,.16),ro=.22); YF_=mal('yilfildisi',renk=(.78,.72,.60),ro=.4); YI=mal('yilisik',renk=(1,.72,.36),ro=.4); _b=YI.node_tree.nodes['Principled BSDF']; _b.inputs['Emission Color'].default_value=(1,.60,.22,1); _b.inputs['Emission Strength'].default_value=14
KV=[];KF_=[];KU=[];KN=[]; BUL=[]
def kart(p,d,yan,L,W,nr,sar=0.):
    """iki parçalı dal kartı; nr: gölgelenme yönü"""
    n=len(KV); d=d.normalized(); yan=yan.normalized(); dn=Vector((0,0,-1))
    for j,t in enumerate((0,.5,1)):
        c=p+d*L*t+dn*(sar*L*t*t)
        for s in(-.5,.5): KV.append(c+yan*W*s); KU.append((t,s+.5)); KN.append(nr)
    for j in(0,1): a=n+j*2; KF_.append((a,a+2,a+3,a+1))
def kure(p,r,m,n=14): torna('Y_s',[(.0001,-r)]+[(r*math.sin(t),-r*math.cos(t)) for t in [pi*i/8 for i in range(1,8)]]+[(.0001,r)],m,tuple(p),n)
# --- çam (sol pencere önü)
TX,TY=-1.33,.60; H_=1.66; Z0_=.30; RB=.43
torna('Y_g',[(.022,.10),(.018,1.0),(.006,H_-.05)],mal('yilgovde',renk=(.09,.045,.02),ro=.9),(TX,TY,0),8)
torna('Y_saksi',[(.0001,.27),(.135,.27),(.150,.285),(.158,.285),(.160,.27),(.125,.02),(.128,.0)],EB,(TX,TY,0),32)
for z_,r_ in((.262,.1605),(.06,.133)): torna('Y_saksi',[(r_-.003,z_-.008),(r_+.004,z_-.006),(r_+.004,z_+.006),(r_-.003,z_+.008)],YA,(TX,TY,0),32)
K=23
for i in range(K):
    t=i/(K-1); z_=Z0_+(H_-.10-Z0_)*t**.92; R_=RB*(1-t)**.80+.05; n_=round(6+9*(1-t)); e_=-.22+.95*t**1.6
    for k in range(n_):
        a=2*pi*(k+.5*(i%2))/n_+i*.73+random.uniform(-.12,.12); y_=e_+random.uniform(-.10,.10); d=Vector((math.cos(a)*math.cos(y_),math.sin(a)*math.cos(y_),math.sin(y_))); yan=Vector((-math.sin(a),math.cos(a),0)); u=yan.cross(d); L_=R_*random.uniform(.92,1.10); nr=(Vector((math.cos(a),math.sin(a),.45))).normalized()
        for q in(-.55,.55): kart(Vector((TX,TY,z_)),d,yan*math.cos(q)+u*math.sin(q),L_,L_*.62,nr,.10)
for k in range(5): a=k*pi/5; kart(Vector((TX,TY,H_-.20)),Vector((0,0,1)),Vector((math.cos(a),math.sin(a),0)),.24,.13,Vector((math.cos(a+1.5),math.sin(a+1.5),.4)).normalized())
def yuzey(t,a,k=1.): R_=RB*(1-t)**.80+.05; return Vector((TX+math.cos(a)*R_*k,TY+math.sin(a)*R_*k,Z0_+(H_-.10-Z0_)*t**.92-.22*R_*(1-t)-.012))
for i in range(40):
    t=.015+.90*(i/39)**.95; a=i*2.399+.5; r_=.036-.013*t; p=yuzey(t,a,.90); kure(p,r_,(YK,YA,YK,YL,YA,YF_)[i%6]); torna('Y_h',[(.006,r_-.003),(.006,r_+.008),(.0001,r_+.009)],YA,tuple(p),8)
for i in range(88): t=.01+.97*(i/87); a=i*.55; p=yuzey(t,a,.93)+Vector((0,0,.02)); kure(p,.0066,YI,6); BUL.append([*p])
# boncuk zincir
for i in range(260): t=.02+.92*i/259; a=-i*.135; p=yuzey(t,a,.955)+Vector((0,0,-.014*abs(math.sin(i*.135*3)))); kure(p,.0058,YA,6)
# yıldız
def yildiz_(c,R_,kal,don):
    P=[((R_ if i%2==0 else R_*.42)*math.sin(pi*i/5),(R_ if i%2==0 else R_*.42)*math.cos(pi*i/5)) for i in range(10)]; V=[Vector((x*math.cos(don),x*math.sin(don),z))+c for x,z in P]+[c+Vector((math.sin(don),-math.cos(don),0))*s*kal for s in(1,-1)]; F=[]
    for i in range(10): F+=[(i,(i+1)%10,10),((i+1)%10,i,11)]
    o=mesh('Y_yildiz',V,F,YA); b=bmesh.new(); b.from_mesh(o.data); bmesh.ops.recalc_face_normals(b,faces=b.faces[:]); b.to_mesh(o.data); b.free()
yildiz_(Vector((TX,TY,H_+.11)),.105,.028,.5)
# hediyeler
def hediye(x,y,z,w,d,h,rz,m,s):
    M=Matrix.Translation((x,y,z))@Matrix.Rotation(rz,4,'Z'); b0=len(NES); kutu('Y_hediye',-w/2,w/2,-d/2,d/2,0,h-.02,m); kutu('Y_hediye',-w/2-.004,w/2+.004,-d/2-.004,d/2+.004,h-.035,h,m)
    kutu('Y_serit',-.013,.013,-d/2-.0055,d/2+.0055,0,h+.0015,s); kutu('Y_serit',-w/2-.0055,w/2+.0055,-.013,.013,0,h+.0015,s)
    for a in(0,pi/2,pi,3*pi/2,pi/4,5*pi/4):   # fiyonk kulakları
        V=[];F=[];n=14; rr=.058 if a in(pi/4,5*pi/4) else .070
        for i in range(n+1):
            t=2*pi*i/n; q=rr*(1-math.cos(t))*.5; zz=.026*math.sin(t)*(1-.2*math.cos(t))+.022
            for sg in(-1,1): w_=sg*(.004+.011*math.sin(t/2)); V.append((q*math.cos(a)-w_*math.sin(a),q*math.sin(a)+w_*math.cos(a),h+zz))
        for i in range(n): F.append((2*i,2*i+1,2*i+3,2*i+2))
        mesh('Y_serit',V,F,s,duz=False)
    for o in NES[b0:]: o.matrix_world=M@o.matrix_world
hediye(-1.02,.40,0,.26,.22,.17,.35,YK,YA); hediye(-1.12,.16,0,.20,.20,.22,-.3,YL,YA); hediye(-1.00,.38,.17,.15,.13,.10,.9,YF_,YK); hediye(-1.47,.13,0,.24,.18,.13,.1,YF_,YK)
# --- pencere çelenkleri
def celenk(f,s0,s1,z_,sark,d0):
    n=int((s1-s0)/.032); P=[]
    for i in range(n+1): u=i/n; x=2*u-1; P.append(Vector(f(s0+(s1-s0)*u,z_-sark*(1-x*x),d0+.02*(1-x*x))))
    ic=(Vector(f(0,0,1))-Vector(f(0,0,0))).normalized()
    for i in range(n):
        t=(P[i+1]-P[i]).normalized(); u=ic.cross(t).normalized()
        for k in range(4):
            a=(k+.5*(i%2))*pi/3.2-.35+random.uniform(-.2,.2); y_=ic*math.sin(a)+u*math.cos(a); d=(y_*.85+t*(.75 if (i+k)%2 else -.75)).normalized(); b=d.cross(y_).normalized(); kart(P[i],d,(b+ic*.3).normalized(),.125*random.uniform(.85,1.1),.085,(ic*.8+Vector((0,0,.5))).normalized(),.12)
        if i%4==2: p=P[i]+ic*.052+u*random.uniform(-.03,.03); kure(p,.0070,YI,6); BUL.append([*p])
        if i%9==5: p=P[i]+ic*.046-Vector((0,0,.030)); kure(p,.021,(YK,YA)[i//9%2],10)
def fiyonk(f,s,z_,d0):
    for sg in(-1,1):
        V=[];F=[];n=14
        for i in range(n+1):
            t=2*pi*i/n; q=.085*(1-math.cos(t))*.5; zz=.034*math.sin(t)
            for w_ in(-1,1): V.append(f(s+sg*(q*.94+.004),z_+zz*.9+q*.22,d0+w_*(.006+.013*math.sin(t/2))+.018))
        for i in range(n): F.append((2*i,2*i+1,2*i+3,2*i+2))
        mesh('Y_fiyonk',V,F,YK,duz=False)
        V=[];F=[]
        for i in range(7): t=i/6; x=sg*(.008+.050*t+.010*math.sin(t*6)); V+=[f(s+x-.017,z_-.19*t-(0 if i<6 else .012*sg),d0+.022+.008*math.sin(t*7)),f(s+x+.017,z_-.19*t+(0 if i<6 else .012*sg),d0+.022+.008*math.sin(t*7))]
        for i in range(6): F.append((2*i,2*i+1,2*i+3,2*i+2))
        mesh('Y_fiyonk',V,F,YK,duz=False)
    kure(f(s,z_,d0+.030),.015,YK,10)
for f,L in ARK: celenk(f,.05,L-.05,2.395,.085,.055); fiyonk(f,.0,2.40,.10)
fiyonk(ARK[-1][0],ARK[-1][1],2.40,.10)
for f,g in((SOL,lambda y:y-YF),(SAG,lambda y:YS-y)):
    for y in PY: c=g(y); celenk(f,c-PW-.06,c+PW+.06,2.40,.10,.135); fiyonk(f,c-PW-.06,2.40,.135); fiyonk(f,c+PW+.06,2.40,.135)
me=bpy.data.meshes.new('Y_dal'); me.from_pydata(KV,[],KF_); me.materials.append(YD); ul=me.uv_layers.new(name='UVMap')
for l in me.loops: ul.data[l.index].uv=KU[l.vertex_index]
for p in me.polygons: p.use_smooth=True
me.normals_split_custom_set_from_vertices(KN); o=bpy.data.objects.new('Y_dal',me); col.objects.link(o); NES.append(o)
json.dump(BUL,open(O+'yilisik.json','w')); print('SUS',len(NES)-_b0,'kart',len(KF_),'ampul',len(BUL))
