s=open('tren_kur.py',encoding='utf8').read()
def r(a,b,n=1):
    global s
    assert s.count(a)>=1,a[:80]; s=s.replace(a,b)
# yüksek pencere, yüksek tavan
r("H1,RISE=2.28,.66","H1,RISE=2.62,.50"); r("Z0,Z1=.80,2.00","Z0,Z1=.80,2.32"); r(",1.625,1.65,MA,.004)",",1.90,1.925,MA,.004)"); r(",1.633,1.642,AL,0)",",1.908,1.917,AL,0)")
r("serit('kusak',0,L,2.085,2.235,f,.006,KU,.60)","serit('kusak',0,L,2.415,2.565,f,.006,KU,.60)"); r("2.07,2.085,EB,.004)","2.40,2.415,EB,.004)")
r(".985,1.985,f,.008,PN); cita_(f,c-w/2,c+w/2,.975,1.995)",".985,2.195 if 0 else .985+(w*.98)*2,f,.008,PN); cita_(f,c-w/2,c+w/2,.975,.995+(w*.98)*2)")
r("[(.045,2.04),(.050,2.05),(.050,2.065),(.045,2.075)]","[(.045,2.37),(.050,2.38),(.050,2.395),(.045,2.405)]")
r("z=.72+t*(2.065-.72)","z=.72+t*(2.39-.72)"); r(",2.03,2.075,EB,.008)",",2.355,2.40,EB,.008)"); r(",2.036,2.046,AL,0)",",2.362,2.372,AL,0)"); r("(z-1.12)/.22","(z-1.16)/.26")
r("KR=mal('krem',renk=(.74,.66,.50)","KR=mal('krem',renk=(.66,.54,.36)")
r("isil(BZ,3.2)","isil(BZ,2.6)"); r("isil(DG,1.35,True)","isil(DG,2.9,True)"); r("isil(KA,.95,True)","isil(KA,2.0,True)"); r("q=isil(m,.80,True)","q=isil(m,1.5,True)")
# koltuk: yay + düz kollar
i=s.index("    NK=13;"); j=s.index("    m=len(kes)"); s=s[:i]+"""    NK=15; DZ=.285; RA=.338; TOP=2*DZ+pi*RA; nn=NK*10; V=[];F=[];U=[]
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
"""+s[j:]
r("P=[(.385*math.cos(A0+(A1-A0)*i/na),.385*math.sin(A0+(A1-A0)*i/na)) for i in range(na+1)]+[(-.27,-.315),(.27,-.315)]","P=[tuple(yol(i/na)[0]+yol(i/na)[1]*.05) for i in range(na+1)]")
r("mesh('koltuk',[(-.268,-.308,.115),(.268,-.308,.115),(.268,-.308,.335),(-.268,-.308,.335)],[(0,1,2,3)],KF)","yastik4('koltuk',[(-.285,-.262,.115),(.285,-.262,.115),(.285,-.262,.35),(-.285,-.262,.35)],.05,KF)")
# dağ: 36 derece/foto, ufka göre
i=s.index("RR=390;"); j=s.index("random.seed(5)"); s=s[:i]+"""from struct import unpack as _u
dw,dh=_u('>II',open(O+'h/dag_d.png','rb').read(24)[16:24]); FG=40; RR=390; GZ=1.45; zalt=GZ+RR*math.tan(math.radians(-4.2)); zh=RR*math.radians(FG)*dh/(dw/2); V=[];F=[];uv=[]; n=110
for i in range(n+1): a=math.radians(-110+i*2); V+=[(RR*math.sin(a),RR*math.cos(a),zalt),(RR*math.sin(a),RR*math.cos(a),zalt+zh)]
ua=lambda a:(a+31+FG/2)/(2*FG)
for i in range(n): a0=-110+i*2; a1=a0+2; F.append((2*i,2*i+2,2*i+3,2*i+1)); uv+=[(ua(a0),0),(ua(a1),0),(ua(a1),1),(ua(a0),1)]
o=mesh('dag',V,F,DG)
for i,c in enumerate(uv): o.data.uv_layers[0].data[i].uv=c
"""+s[j:]
i=s.index("for s in(-1,1):\n    for k in range(150)"); j=s.index("for k in range(8): y=4+k*34"); s=s[:i]+"""for s in(-1,1):
    for k in range(420):
        y=random.uniform(-20,230); x=s*random.uniform(8,75); h=random.uniform(5,10)*(.7 if abs(x)<14 else 1); d=math.hypot(x-1.4,y+2.4); az=math.degrees(math.atan2(x-1.4,y+2.4)); el=(h-2.6)/d
        if -50<az<12 and el>.062 and random.random()>.03: continue
        if random.random()<.35 and d<60: continue
        agac(x,y,h,random.randrange(3))
"""+s[j:]
open('tren_kur.py','w',encoding='utf8').write(s)
t=open('tren_isik.py',encoding='utf8').read()
t=t.replace("SIC=(1,.66,.36)","SIC=(1,.58,.27)").replace("34*s*s","40*s*s").replace("(x,y,z),6,SIC","(x,y,z),8,SIC").replace("(x,y,z),9,SIC","(x,y,z),12,SIC").replace("oyun(.52,.16,60,9,6.4)","oyun(.52,.065,60,9,6.4)").replace("oyun(.58,.20,53,5,3)","oyun(.58,.11,53,7,3)").replace("y,1.45),30,MV,1.05","y,1.6),26,MV,1.05").replace("exposure=.2","exposure=.25")
open('tren_isik.py','w',encoding='utf8').write(t)
d=open('tren_doku.py',encoding='utf8').read()
d=d.replace("m=ImageOps.mirror(d); q=Image.new('RGB',(4096,d.height))","""
g=np.asarray(d).astype(float); ust=ImageFilter.GaussianBlur(40); ek=520; sat=np.asarray(d.crop((0,0,2048,40)).resize((2048,1)).filter(ImageFilter.GaussianBlur(30))).astype(float); kk=np.linspace(.80,1,ek)[:,None,None]; gok=np.repeat(sat,ek,0)*kk+rs.normal(0,1.2,(ek,2048,1)); g=np.concatenate([gok,g]); d=Image.fromarray(g.clip(0,255).astype('uint8'))
m=ImageOps.mirror(d); q=Image.new('RGB',(4096,d.height))""").replace("np.array([255,226,178])","np.array([255,206,138])")
open('tren_doku.py','w',encoding='utf8').write(d)
