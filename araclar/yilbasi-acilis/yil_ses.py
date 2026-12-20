# Yılbaşı sesleri: açılış müziği (Jingle Bells, J. Pierpont 1857, kamu malı; düzenleme ve sentez bize ait) + taş sesleri (yilbasi_01..18)
import numpy as np, os, sys, soundfile as sf
from scipy.signal import fftconvolve, butter, sosfilt
SR=44100; K=os.path.dirname(os.path.abspath(__file__))+'/acilis/ses/'; os.makedirs(K,exist_ok=True); rg=np.random.default_rng(7)
T=lambda s:np.arange(int(s*SR))/SR
def suz(x,f,tip,n=2): return sosfilt(butter(n,np.array(f)/(SR/2),tip,output='sos'),x)
def ekle(b,x,t,g=1,pan=0):
    i=int(t*SR); n=min(len(x),len(b)-i)
    if n<=0: return
    b[i:i+n,0]+=x[:n]*g*np.cos((pan+1)*np.pi/4)*1.414; b[i:i+n,1]+=x[:n]*g*np.sin((pan+1)*np.pi/4)*1.414
def kismi(f,P,s,atak=.001):
    t=T(s); y=sum(a*np.sin(2*np.pi*f*r*t+rg.uniform(0,6))*np.exp(-t/d) for r,a,d in P if f*r<17000); return y*np.minimum(1,t/atak)
def kutu(f,s=2.6):   # müzik kutusu dişi
    y=kismi(f,[(1,1,.50),(2.0,.16,.3),(3.01,.10,.22),(5.4,.16,.09),(8.9,.07,.04)],s); t=T(.012); y[:len(t)]+=rg.normal(0,.10,len(t))*np.exp(-t/.003); return y
def celesta(f,s=2.2): return kismi(f,[(1,1,.9),(4.0,.22,.25),(9.6,.06,.06)],s,.002)
def can(f,s=4.5,sn=1): return kismi(f,[(.5,.35,2.6*sn),(1,1,1.9*sn),(1.19,.35,1.3*sn),(1.5,.22,1.0*sn),(2.0,.5,.9*sn),(2.51,.18,.55*sn),(2.66,.14,.5*sn),(3.01,.16,.4*sn),(4.17,.12,.25*sn),(5.43,.07,.15*sn)],s,.002)
def camkure(f,s=1.2,sn=1): return kismi(f,[(1,1,.34*sn),(2.32,.5,.20*sn),(4.25,.28,.10*sn),(6.63,.15,.06*sn),(9.38,.08,.03*sn)],s,.0006)
def cingirak(g=1,n=9,s=.5,yay=.018):   # kızak çıngırağı: çok sayıda küçük metal zil
    y=np.zeros(int(s*SR))
    for k in range(n):
        f=rg.uniform(3600,7400); t0=abs(rg.normal(0,yay)); z=kismi(f,[(1,1,rg.uniform(.05,.11)),(1.48,.6,.05),(2.02,.4,.035)],s-.1,.0008); i=int(t0*SR); m=min(len(z),len(y)-i); y[i:i+m]+=z[:m]*rg.uniform(.4,1)
    return y*g/n*2.6
def tel(f,s,atak=.35,bir=.5):   # yumuşak yaylı zemin
    t=T(s); y=0
    for d in(-.004,0,.0045):
        ph=2*np.pi*f*(1+d)*t+.8*np.sin(2*np.pi*(4.8+d*90)*t)*.12; y=y+sum(np.sin(ph*k+k*d*900)/k**1.5 for k in range(1,9) if f*k<9000)
    z=np.minimum(1,t/atak)*np.minimum(1,np.maximum(0,(s-t)/bir)); return suz(y*z,3200,'low')/3
def yanki(b,s=2.2,islak=.22,bas=.018):
    n=int(s*SR); o=b.copy()
    for c in(0,1):
        h=rg.normal(0,1,n)*np.exp(-T(s)[:n]/(s/5.2)); h=suz(suz(h,5200,'low'),220,'high'); h[:int(bas*SR)]=0; h/=np.sqrt((h**2).sum()); o[:,c]+=islak*fftconvolve(b[:,c]*.75+b[:,1-c]*.25,h)[:len(b)]
    return o
def yaz(ad,b,tepe=.86,ogg=False):
    b=b/np.abs(b).max()*tepe
    n=int(.02*SR); b[-n:]*=np.linspace(1,0,n)[:,None] if b.ndim>1 else np.linspace(1,0,n)
    sf.write(K+ad,b,SR,**({'format':'OGG','subtype':'VORBIS'} if ad.endswith('ogg') else {})); print(ad,round(len(b)/SR,2))
N=lambda m:440*2**((m-69)/12)
# ---------------- AÇILIŞ MÜZİĞİ: 200 bpm, vuruş .3 sn; 1 ölçü giriş + 4 ölçü ezgi + son ----------------
def muzik():
    b=np.zeros((int(8.0*SR),2)); v=.3; t0=1.2; G=7   # sol majör (do'ya göre +7)
    mi,re,do,sol=76+G-12,74+G-12,72+G-12,79+G-12
    EZ=[(mi,0,1),(mi,1,1),(mi,2,2),(mi,4,1),(mi,5,1),(mi,6,2),(mi,8,1),(sol,9,1),(do,10,1.5),(re,11.5,.5),(mi,12,4)]
    for m,q,u in EZ:
        t=t0+q*v; ekle(b,kutu(N(m+12)),t,.34,-.12); ekle(b,celesta(N(m)),t,.22,.15); ekle(b,can(N(m),2.2,.35),t,.05,.3)
        if u>=2: ekle(b,kutu(N(m+24),1.2),t+v,.06,.5)
    # alt ses (üçlü altı) ve bas
    for m,q in((72,0),(72,2),(72,4),(72,6),(72,8),(76,9),(69,10),(71,11.5),(67,12)): ekle(b,kutu(N(m+G-12),1.8),t0+q*v,.13,.35)
    for q,m in((0,48),(2,55),(4,48),(6,55),(8,48),(10,45),(12,43),(14,50)): t=T(.5); f=N(m+G-12); ekle(b,(np.sin(2*np.pi*f*t)+.35*np.sin(4*np.pi*f*t))*np.exp(-t/.17)*np.minimum(1,t/.004),t0+q*v,.30)
    # giriş: yıldız tozu dizisi + kızak çıngırakları
    for k,m in enumerate((67,71,74,79,83,86,91,95)): ekle(b,celesta(N(m),1.6),.12+k*.13,.10+.012*k,-.7+k*.2)
    for k in range(-4,17):
        t=t0+k*v
        if t<0: continue
        g=.22 if k%2==0 else .13; g*=min(1,(k+5)/5); ekle(b,cingirak(1,9),t,g,-.25 if k%2 else .25); ekle(b,cingirak(1,6),t+v/2,g*.5,.1)
    # yaylılar
    for ms,q,u in(((55,59,62,67),-2,10),((55,59,62,67),8,2),((52,55,60,64),10,2),((55,59,62,67,71),12,12)):
        for j,m in enumerate(ms): ekle(b,tel(N(m),u*v+.25,.45),t0+q*v,.042,-.5+j*.3)
    # bitiş: tren durur; büyük çan + yükselen arp + şıkırtı
    te=t0+12*v
    for m,g in((55,.13),(67,.12),(74,.07)): ekle(b,can(N(m),3.1),te,g)
    for k,m in enumerate((67,71,74,79,83,86,91,95,98,103)): ekle(b,celesta(N(m),1.5),te+.28+k*.055,.10,-.6+k*.13)
    for k in range(30): ekle(b,camkure(rg.uniform(3200,8200),.5),te+.7+rg.uniform(0,1.0),.016,rg.uniform(-.9,.9))
    # lokomotif: yaklaşan çuf-çuf ve düdük (uzaktan, ezginin altında)
    t=.15; h=.17
    while t<4.9:
        q=t/4.9; s=.22; x=rg.normal(0,1,int(s*SR))*np.exp(-T(s)/.055)*np.minimum(1,T(s)/.008); x=suz(x,[160,900+1300*q],'band'); ekle(b,x,t,.05+.16*q**2,.1+.35*q); t+=h; h*=1+.0105*(1+2.6*q**3)
    x=rg.normal(0,1,int(1.5*SR)); tt=T(1.5); x=suz(x,[900,6500],'band')*np.exp(-tt/.5)*np.minimum(1,tt/.08); ekle(b,x,4.75,.07,.35)
    for t1,s in((.35,.35),(.82,.75)):
        tt=T(s); e=np.minimum(1,tt/.06)*np.minimum(1,np.maximum(0,(s-tt)/.16)); f0=1-.03*np.exp(-tt/.05); x=sum(a*np.sin(2*np.pi*np.cumsum(f*f0*(1+.004*np.sin(2*np.pi*5.5*tt)))/SR) for f,a in((392,.8),(493.9,1),(587.3,.9),(784,.35),(988,.22))); x=(x+suz(rg.normal(0,.8,len(tt)),[500,3000],'band'))*e; ekle(b,suz(x,2400,'low'),t1,.030,.2)
    b=yanki(b,2.4,.26); b=np.tanh(b*1.5/np.abs(b).max()*1.1)
    n=int(.9*SR); b[-n:]*=(np.cos(np.linspace(0,np.pi,n))*.5+.5)[:,None]; yaz('acilis_yilbasi.wav',b,.80)
# ---------------- TAŞ SESLERİ ----------------
def mono(s): return np.zeros((int(s*SR),2))
def tok(f=210,g=1): t=T(.16); return (np.sin(2*np.pi*(f*.8+f*.3*np.exp(-t/.02))*t)*np.exp(-t/.035)+suz(rg.normal(0,1,len(t)),3000,'low')*np.exp(-t/.005)*.5)*g   # taşın tahtaya değmesi
def karbas(s=.22,g=1):   # karda ayak sesi: gıcırtılı sıkışma
    t=T(s); y=suz(rg.normal(0,1,len(t)),[700,5200],'band')*np.minimum(1,t/.02)*np.exp(-t/.07); cr=np.zeros(len(t))
    for _ in range(46): i=int(rg.beta(1.6,3)*len(t)*.85); m=min(120,len(t)-i); cr[i:i+m]+=suz(rg.normal(0,1,m),[1500,7800],'band')*np.exp(-np.arange(m)/22)*rg.uniform(.4,1.5)
    gi=np.sin(2*np.pi*np.cumsum(620+240*np.sin(np.pi*t/s)+40*rg.normal(0,1,len(t)))/SR)*np.sin(np.pi*t/s)**2*.10; return (y*.6+cr+gi)*g
def citirti(s=.5,n=16):   # mum çıtırtısı
    y=suz(rg.normal(0,1,int(s*SR)),[300,1500],'band')*np.sin(np.pi*np.linspace(0,1,int(s*SR)))**2*.10
    for _ in range(n): i=int(rg.uniform(.02,.9)*len(y)); m=min(260,len(y)-i); y[i:i+m]+=suz(rg.normal(0,1,m),[1200,8000],'band')*np.exp(-np.arange(m)/rg.uniform(12,45))*rg.uniform(.3,1.4)
    return y
def nal(g=1):   # ren geyiği toynağı: karda boğuk tok
    t=T(.13); return (np.sin(2*np.pi*(150+130*np.exp(-t/.012))*t)*np.exp(-t/.028)+suz(rg.normal(0,1,len(t)),[900,4200],'band')*np.exp(-t/.014)*.5)*g
def kirik(s=.75,n=34):   # cam süs kırılması (yumuşak, küçük parçalar)
    y=mono(s); t=T(.05); ekle(y,suz(rg.normal(0,1,len(t)),2600,'high')*np.exp(-t/.009),0,.55)
    for k in range(n): ekle(y,camkure(rg.uniform(2600,9000),.35,.5),rg.exponential(.085),rg.uniform(.05,.26),rg.uniform(-.7,.7))
    return y
def ses(no,s,L,islak=.12,tepe=.75):
    b=mono(s)
    for x,t,g,*p in L:
        if x.ndim>1:
            i=int(t*SR); m=min(len(x),len(b)-i); b[i:i+m]+=x[:m]*g
        else: ekle(b,x,t,g,p[0] if p else 0)
    b=yanki(b,.9,islak); m=b.mean(1); yaz('yilbasi_%02d.ogg'%no,m,tepe)
def taslar():
    A=lambda *n:[(celesta(N(m),1.0),i*d,g) for i,(m,d,g) in enumerate(n)]
    # piyon: süs topu
    ses(1,.45,[(camkure(N(91),.45),0,.5),(camkure(N(98),.3),.05,.22)]); ses(2,.5,[(tok(260),0,.8),(camkure(N(88),.5),.004,.42)]); ses(3,.8,[(tok(200),0,.9),(kirik(),.015,.9)],.14)
    # at: kızak çıngırağı + toynak
    ses(4,.5,[(cingirak(1,10,.45,.02),0,1),(cingirak(1,8,.35,.02),.10,.6)]); ses(5,.7,[(nal(),0,.9),(nal(.8),.13,.8),(cingirak(1,11,.5,.02),.01,.8),(cingirak(1,9,.45,.02),.14,.7)]); ses(6,.95,[(nal(),0,.9),(nal(),.10,.9),(tok(150),.22,1.1),(cingirak(1,16,.6,.05),.02,1.1),(cingirak(1,16,.6,.06),.24,1.1)],.15)
    # fil: mum
    ses(7,.5,[(citirti(.42,9),0,1),(celesta(N(84),.4),.02,.14)]); ses(8,.62,[(tok(230),0,.8),(citirti(.5,15),.02,1),(celesta(N(79),.6),.01,.22)])
    t=T(.6); uf=suz(rg.normal(0,1,len(t)),[250,2400],'band')*np.sin(np.pi*np.minimum(1,t/.42))**2*np.exp(-t/.4); ses(9,.95,[(uf,0,1.3),(citirti(.5,18),.12,.8),(tok(170),.24,1),(celesta(N(74),.7),.25,.28),(celesta(N(71),.7),.34,.24)],.16)
    # kale: karda adım, kar kütlesi
    ses(10,.36,[(karbas(.24),0,1)],.06); ses(11,.6,[(karbas(.24),0,1),(karbas(.26),.20,1.05),(tok(140),.21,1.0)],.08); t=T(.9); ci=suz(rg.normal(0,1,len(t)),[60,900],'band')*np.minimum(1,t/.05)*np.exp(-t/.24); ses(12,1.05,[(karbas(.2),0,.8),(ci,.12,2.6),(tok(95),.14,1.8),(karbas(.45),.16,1.0)],.14)
    # vezir: cam çan, arp
    ses(13,.8,[(can(N(88),.8,.35),0,.5),(can(N(95),.7,.3),.07,.35)],.2); ses(14,.95,[(tok(240),0,.7),(can(N(83),.9,.4),.003,.5),(can(N(90),.8,.35),.08,.4),(can(N(95),.7,.3),.16,.32)],.2); ses(15,1.35,[(tok(160),0,1),(kirik(.6,20),.02,.5)]+[(can(N(m),1.1,.4),.06+i*.055,.42) for i,m in enumerate((79,83,86,91,95))],.24)
    # şah: derin çan
    ses(16,1.0,[(can(N(67),1.0,.45),0,.6)],.22); ses(17,1.25,[(tok(150),0,1),(can(N(62),1.2,.6),.003,.6),(cingirak(1,9,.4),.01,.25)],.22); ses(18,1.7,[(tok(110),0,1.4),(can(N(55),1.7,.8),.003,.7),(can(N(62),1.4,.6),.16,.5),(can(N(67),1.2,.5),.32,.45),(cingirak(1,14,.5),.02,.5)],.26)
muzik(); taslar()
