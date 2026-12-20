import os,glob,numpy as np,json,shutil
from PIL import Image,ImageFilter
O='C:/Users/Emre/AppData/Local/Temp/claude/cdfb03025487aadd/0bfc135f-a3ec-460a-b561-f97e4ba060b0/scratchpad/oda/'; C='C:/Users/Emre/Desktop/SahDustu/app/src/main/assets/gelis/'
def k(im,ad,b,q=82): im=im.convert('RGB'); im=im.resize(b if isinstance(b,tuple) else (b,b),Image.LANCZOS); im.save(C+ad+'.webp',quality=q,method=6)
def m(ad,x): return Image.open([f for f in glob.glob(O+'m/'+ad+'/textures/*') if x in os.path.basename(f)][0])
def t(ad,x): return Image.open(O+'t/%s_%s.jpg'%(ad,x))
k(t('herringbone_parquet','Diffuse'),'parke_d',1024); k(t('herringbone_parquet','nor_gl'),'parke_n',1024,78); r=np.asarray(t('herringbone_parquet','Rough').convert('L').resize((512,512))); k(Image.fromarray(np.stack([np.full_like(r,255),r,r*0],2)),'parke_a',512,78)
h=Image.open(O+'h/hali_d.png'); k(h,'hali_d',(1448,2048),86)
g=np.asarray(h.convert('L')).astype(float); g=g-np.asarray(h.convert('L').filter(ImageFilter.GaussianBlur(6))).astype(float); gy,gx=np.gradient(g/255*5); n=np.stack([-gx,gy,np.ones_like(gx)],2); n/=np.linalg.norm(n,axis=2,keepdims=True); k(Image.fromarray(((n*.5+.5)*255).astype('uint8')),'hali_n',(1024,1448),78)
k(m('round_wooden_table_01','diff'),'masa_d',2048,86); k(m('round_wooden_table_01','nor'),'masa_n',1024,82); k(m('round_wooden_table_01','arm'),'masa_a',1024,78)
k(Image.open(O+'h/koltuk_d.png'),'koltuk_d',2048,84); k(m('GreenChair_01','nor'),'koltuk_n',2048,78); k(Image.open(O+'h/koltuk_a.png'),'koltuk_a',1024,76)
for a,b in (('kagit',1024),('ahsap',1024),('kitap',1024)): k(Image.open(O+'h/%s_d.png'%a),a+'_d',b,84)
k(Image.open(O+'h/kitap_a.png'),'kitap_a',1024,74); k(Image.open(O+'h/tablo_d.png'),'tablo_d',(1024,752),88); k(t('marble_01','Diffuse'),'mermer_d',1024); k(t('brick_wall_04','Diffuse'),'tugla_d',512); k(t('bark_brown_01','Diffuse'),'odun_d',256)
for a,b,c in (('Chandelier_03','avize',1024),('tea_set_01','cay',1024),('mantel_clock_01','masasaat',512),('marble_bust_01','bust',512),('antique_ceramic_vase_01','vazo',512),('brass_vase_03','pirinc',512),('horse_head','at',512),('lion_head','aslan',512),('vintage_grandfather_clock_01','saat',1024),('side_table_tall_01','sehpa',256)):
    k(m(a,'diff'),b+'_d',c); b=='bust' or k(m(a,'arm'),b+'_a',min(c,512),76)
    if b in('bust','at','aslan'): k(m(a,'nor'),b+'_n',512,78)
for i in '123': k(m('brass_goblets','goblet_0%s_diff'%i),'kadeh%s_d'%i,256); k(m('brass_goblets','goblet_0%s_arm'%i),'kadeh%s_a'%i,256)
for i in '23': k(m('brass_candleholders','holders_0%s_diff'%i),'mum%s_d'%i,512); k(m('brass_candleholders','holders_0%s_arm'%i),'mum%s_a'%i,512)
def temiz(a):   # tek piksellik parlamaları komşu ortancasına çek
    P=np.pad(a,((1,1),(1,1),(0,0)),'edge'); K=np.stack([P[1+y:1+y+a.shape[0],1+x:1+x+a.shape[1]] for y in(-1,0,1) for x in(-1,0,1)]); md=np.median(K,0); L=a.mean(2); M=md.mean(2); k=(L>M*1.22+.004)|(L<M*.78-.004); a=a.copy(); a[k]=md[k]; return a
def lm(a): a=temiz(temiz(a)); return Image.fromarray((np.sqrt(np.clip(a/6,0,1))*255+.5).astype('uint8'))
for x in 'ABC':
    f=O+'lm_%s.npy'%x
    if os.path.exists(f): lm(np.load(f)).save(C+'lm_%s.webp'%x,quality=93,method=6)
e=np.clip(np.load(O+'cevre.npy')[::-1],0,60).astype(float); v=e.max(2); ex=np.where(v>1e-9,np.ceil(np.log2(np.maximum(v,1e-9))),0); sc=np.where(v>1e-9,255/2.0**ex,0); out=np.dstack([np.clip(e*sc[...,None],0,255),ex+128]).astype('uint8'); open(C+'cevre.bin','wb').write(out.tobytes())
shutil.copy(O+'oda.bin',C); shutil.copy(O+'oda.json',C)
print(sum(os.path.getsize(f) for f in glob.glob(C+'*'))/1e6,'MB',len(glob.glob(C+'*')))
