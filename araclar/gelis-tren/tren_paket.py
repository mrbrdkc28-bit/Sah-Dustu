import os,glob,numpy as np,json,shutil
from PIL import Image
from scipy.ndimage import gaussian_filter as gf
Image.MAX_IMAGE_PIXELS=None
K=os.path.dirname(os.path.abspath(__file__)).replace('\\','/')+'/'; O=K+'tren/'; C='C:/Users/Emre/Desktop/SahDustu/app/src/main/assets/gelis/tren/'; os.makedirs(C,exist_ok=True)
s=open(K+'paket.py',encoding='utf8').read(); exec(s[s.index("def k(im"):s.index("k(t('herringbone")]); H=lambda a:Image.open(O+'h/%s.png'%a)
for a,b,q in(('maun_d',1024,86),('abanoz_d',1024,84),('pano_d',(1024,2048),90),('pano_a',(512,1024),80),('altpano_d',(1024,512),90),('altpano_a',(512,256),80),('kusak_d',(1024,256),90),('kusak_a',(512,128),80),('masaust_d',2048,90),('masaust_a',1024,82),('hali_d',1024,90),('kadife_d',1024,86),('lacivert_d',1024,86),('buzlu_d',512,90),('kar_d',1024,86)): k(H(a),a,b,q)
b=H('dagp_d'); k(b,'dag_d',b.size,88)
k(m('binoculars','diff'),'durbun_d',512,86); k(m('binoculars','arm'),'durbun_a',512,78)
def yay(a):   # saydam yerlerin rengi: en yakın boyalı renk (kenarda hale kalmasın)
    A=a[...,3:]/255.; n=a[...,:3]*A; d=A[...,0].copy(); n=n.copy()
    for s_ in(1.5,5,16,60): n+=np.dstack([gf(a[...,i]*A[...,0],s_) for i in range(3)])*1e-2/s_; d+=gf(A[...,0],s_)*1e-2/s_
    return np.dstack([(n/np.maximum(d,1e-6)[...,None]).clip(0,255),a[...,3]]).astype('uint8')
def kr(im,ad): im.save(C+ad+'.webp',quality=86,method=6,exact=True)
kr(H('yildal').convert('RGBA'),'yildal_d')
q=np.zeros((1024,1536,4),'uint8')
for i in range(3): q[:,i*512:i*512+512]=yay(np.asarray(H('agac%d'%i).convert('RGBA').resize((512,1024),Image.LANCZOS)).astype(float))
kr(Image.fromarray(q,'RGBA'),'agac_d')
json.dump([[round(x,3),round(z,3),round(-y,3)] for x,y,z in json.load(open(O+'yilisik.json'))],open(C+'yilisik.json','w'),separators=(',',':'))
u=O+'masa_ust.png'
if os.path.exists(u): Image.open(u).convert('RGB').save(C+'masa_ust.webp',quality=88,method=6)
exec(s[s.index("def temiz("):])
