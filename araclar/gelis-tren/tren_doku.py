import numpy as np, math
from PIL import Image,ImageDraw,ImageFilter,ImageOps
rs=np.random.RandomState(4); O='tren/h/'; T='tren/t/'
Image.MAX_IMAGE_PIXELS=None
def ac(p,s=None):
    i=Image.open(p).convert('RGB'); return i.resize(s,Image.LANCZOS) if s else i
def ton(im,hedef,k=1.0,doy=.35):
    """dokuyu hedef ortalama renge (sRGB 0-255) çek; k: damar karşıtlığı"""
    a=np.asarray(im).astype(float)/255; g=a.mean(2,keepdims=True); m=g.mean(); r=(g/m)**k; c=(a/a.mean((0,1)))*doy+(1-doy); o=np.array(hedef)/255*r*c
    return Image.fromarray((o.clip(0,1)*255).astype('uint8'))
def kaydet(im,ad): im.save(O+ad); print(ad,im.size)
S=2048
MAH=ton(ac(T+'sapele_veneer_Diffuse.jpg',(S,S)),(104,42,22),1.35); MAH_=ton(ac(T+'rosewood_veneer1_Diffuse.jpg',(S,S)),(88,30,16),1.0)
EBO=ton(ac(T+'smoke_speckled_veneer_Diffuse.jpg',(S,S)),(34,20,14),1.5); AKC=ton(ac(T+'white_maple_veneer_Diffuse.jpg',(S,S)),(205,160,100),1.2); GUL=ton(ac(T+'rosewood_veneer1_Diffuse.jpg',(S,S)),(148,66,30),1.0)
kaydet(MAH.resize((1024,1024)),'maun_d.png'); kaydet(EBO.resize((1024,1024)),'abanoz_d.png')
class Kakma:
    """SS kat büyük çizim; her parça kendi damar yönünde kaplama"""
    def __init__(s,w,h,zemin,ss=2): s.w,s.h,s.ss=w*ss,h*ss,ss; s.im=s.doku(zemin,0); s.met=Image.new('L',s.im.size,0)
    def doku(s,t,a,kay=(0,0)):
        n=int(max(s.w,s.h)*1.5); q=Image.new('RGB',(n,n)); tt=t.rotate(0)
        for x in range(0,n,S):
            for y in range(0,n,S): q.paste(tt,(x,y))
        q=q.rotate(a,Image.BICUBIC); x0=(n-s.w)//2+kay[0]%60; y0=(n-s.h)//2+kay[1]%60; return q.crop((x0,y0,x0+s.w,y0+s.h))
    def maske(s,P): m=Image.new('L',(s.w,s.h),0); ImageDraw.Draw(m).polygon([(x*s.ss,y*s.ss) for x,y in P],fill=255); return m
    def parca(s,P,t,a=0,par=1.0):
        m=s.maske(P); d=s.doku(t,a,(int(rs.randint(60)),int(rs.randint(60))))
        if par!=1: d=d.point(lambda v:min(255,int(v*par)))
        s.im.paste(d,(0,0),m)
    def cizgi(s,P,w=3,renk=(214,166,84),kapali=False):
        Q=[(x*s.ss,y*s.ss) for x,y in P]; Q=Q+[Q[0]] if kapali else Q; ww=max(1,round(w*s.ss)); ImageDraw.Draw(s.im).line(Q,fill=renk,width=ww,joint='curve'); ImageDraw.Draw(s.met).line(Q,fill=255,width=ww,joint='curve')
    def bitir(s,ad,ro=70):
        w,h=s.w//s.ss,s.h//s.ss; im=s.im.resize((w,h),Image.LANCZOS); me=s.met.resize((w,h),Image.LANCZOS); kaydet(im,ad+'_d.png')
        r=np.asarray(me).astype(float)/255; a=np.stack([np.full_like(r,255),ro*(1-r)+62*r,255*r],2); Image.fromarray(a.astype('uint8')).save(O+ad+'_a.png')
cs=lambda a:(math.cos(a),math.sin(a))
def yelpaze(K,cx,cy,r0,r1,a0,a1,n,tt,cz=3,yarim=False):
    """ışın demeti: n dilim, sırayla iki kaplama"""
    for i in range(n):
        a,b=a0+(a1-a0)*i/n,a0+(a1-a0)*(i+1)/n; R=r1 if not(yarim and i%2) else r0+(r1-r0)*.86
        P=[(cx+r0*cs(a)[0],cy-r0*cs(a)[1])]+[(cx+R*cs(a+(b-a)*j/8)[0],cy-R*cs(a+(b-a)*j/8)[1]) for j in range(9)]+[(cx+r0*cs(b-(b-a)*j/4)[0],cy-r0*cs(b-(b-a)*j/4)[1]) for j in range(5)]
        K.parca(P,tt[i%len(tt)],math.degrees((a+b)/2)+90 if True else 0,1-.06*(i%3)); K.cizgi(P,cz,kapali=True)
# 1) dikey kakma pano 1024x2048 : basamaklı gökdelen + üstte güneş
w,h=1024,2048; K=Kakma(w,h,MAH_); cx=w/2
K.cizgi([(34,34),(w-34,34),(w-34,h-34),(34,h-34)],5,kapali=True); K.cizgi([(54,54),(w-54,54),(w-54,h-54),(54,h-54)],2,kapali=True)
yelpaze(K,cx,700,150,440,math.radians(6),math.radians(174),13,[AKC,GUL,EBO],3,True)
yelpaze(K,cx,700,0,150,0,math.pi,1,[EBO],4); yelpaze(K,cx,700,0,92,0,math.pi,1,[AKC],4)
for i,(hw,y0) in enumerate([(392,1000),(304,900),(216,800),(128,712)]):
    P=[(cx-hw,h-110),(cx-hw,y0),(cx+hw,y0),(cx+hw,h-110)]; K.parca(P,[EBO,GUL,EBO,AKC][i],90); K.cizgi(P,4)
for dx in(-64,-32,0,32,64): K.cizgi([(cx+dx,820),(cx+dx,h-110)],2.5)
for s in(-1,1):
    for k in(0,1,2): x=cx+s*(172-k*0+k*0); 
    K.cizgi([(cx+s*172,900),(cx+s*172,h-110)],2.5); K.cizgi([(cx+s*260,980),(cx+s*260,h-110)],2.5); K.cizgi([(cx+s*348,1060),(cx+s*348,h-110)],2.5)
K.cizgi([(80,h-110),(w-80,h-110)],5)
K.bitir('pano')
# 2) geniş alt pano 1024x512: iki köşe yelpaze + eşkenar
w,h=1024,512; K=Kakma(w,h,MAH_); K.cizgi([(22,22),(w-22,22),(w-22,h-22),(22,h-22)],4,kapali=True)
yelpaze(K,w/2,h-24,70,400,math.radians(14),math.radians(166),11,[GUL,AKC,EBO],3,True); yelpaze(K,w/2,h-24,0,70,0,math.pi,1,[EBO],4)
for s in(0,1):
    for r in(70,110,150): K.cizgi([((22+r*cs(a/10*math.pi/2)[0]) if s==0 else (w-22-r*cs(a/10*math.pi/2)[0]),22+r*cs(a/10*math.pi/2)[1]) for a in range(11)],3)
K.bitir('altpano')
# 3) kuşak 1024x256 yatay tekrar: yan yana yelpaze
w,h=1024,256; K=Kakma(w,h,EBO)
for i in range(-1,5): yelpaze(K,i*256+128,h-18,34,124,0,math.pi,9,[AKC,GUL],2.5); yelpaze(K,i*256+128,h-18,0,34,0,math.pi,1,[EBO],3)
for i in range(0,5): yelpaze(K,i*256,18,24,92,math.pi,2*math.pi,7,[GUL,EBO],2.5); yelpaze(K,i*256,18,0,24,math.pi,2*math.pi,1,[AKC],3)
for y in(10,18,h-18,h-10): K.cizgi([(0,y),(w,y)],4 if y in(10,h-10) else 2)
K.bitir('kusak')
# 4) masa üstü 2048: 24 dilim abanoz/gül güneş + halka
w=2048; K=Kakma(w,w,EBO,1); c=w/2; n=24
for i in range(n):
    a,b=2*math.pi*i/n,2*math.pi*(i+1)/n; P=[(c,c)]+[(c+1000*cs(a+(b-a)*j/6)[0],c-1000*cs(a+(b-a)*j/6)[1]) for j in range(7)]; K.parca(P,GUL,math.degrees((a+b)/2)+90,.62+.20*(i%2))
hal=[(c+930*cs(2*math.pi*i/180)[0],c-930*cs(2*math.pi*i/180)[1]) for i in range(180)]; ic=[(c+790*cs(2*math.pi*i/180)[0],c-790*cs(2*math.pi*i/180)[1]) for i in range(180)]
N=48
for i in range(N):
    a,b=2*math.pi*i/N,2*math.pi*(i+1)/N; m=(a+b)/2; p=lambda r,t:(c+r*cs(t)[0],c-r*cs(t)[1])
    K.parca([p(800,a),p(925,a),p(925,m),p(925,b),p(800,b)],EBO,math.degrees(m)); K.parca([p(806,a),p(918,m),p(806,b)],AKC,math.degrees(m)+90); K.cizgi([p(806,a),p(918,m),p(806,b)],2)
for r,q in((796,6),(928,6),(960,3)): K.cizgi([(c+r*cs(2*math.pi*i/360)[0],c-r*cs(2*math.pi*i/360)[1]) for i in range(361)],q)
K.bitir('masaust',48)
# 5) halı 1024 karo: lacivert, altın/krem pullar
w=2048; im=Image.new('RGB',(w,w),(17,24,46)); D=ImageDraw.Draw(im); R=256
def pul(cx,cy):
    for r,q in((R,(176,132,62)),(R-10,(20,29,56)),(R-44,(150,110,52)),(R-50,(17,24,46)),(R-92,(196,178,140)),(R-98,(26,40,74)),(R-150,(176,132,62)),(R-158,(58,26,30)),(R-206,(196,178,140))): D.ellipse([cx-r,cy-r,cx+r,cy+r],fill=q)
    for i in range(-4,5):
        a=math.pi/2+i*.30; D.line([(cx+100*cs(a)[0],cy-100*cs(a)[1]),(cx+(R-48)*cs(a)[0],cy-(R-48)*cs(a)[1])],fill=(150,110,52),width=5)
for j in range(-2,18):
    y=(j)*128+R//2*0
    for i in range(-1,6): pul(i*512+(256 if j%2 else 0),y)
a=np.asarray(im.resize((1024,1024),Image.LANCZOS)).astype(float); n=rs.normal(0,1,(1024,1024)); n2=np.asarray(Image.fromarray((rs.rand(128,128)*255).astype('uint8')).resize((1024,1024),Image.BICUBIC)).astype(float)/255-.5
a=a*(1+.10*n[...,None]+.16*n2[...,None]); kaydet(Image.fromarray(a.clip(0,255).astype('uint8')),'hali_d.png')
# 6) kumaşlar
v=np.asarray(ac(T+'velour_velvet_Diffuse.jpg',(1024,1024))).astype(float).mean(2); v=v/v.mean()
for ad,c in(('kadife',(168,112,34)),('lacivert',(24,38,78))): kaydet(Image.fromarray((np.array(c)*(v[...,None]**1.6)).clip(0,255).astype('uint8')),ad+'_d.png')
# 7) buzlu cam (ışıklı): dikey yiv
x=np.arange(512); g=.82+.18*np.abs(np.sin(x/512*math.pi*16)); y=np.linspace(0,1,512)[:,None]; f=(g[None,:]*(.78+.22*np.sin(y*math.pi)))[...,None]*np.array([255,206,138]); kaydet(Image.fromarray(f.clip(0,255).astype('uint8')),'buzlu_d.png')
# 8) kar + ray yatağı 1024 (4 m x 8 m değil: enine 6 m, boyuna 6 m), mavi gölge tonu
s=np.asarray(ac(T+'snow_02_Diffuse.jpg',(1024,1024))).astype(float).mean(2); s=np.maximum(s/s.mean(),.93); kaydet(Image.fromarray((np.array((122,146,178))*(s[...,None]**2.2)).clip(0,255).astype('uint8')),'kar_d.png')
# 9) dağ manzarası: aynalı ikili, altı ormanda biter
d=ac(O+'ham_dag40.jpg'); W,H=d.size; d=d.crop((0,int(H*.0),W,int(H*.70))); d=d.resize((2048,int(2048*d.height/d.width)),Image.LANCZOS); 
g=np.asarray(d).astype(float); ust=ImageFilter.GaussianBlur(40); ek=520; sat=np.asarray(d.crop((0,0,2048,40)).resize((2048,1)).filter(ImageFilter.GaussianBlur(30))).astype(float); kk=np.linspace(.80,1,ek)[:,None,None]; gok=np.repeat(sat,ek,0)*kk+rs.normal(0,1.2,(ek,2048,1)); g=np.concatenate([gok,g]); d=Image.fromarray(g.clip(0,255).astype('uint8'))
m=ImageOps.mirror(d); q=Image.new('RGB',(4096,d.height)); q.paste(d,(0,0)); q.paste(m,(2048,0)); kaydet(q,'dag_d.png')
W=Image.new('RGB',(2000,1400),(60,60,60)); x=0
for n_,s_ in(('pano_d',(350,700)),('altpano_d',(700,350)),('masaust_d',(700,700))): W.paste(Image.open(O+n_+'.png').resize(s_),(x,0)); x+=s_[0]+10
W.paste(Image.open(O+'kusak_d.png').resize((700,175)),(360,360)); W.paste(Image.open(O+'hali_d.png').resize((640,640)),(0,720)); W.paste(Image.open(O+'kadife_d.png').resize((300,300)),(650,720)); W.paste(Image.open(O+'maun_d.png').resize((300,300)),(960,720)); W.paste(Image.open(O+'kar_d.png').resize((300,300)),(1270,720)); W.paste(q.resize((1300,int(1300*q.height/4096))),(650,1030)); W.save('kk.jpg')
