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
S={'cini':['Iznik tile','Iznik tiles panel','Rustem Pasha tiles','Iznik tile MET DP','Ottoman tile border','Topkapi tiles'],'hali':['Ottoman court carpet','Ushak carpet MET','Star Ushak carpet'],'kumas':['Ottoman velvet cushion cover','Ottoman velvet cover MET','Ottoman textile MET silk','Turkish velvet cushion'],'bogaz':['Bosphorus sunset','Bosphorus evening','Istanbul sunset sea','Bosphorus dusk hills','Istanbul sunset skyline']}
T={}
for k,Q in S.items():
    if len(sys.argv)>1 and k not in sys.argv[1:]: continue
    L=[];g=set()
    for q in Q:
        for o in ara(q,16):
            if o['t'] not in g and o['w']*o['h']>2e6: g.add(o['t']); L.append(o)
    T[k]=L; W=Image.new('RGB',(8*240,((len(L)+7)//8)*230),(20,20,20)); d=ImageDraw.Draw(W)
    for i,o in enumerate(L):
        try: im=Image.open(io.BytesIO(get(o['th']))).convert('RGB'); im.thumbnail((236,205)); W.paste(im,(i%8*240,i//8*230))
        except Exception as e: pass
        d.text((i%8*240+2,i//8*230+206),'%d %s %dx%d %s'%(i,k,o['w'],o['h'],o['l']),fill=(255,255,0))
    if not L: continue
    W.save('kosk/ara/%s.jpg'%k,quality=80); print(k,len(L))
json.dump(T,open('kosk/ara/liste_%s.json'%'_'.join(sys.argv[1:]),'w'))
