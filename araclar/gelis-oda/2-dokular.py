from PIL import Image,ImageFilter,ImageDraw,ImageFont
import numpy as np,random,glob
Image.MAX_IMAGE_PIXELS=None
# halı: siyah zeminden ayır, dört köşeyi bul, düzelt
im=Image.open('hali.jpg').convert('RGB'); a=np.asarray(im).astype(float); m=a.max(2)>38
m=np.asarray(Image.fromarray((m*255).astype('uint8')).filter(ImageFilter.MedianFilter(15)))>128
ys,xs=np.where(m); p=np.stack([xs,ys],1)
k=[p[np.argmin(p@np.array(v))] for v in ([1,1],[-1,1],[-1,-1],[1,-1])]  # SU, SaU, SaA, SA
print('halı köşeleri',[tuple(map(int,x)) for x in k],im.size)
(su,sau,saa,sa)=k; ic=14
q=[su[0]+ic,su[1]+ic, sa[0]+ic,sa[1]-ic, saa[0]-ic,saa[1]-ic, sau[0]-ic,sau[1]+ic]
h=im.transform((1448,2048),Image.QUAD,[float(x) for x in q],Image.BICUBIC)
b=np.asarray(h).astype(float)/255; g=b.mean(2,keepdims=True); b=g+(b-g)*1.12; b=np.clip(b,0,1)**1.05; Image.fromarray((np.clip(b,0,1)*255).astype('uint8')).save('h/hali_d.png')
Image.open('tablo.jpg').convert('RGB').resize((1024,752),Image.LANCZOS).save('h/tablo_d.png')
# koltuk: kumaş bordo kadife
im=Image.open(glob.glob('m/GreenChair_01/textures/*diff*')[0]).convert('RGB'); a=np.asarray(im).astype(float); b=np.asarray(im.filter(ImageFilter.GaussianBlur(5))).astype(float)
m=((b[...,1]>b[...,0]*1.015)&(b.mean(2)>38)).astype('uint8')*255
M=Image.fromarray(m).resize((1024,1024)).filter(ImageFilter.MedianFilter(9)).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(1.2)).resize(im.size,Image.BICUBIC); k=(np.asarray(M)/255.)[...,None]
l=a.mean(2)/a.mean(2)[k[...,0]>.5].mean(); bor=np.array([112,22,30.])*np.clip(l,0,1.8)[...,None]**1.1
o=a*(1-k)+bor*k; Image.fromarray(np.clip(o,0,255).astype('uint8')).save('h/koltuk_d.png')
arm=np.asarray(Image.open(glob.glob('m/GreenChair_01/textures/*arm*')[0]).convert('RGB')).astype(float); kk=np.asarray(M.resize(arm.shape[1::-1]))[...,None]/255.
arm=arm*(1-kk)+np.stack([arm[...,0],np.full(arm.shape[:2],225.),np.zeros(arm.shape[:2])],2)*kk; Image.fromarray(arm.astype('uint8')).save('h/koltuk_a.png')
# duvar kâğıdı: jakar desen, koyu yeşil
j=np.asarray(Image.open('t/floral_jacquard_Diffuse.jpg').convert('L').resize((1024,1024),Image.LANCZOS)).astype(float); j=(j-j.mean())/j.std(); print('jakar',j.min(),j.max())
t=1/(1+np.exp(-1.3*j))[...,None]; w=np.array([20,40,32.])*(1-t)+np.array([62,92,68.])*t; Image.fromarray(np.clip(w,0,255).astype('uint8')).save('h/kagit_d.png')
# ahşap: koyu, sıcak ceviz
w=np.asarray(Image.open('t/european_walnut_veneer_04_Diffuse.jpg').convert('RGB').resize((1024,1024),Image.LANCZOS)).astype(float)/255
l=w.mean(2,keepdims=True); w=(l+(w-l)*1.25)*np.array([.82,.58,.43])*.95; print('ahşap',w.mean((0,1))); Image.fromarray((np.clip(w,0,1)*255).astype('uint8')).save('h/ahsap_d.png')
# kitap sırtları 8x4, her biri 128x256
F='C:/Users/Emre/Desktop/SahDustu/app/src/main/assets/lib/fonts/'
fnt='C:/Windows/Fonts/georgiab.ttf'
L=np.asarray(Image.open('t/brown_leather_Diffuse.jpg').convert('L').resize((1024,1024),Image.LANCZOS)).astype(float); L/=L.mean()
A=np.zeros((1024,1024,3)); R=np.full((1024,1024),150.); MT=np.zeros((1024,1024)); random.seed(7)
ren=[(92,24,22),(24,44,36),(28,34,58),(96,58,28),(60,30,18),(112,82,48),(44,20,24),(34,30,28)]
ad=['PHILIDOR','LUCENA','RUY LOPEZ','GRECO','STAUNTON','ANDERSSEN','MORPHY','STEINITZ','TARRASCH','LASKER','CAPABLANCA','ALEKHINE','RETI','NIMZOWITSCH','TAL','BOTVINNIK','STAMMA','DAMIANO','POLERIO','SALVIO','PONZIANI','COZIO','LOLLI','CHIGORIN','PILLSBURY','SCHLECHTER','MARSHALL','RUBINSTEIN','EUWE','SMYSLOV','KERES','PETROSIAN']
for i in range(32):
    x,y=i%8*128,i//8*256; c=np.array(ren[i%8] if i<8 else random.choice(ren),float)*random.uniform(.8,1.15)
    A[y:y+256,x:x+128]=c*L[y:y+256,x:x+128,None]**1.3
    g=Image.new('L',(256,128),0); d=ImageDraw.Draw(g); f=ImageFont.truetype(fnt,26); s=ad[i]
    while d.textlength(s,f)>118: f=ImageFont.truetype(fnt,f.size-1)
    d.text((128,64),s,font=f,fill=235,anchor='mm'); g=g.rotate(90,expand=True); d=ImageDraw.Draw(g)
    for yy in (14,20,52,58,198,204,236,242): d.line((0,yy,128,yy),fill=220,width=2 if yy%4 else 3)
    if i%3==0:
        for yy in (36,220): d.polygon([(64,yy-9),(73,yy),(64,yy+9),(55,yy)],fill=215)
    if i%2:   # etiket
        A[y+62:y+194,x:x+128]*=.45 if i%4==1 else 1
    k=np.asarray(g).astype(float)/255*np.clip(L[y:y+256,x:x+128]*.9,.3,1); A[y:y+256,x:x+128]=A[y:y+256,x:x+128]*(1-k[...,None])+np.array([205,160,82.])*k[...,None]
    R[y:y+256,x:x+128]=150*(1-k)+85*k; MT[y:y+256,x:x+128]=k*235
    for yy in (17,55,201,239): A[y+yy-5:y+yy+5,x:x+128]*=1.12
Image.fromarray(np.clip(A,0,255).astype('uint8')).save('h/kitap_d.png'); Image.fromarray(np.stack([np.full_like(R,255),R,MT],2).astype('uint8')).save('h/kitap_a.png')
W=Image.new('RGB',(2000,700)); x=0
for n in ('hali_d','koltuk_d','kagit_d','ahsap_d','kitap_d'):
    i=Image.open('h/'+n+'.png').convert('RGB'); i.thumbnail((400,700)); W.paste(i,(x,0)); x+=400
W.save('h/_bak.jpg')
