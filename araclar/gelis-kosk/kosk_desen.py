# Geometrik yıldız örgüsü (8 kollu) ve köşk dokuları
import numpy as np,math,sys
from PIL import Image,ImageDraw,ImageFilter
from scipy import ndimage as nd
def orgu(W,H,hucre,kalin,teta=67.5,ss=3):
    """4.8.8 döşemesi: sekizgen kenar ortalarından teta açıyla giren ışınlar. Çizgi maskesi (0..1) döner; hucre: sekizgen genişliği (piksel)"""
    w,h=W*ss,H*ss; a=hucre*ss; im=Image.new('L',(w,h),0); d=ImageDraw.Draw(im); k=max(1,round(kalin*ss)); th=math.radians(teta)
    s=a/(1+math.sqrt(2))   # kenar
    def cokgen(cx,cy,n,R,don):
        P=[(cx+R*math.cos(don+2*math.pi*i/n),cy+R*math.sin(don+2*math.pi*i/n)) for i in range(n)]
        for i in range(n):
            # komşu iki kenarın ortaları; içe ışınların kesişimi
            A,B,C=P[i],P[(i+1)%n],P[(i+2)%n]; m1=((A[0]+B[0])/2,(A[1]+B[1])/2); m2=((B[0]+C[0])/2,(B[1]+C[1])/2)
            e1=math.atan2(B[1]-A[1],B[0]-A[0]); e2=math.atan2(B[1]-C[1],B[0]-C[0])
            ic1=th; d1=e1+ic1; 
            v1=(math.cos(d1),math.sin(d1)); v2=(math.cos(e2-th),math.sin(e2-th)); D=v1[0]*v2[1]-v1[1]*v2[0]
            if abs(D)<1e-6: continue
            q=((m2[0]-m1[0])*v2[1]-(m2[1]-m1[1])*v2[0])/D; X=(m1[0]+v1[0]*q,m1[1]+v1[1]*q); d.line([m1,X,m2],fill=255,width=k,joint='curve')
    R8=s/2/math.sin(math.pi/8); R4=s/math.sqrt(2)
    for j in range(-1,int(h/a)+2):
        for i in range(-1,int(w/a)+2):
            cokgen((i+.5)*a,(j+.5)*a,8,R8,math.pi/8); cokgen(i*a,j*a,4,R4,0)
    return np.asarray(im.resize((W,H),Image.LANCZOS)).astype(np.float32)/255
def bolge(m,esik=.35):
    L,n=nd.label(m<esik); A=nd.sum(np.ones_like(m),L,range(n+1)); return L,A
def normal(h,g=3.):
    gy,gx=np.gradient(h*g); n=np.stack([-gx,gy,np.ones_like(gx)],2); n/=np.linalg.norm(n,axis=2,keepdims=True); return Image.fromarray(((n*.5+.5)*255).astype('uint8'))
if __name__=='__main__':
    m=orgu(900,900,300,10); L,A=bolge(m); o=np.zeros((900,900,3)); u=sorted(set(np.round(A[1:]/200)))[::-1]; print(u[:12])
    import colorsys
    for i in range(1,len(A)): o[L==i]=np.array(colorsys.hsv_to_rgb((round(A[i]/200)*.137)%1,.6,.8))*255
    o=o*(1-m[...,None])+255*m[...,None]; Image.fromarray(o.astype('uint8')).save('kosk/h/_orgu.png')
