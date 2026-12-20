import json,urllib.request,urllib.parse,re,io,sys
from PIL import Image,ImageDraw
Image.MAX_IMAGE_PIXELS=None
H={'User-Agent':'asset-fetch/1.0'}
import time,urllib.error
def get(u):
    for k in range(5):
        time.sleep(1.1)
        try: return urllib.request.urlopen(urllib.request.Request(u,headers=H),timeout=60).read()
        except urllib.error.HTTPError as e:
            if e.code!=429: raise
            time.sleep(int(e.headers.get('Retry-After') or 30)+2)
    raise SystemExit('429')
def ara(q,n=20):
    u='https://commons.wikimedia.org/w/api.php?'+urllib.parse.urlencode(dict(action='query',format='json',generator='search',gsrsearch=q+' filetype:bitmap',gsrnamespace=6,gsrlimit=n,prop='imageinfo',iiprop='url|size|extmetadata',iiurlwidth=330))
    d=json.loads(get(u)).get('query',{}).get('pages',{}); o=[]
    for p in sorted(d.values(),key=lambda p:p['index']):
        i=p['imageinfo'][0]; m=i.get('extmetadata',{}); o.append(dict(t=p['title'],w=i['width'],h=i['height'],url=i['url'],th=i.get('thumburl'),l=m.get('LicenseShortName',{}).get('value','?'),a=re.sub('<[^>]+>','',m.get('Artist',{}).get('value','?'))[:60]))
    return o
S={'dag0':[q+' haslicense:unrestricted' for q in ['snowy mountains winter','Alps snow mountain range','snow covered mountain peaks valley','winter mountains forest snow','Denali Alaska Range winter','Grand Teton winter snow','mountain range snow sunrise']],'dag1':[q+' haslicense:attribution -haslicense:sharealike' for q in ['snowy mountains winter panorama','Alps winter mountains','mountain range snow winter valley','winter mountains forest']]}
T={}
for k,Q in S.items():
    if len(sys.argv)>1 and k not in sys.argv[1:]: continue
    L=[];g=set()
    for q in Q:
        for o in ara(q,30):
            if o['t'] not in g and o['w']>=3400 and o['w']/o['h']>1.3 and 'SA' not in o['l']: g.add(o['t']); L.append(o)
    T[k]=L; W=Image.new('RGB',(8*240,((len(L)+7)//8)*230),(20,20,20)); d=ImageDraw.Draw(W)
    for i,o in enumerate(L):
        try: im=Image.open(io.BytesIO(get(o['th']))).convert('RGB'); im.thumbnail((236,205)); W.paste(im,(i%8*240,i//8*230))
        except Exception as e: pass
        d.text((i%8*240+2,i//8*230+206),'%d %s %dx%d %s'%(i,k,o['w'],o['h'],o['l']),fill=(255,255,0))
    if not L: continue
    W.save('tren/ara/%s.jpg'%k,quality=80); print(k,len(L))
json.dump(T,open('tren/ara/liste_%s.json'%'_'.join(sys.argv[1:]),'w'))
