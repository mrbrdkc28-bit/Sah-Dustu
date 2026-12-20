import numpy as np,cv2
from PIL import Image
from scipy import ndimage as nd
from kosk_desen import *
H='kosk/h/'; F=lambda i:np.asarray(i.convert('RGB')).astype(np.float32)/255; kay=lambda a,ad:Image.fromarray((np.clip(a,0,1)*255+.5).astype('uint8')).save(H+ad+'.png')
# MANZARA: fotoğraf + sağ bölümün aynası (vapursuz), gün batımı aydınlatması
a=cv2.fastNlMeansDenoisingColored(cv2.imread(H+'ham_bogaz.jpg'),None,3,5,5,11)[...,::-1].astype(np.float32)/255; h,w=a.shape[:2]
l=a**2.2; l=l*1.9; g=l.mean(2,keepdims=True); l=g+(l-g)*1.28; l*=np.array([1.06,.98,.95]); l=l/(1+l*.28)*1.12; a=np.clip(l,0,1)**(1/2.2)
b=a[:,int(w*.44):][:,::-1]; n=60; p=np.concatenate([a,b,a[:,int(w*.44):]],1); print(p.shape[1]/h)
p=cv2.resize(p,(5120,int(5120*h/p.shape[1])),interpolation=cv2.INTER_AREA); s=cv2.GaussianBlur(p,(0,0),1.6); kay(p+(p-s)*.5,'bogaz_d')
W=F(Image.open('oda/t/european_walnut_veneer_04_Diffuse.jpg').resize((1024,1024),Image.LANCZOS)); g=W.mean(2,keepdims=True); W=np.clip((g/g.mean())**1.5*np.array([.335,.205,.135]),0,1); kay(W,'ceviz_d')
m=F(Image.open('kosk/t/marble_01_Diffuse.jpg').resize((1024,1024),Image.LANCZOS)); g=m.mean(2,keepdims=True); kay(np.clip((g+(m-g)*.35)/g.mean()*np.array([.80,.78,.74]),0,1),'mermer_d')

# KAPAK: daha sakin; ceviz tonları + ince sedef
N=1024; m=orgu(N,N,N/4,8); L,A=bolge(m); bm=A[L]; B=A[1:].max(); DL=nd.distance_transform_edt(L>0); yd=bm>B*.55; kc=(L>0)&(bm<B*.1); pt=(L>0)&~yd&~kc; S=F(Image.open(H+'kakma_d.png')); rng=np.random.default_rng(3)
def sedef():
    n=sum(cv2.resize(rng.random((N//s+2,N//s+2)).astype(np.float32),(N,N),interpolation=cv2.INTER_CUBIC)*q for s,q in((90,.5),(40,.3),(14,.2))); t=2*np.pi*n*2.2; return np.clip(np.stack([.80+.07*np.cos(t),.79+.06*np.cos(t+2.1),.75+.08*np.cos(t+4.2)],2)*(.86+.28*n[...,None]),0,1)
S=sedef(); a=W*.80; a[yd]=(W*.42)[yd]; k=yd&(DL>12)&(DL<17); a[k]=S[k]; k=yd&(DL>34); a[k]=S[k]; a[kc]=S[kc]; a[pt]=(W*1.35)[pt]; k=pt&(DL>13)&(DL<16.5); a[k]=S[k]
a=a*(1-m[...,None])+np.array([.50,.36,.19])*m[...,None]; kay(a,'kapak_d'); normal(cv2.GaussianBlur((np.clip(DL/8,0,1)*.6+m*1.1).astype(np.float32),(0,0),1.2),2.6).save(H+'kapak_n.png')

# masa üstü: kakma dışındaki ahşap ceviz tonuna
from kosk_desen import *
t=F(Image.open(H+'masaust_d.png')); N=t.shape[0]; px=N/1.16; yy,xx=np.mgrid[0:N,0:N]; X=(xx-N/2+.5)/px; Y=(yy-N/2+.5)/px; AP=np.max([X*np.cos(q)+Y*np.sin(q) for q in [i*np.pi/4 for i in range(8)]],0); k=(AP<.4290)|(AP>.5070); wd=np.tile(W,(2,2,1))*1.25; t[k]=wd[k]; kay(t,'masaust_d')
c=F(Image.open(H+'koltuk_d.png')); mk=(c[...,2]>c[...,0]*2.0)[...,None]; kay(np.where(mk,np.clip(c*1.75,0,1),c),'koltuk_d')
