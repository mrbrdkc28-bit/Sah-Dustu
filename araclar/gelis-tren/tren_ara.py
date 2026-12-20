import json,urllib.request,io,time
from PIL import Image,ImageDraw
H={'User-Agent':'asset-fetch/1.0'}
g=lambda u:urllib.request.urlopen(urllib.request.Request(u,headers=H),timeout=60).read()
W=dict(hdris=['snow','winter','mountain'],models=['suitcase','luggage','lamp','clock','gramophone','telescope','teapot','tea','coffee','tree','fir','pine','vase','tray','radio','book','camera','art deco','bell','globe','ashtray','bowl','sofa','chair','typewriter','hat','newspaper','binocular','flower','orchid'],textures=['velvet','velour','leather','snow','veneer','walnut','marble','carpet'])
T={}
for t,K in W.items():
    d=json.loads(g('https://api.polyhaven.com/assets?t='+t)); L=[k for k,v in d.items() if any(w in (k+' '+v['name']+' '+' '.join(v.get('tags',[]))).lower() for w in K)]; T[t]=L; print(t,len(L))
    L=L[:120]; n=10; S=Image.new('RGB',(n*170,((len(L)+n-1)//n)*150)); D=ImageDraw.Draw(S)
    for i,k in enumerate(L):
        try: im=Image.open(io.BytesIO(g('https://cdn.polyhaven.com/asset_img/thumbs/%s.png?width=168&height=130'%k))).convert('RGB'); im.thumbnail((168,130)); S.paste(im,(i%n*170,i//n*150))
        except Exception as e: pass
        D.text((i%n*170+2,i//n*150+132),k[:28],fill=(255,255,0)); time.sleep(.1)
    S.save('tren/ara/%s.jpg'%t,quality=80)
