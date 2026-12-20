import numpy as np,cv2,math
from PIL import Image,ImageDraw
from scipy import ndimage as nd
from kosk_desen import *
H='kosk/h/'; F=lambda i:np.asarray(i.convert('RGB')).astype(np.float32)/255; kay=lambda a,ad:Image.fromarray((np.clip(a,0,1)*255+.5).astype('uint8')).save(H+ad+'.png')
Y=Image.open(H+'yildiz_d.png'); 
# iç alanın karo çizgileri: dikey/yatay parlak derz araması
a=F(Y); print('boyut',a.shape)
Y.crop((238,232,1812,1794)).resize((1536,1536),Image.LANCZOS).save(H+'yildizik_d.png')
h=Image.open(H+'hali_d.png'); w,hh=h.size; h.crop((14,22,w-16,hh-26)).resize((1448,2780),Image.LANCZOS).save(H+'hali_d.png')
g=cv2.cvtColor(F(Image.open(H+'hali_d.png')),cv2.COLOR_RGB2GRAY); normal(g-cv2.GaussianBlur(g,(0,0),6),4).save(H+'hali_n.png')
c=Image.open(H+'cintemani_d.png'); c.crop((20,60,1004,1004)).resize((1024,1024),Image.LANCZOS).save(H+'cintemani_d.png')
def cam(w_,h_,hc,k,C,zem,ad,parlak=1.):
    m=orgu(w_,h_,hc,k); L,A=bolge(m); DL=nd.distance_transform_edt(L>0); cx=nd.center_of_mass(np.ones_like(m),L,range(1,len(A))); a=np.zeros((h_,w_,3)); B=A[1:].max()
    for i in range(1,len(A)):
        y,x=cx[i-1]; s=A[i]/B; a[L==i]=C[0] if s>.55 else C[3] if s<.07 else C[1] if (int(x/(hc/2))+int(y/(hc/2)))%2 else C[2]
    a*=(.6+.4*np.clip(DL/(hc*.1),0,1))[...,None]; a=a*(1-m[...,None])+np.array(zem)*m[...,None]; kay(a,ad)
cam(512,1024,170.7,13,[(.95,.50,.08),(.75,.04,.05),(.03,.25,.80),(.05,.6,.5)],(.10,.08,.06),'revzen_d')
cam(512,512,128,12,[(1.,.66,.22),(.95,.28,.06),(1.,.80,.42),(.10,.62,.62)],(.16,.09,.03),'fener_d')
