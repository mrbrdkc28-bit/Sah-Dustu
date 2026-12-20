import numpy as np,math,glob,os,random
from PIL import Image,ImageDraw,ImageFilter
from scipy import ndimage as nd
from kosk_desen import *
Image.MAX_IMAGE_PIXELS=None
H='kosk/h/'; rng=np.random.default_rng(5)
ac=lambda f:Image.open(f).convert('RGB'); F=lambda i:np.asarray(i).astype(np.float32)/255; kay=lambda a,ad:(Image.fromarray((np.clip(a,0,1)*255+.5).astype('uint8')).save(H+ad+'.png'),a)[1]
def beyaz(a,hedef=(.90,.90,.86),y=92):   # çini zemini nötr beyaza
    l=a.mean(2); k=l>np.percentile(l,y-12); r=np.median(a[k],0); a=a*np.array(hedef)/r; g=a.mean(2,keepdims=True); return np.clip(g+(a-g)*1.12,0,1)
def duz(a,r=160):   # fotoğraftaki ışık dalgasını gider
    l=a.mean(2); b=cv2.GaussianBlur(cv2.dilate(cv2.resize(l.astype(np.float32),(256,256),interpolation=cv2.INTER_AREA),np.ones((9,9))),(0,0),24); b=cv2.resize(b,l.shape[::-1],interpolation=cv2.INTER_CUBIC); return a/(b/b.mean())[...,None]
import cv2
# ÇİNİLER
im=ac(H+'ham_c_yildiz.jpg'); Y=beyaz(duz(F(im.transform((2048,2048),Image.QUAD,(183,152,180,2634,2706,2640,2700,150),Image.BICUBIC)))); kay(Y,'yildiz_d')
im=ac(H+'ham_c_cinar.jpg'); Y2=beyaz(duz(F(im.transform((2048,2048),Image.QUAD,(140,130,128,2955,2985,2960,2975,130),Image.BICUBIC)))); kay(Y2,'cinar_d')
im=ac(H+'ham_c_vazo.jpg'); kay(beyaz(F(im.resize((1268,2048),Image.LANCZOS))),'vazo_d')
b=Y[8:210,:]; kay(b,'_bordur')
# bordürden tekrarlanan parça: karo sınırları arası
kay(F(Image.fromarray((Y[14:206,512:1024]*255).astype('uint8')).resize((1024,384),Image.LANCZOS)),'bordur_d')
# HALI: koyu lacivert zemin, altın desen
im=ac(H+'ham_hali.jpg'); s=im.size[0]/281; q=lambda x,y:((x-960-1)*s,(y-560)*s)
a=F(im.transform((1400,2688),Image.QUAD,(*q(977,577),*q(977,1083),*q(1225,1083),*q(1226,578)),Image.BICUBIC))
hsv=cv2.cvtColor(a,cv2.COLOR_RGB2HSV); h,s_,v=hsv[...,0],hsv[...,1],hsv[...,2]; kir=np.clip((30-np.minimum(h,360-h))/14,0,1)*np.clip((s_-.18)/.12,0,1)   # bordo zemin
l=a.mean(2); l=l/np.percentile(l,97); koyu=np.stack([.050+.07*l,.105+.15*l,.20+.27*l],2)*np.clip(l*1.5,.35,1.25)[...,None]
g=a.mean(2,keepdims=True); ac_=np.clip((g+(a-g)*1.7)*np.array([1.75,1.62,1.35]),0,1); o=ac_*(1-kir[...,None])+koyu*kir[...,None]; kay(o,'hali_d')
g=cv2.cvtColor(o.astype(np.float32),cv2.COLOR_RGB2GRAY); normal(g-cv2.GaussianBlur(g,(0,0),6),4).save(H+'hali_n.png')
# KUMAŞ: çintemani kadife yastık
im=ac(H+'ham_cintemani.jpg'); k=3343/476.; c=im.crop((int((1495-1440)*k),int((595-560)*k),int((1850-1440)*k),int((595-560+355)*k))).resize((1024,1024),Image.LANCZOS); a=F(c); g=a.mean(2,keepdims=True); a=np.clip((g+(a-g)*1.25)*1.18,0,1); kay(a,'cintemani_d')
# KOLTUK: koyu turkuaz kadife
p='kosk/m/ArmChair_01/textures/'; print(os.listdir(p)); im=ac(glob.glob(p+'*diff*')[0]); a=F(im); l=a.mean(2); sat=a.max(2)-a.min(2)
m=((cv2.GaussianBlur(l,(0,0),5)>.30)).astype('uint8')*255; m=cv2.morphologyEx(cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((9,9))),cv2.MORPH_CLOSE,np.ones((15,15))); mk=(cv2.GaussianBlur(m,(0,0),1.6)/255.)[...,None]
t=l/np.median(l[m>128]); kum=np.array([.020,.185,.205])*np.clip(t,0,1.7)[...,None]**1.5; ahs=a*np.array([1.15,.95,.8]); o=ahs*(1-mk)+kum*mk; kay(o,'koltuk_d'); Image.fromarray(m).resize((700,700)).save(H+'_kmaske.png')
arm=glob.glob(p+'*arm*'); 
if arm: ar=F(ac(arm[0])); kk=cv2.resize(mk[...,0],ar.shape[1::-1])[...,None]; kay(ar*(1-kk)+np.stack([ar[...,0],np.full(ar.shape[:2],.88),np.zeros(ar.shape[:2])],2)*kk,'koltuk_a')
# AHŞAP: sıcak ceviz
w=F(ac('oda/t/european_walnut_veneer_04_Diffuse.jpg').resize((1024,1024),Image.LANCZOS)); g=w.mean(2,keepdims=True); W=np.clip((g+(w-g)*1.2)*np.array([1.02,.82,.66])*1.05,0,1); kay(W,'ceviz_d')
K=np.clip((g/g.mean())**1.6*np.array([.115,.062,.040]),0,1)   # koyu ceviz (kakma zemini)
def sedef(h,w_):   # sedef: yanardöner açık
    n=sum(cv2.resize(rng.random((h//s+2,w_//s+2)).astype(np.float32),(w_,h),interpolation=cv2.INTER_CUBIC)*q for s,q in((90,.5),(40,.3),(14,.2)))
    t=2*math.pi*n*2.2; return np.clip(np.stack([.86+.07*np.cos(t),.85+.06*np.cos(t+2.1),.82+.09*np.cos(t+4.2)],2)*(.86+.28*n[...,None]),0,1)
dose=lambda a,h,w_:np.tile(a,(h//a.shape[0]+1,w_//a.shape[1]+1,1))[:h,:w_]
# KÜNDEKÂRİ / kakma kapak: ceviz zemin, sedef yıldız, fildişi şerit
N=1024; m=orgu(N,N,N/4,9); L,A=bolge(m); bm=A[L]; S=sedef(N,N); zem=dose(W,N,N)*.62; yd=(bm>np.percentile(A[1:],96)*.8)&(L>0); kc=(L>0)&(bm<900)
DL=nd.distance_transform_edt(L>0); a=zem.copy(); ic=yd&(DL>7); a[ic]=(dose(K,N,N)*1.0)[ic]; a[kc]=S[kc]
pent=(L>0)&~yd&~kc; icp=pent&(DL>15); a[icp]=S[icp]*.96; a=a*(1-m[...,None])+np.array([.80,.69,.47])*m[...,None]; kay(a,'kakma_d')
h=np.clip(DL/7,0,1)*.6+m*1.0; normal(cv2.GaussianBlur(h.astype(np.float32),(0,0),1.2),2.2).save(H+'kakma_n.png'); r=np.full((N,N),.46); r[icp|kc]=.20; me=m*.0; kay(np.stack([np.ones((N,N)),r,me],2),'kakma_a')
# TAVAN: altın çıta, turkuaz-kırmızı zemin
m=orgu(N,N,N/4,11); L,A=bolge(m); bm=A[L]; DL=nd.distance_transform_edt(L>0); yd=(bm>np.percentile(A[1:],96)*.8)&(L>0); kc=(L>0)&(bm<900); g=dose(W.mean(2,keepdims=True)/W.mean(),N,N)
a=np.ones((N,N,3))*np.array([.045,.20,.19]); a[yd]=(.30,.035,.030); a[kc]=(.62,.46,.18); a*=.72+.28*g
for j in range(5):   # yıldız göbeklerine altın çiçek
    for i in range(5):
        cx,cy=(i+.5)*N/4,(j+.5)*N/4; yy,xx=np.mgrid[0:N,0:N]; R=np.hypot(xx-cx,yy-cy); T=np.arctan2(yy-cy,xx-cx); k=np.clip((34*(.72+.28*np.abs(np.cos(4*T)))-R)/2,0,1)*np.clip((R-9)/2,0,1); a=a*(1-k[...,None])+np.array([.74,.55,.22])*k[...,None]
a=a*(1-m[...,None])+np.array([.78,.56,.22])*m[...,None]; kay(a,'tavan_d'); normal(cv2.GaussianBlur((m*1.0).astype(np.float32),(0,0),2),3.5).save(H+'tavan_n.png'); kay(np.stack([np.ones((N,N)),.62-.28*m,m*.75],2),'tavan_a')
# KALEM İŞİ: rumi karosundan tek renk şablon, sıva üstüne
im=ac(H+'ham_c_rumi.jpg'); k=4289/476.; c=F(im.crop((int(30*k),int(22*k),int(448*k),int(440*k))).resize((512,512),Image.LANCZOS)); mv=np.clip((c[...,0]*-1+c[...,2]+.02)/.35,0,1)*np.clip((.75-c.mean(2))/.3,0,1); tr=np.clip((c[...,0]-c[...,2]-.15)/.25,0,1)
sv=F(ac('kosk/t/white_plaster_02_Diffuse.jpg').resize((512,512),Image.LANCZOS)); sv=sv/sv.mean((0,1))*np.array([.80,.74,.62]); o=sv*(1-.82*mv[...,None])+np.array([.10,.25,.36])*.82*mv[...,None]; o=o*(1-.8*tr[...,None])+np.array([.62,.20,.11])*.8*tr[...,None]; kay(o,'kalem_d')
kay(F(ac('kosk/t/white_plaster_02_Diffuse.jpg').resize((1024,1024),Image.LANCZOS))/F(ac('kosk/t/white_plaster_02_Diffuse.jpg')).mean((0,1))*np.array([.80,.74,.62]),'siva_d')
# REVZEN: renkli cam, alçı şebeke
w_,h_=512,768; m=orgu(w_,h_,w_/4,13); L,A=bolge(m); C=[(.9,.10,.06),(.05,.35,.85),(1.,.62,.10),(.06,.60,.45),(.95,.85,.55)]; a=np.zeros((h_,w_,3)); a3=sorted(set(np.round(np.log(A[1:]+1),1)))
cx=nd.center_of_mass(np.ones_like(m),L,range(1,len(A)))
for i in range(1,len(A)):
    y,x=cx[i-1]; s=A[i]; c=C[0] if s>5000 else C[2] if s<420 else C[1] if (int(x//(w_/8))+int(y//(w_/8)))%2 else C[3]
    a[L==i]=c
DL=nd.distance_transform_edt(L>0); a*=(.75+.25*np.clip(DL/14,0,1))[...,None]; a=a*(1-m[...,None])+np.array([.10,.085,.07])*m[...,None]; kay(a,'revzen_d')
# MASA ÜSTÜ: sekizgen. 2048 px = 1.16 m
N=2048; px=N/1.16; yy,xx=np.mgrid[0:N,0:N]; X=(xx-N/2+.5)/px; Yy=(yy-N/2+.5)/px; AP=np.max([X*math.cos(t)+Yy*math.sin(t) for t in [i*math.pi/4 for i in range(8)]],0)   # merkeze sekizgen uzaklığı
a=dose(W,N,N)*.80; m=orgu(N,N,N/1.16*.0875,5.5); L,A=bolge(m); bm=A[L]; S=sedef(N,N); DL=nd.distance_transform_edt(L>0); med=np.percentile(A[1:],97); yd=(L>0)&(bm>med*.8); kc=(L>0)&(bm<med*.12); pt=(L>0)&~yd&~kc
o=dose(K,N,N).copy(); o[pt&(DL>4)]=S[pt&(DL>4)]; o[kc]=S[kc]; o[yd]=(dose(W,N,N)*.55)[yd]; yi=yd&(DL>8)&(DL<12); o[yi]=S[yi]; o=o*(1-m[...,None])+np.array([.60,.44,.22])*m[...,None]
br=(AP>.4375)&(AP<.4985); a[br]=o[br]
def serit(r0,r1,c):
    k=np.clip((AP-r0)*px,0,1)*np.clip((r1-AP)*px,0,1); return k[...,None],c
for r0,r1,c in((.4325,.4375,S),(.4295,.4312,np.array([.60,.44,.22])),(.4985,.5035,S),(.5048,.5064,np.array([.60,.44,.22]))): k,c=serit(r0,r1,c); a=a*(1-k)+c*k
# iç köşelerde küçük sedef yıldızlar ve ince ikinci şerit yok: tahta burada durur
kay(a,'masaust_d'); al=br&((pt&(DL>4))|kc); r=np.full((N,N),.30); r[al]=.14; kay(np.stack([np.ones((N,N)),r,np.zeros((N,N))],2)[::2,::2],'masaust_a')
W_=Image.new('RGB',(2000,1400)); x=y=0
for n in ('yildiz_d','cinar_d','vazo_d','bordur_d','hali_d','cintemani_d','koltuk_d','_kmaske','ceviz_d','kakma_d','tavan_d','kalem_d','revzen_d','masaust_d'):
    i=Image.open(H+n+'.png').convert('RGB'); i.thumbnail((395,460)); W_.paste(i,(x,y)); x+=400
    if x>=2000: x=0; y+=466
W_.save(H+'_bak.jpg',quality=88)
