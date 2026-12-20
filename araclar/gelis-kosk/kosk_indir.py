import json,urllib.request,os,time,sys
def get(u):
    for k in range(6):
        try: return urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'asset-fetch/1.0'}),timeout=180).read()
        except urllib.error.HTTPError as e:
            if e.code!=429: raise
            time.sleep(int(e.headers.get('Retry-After') or 30)+3)
import glob
T={}
for f in glob.glob('kosk/ara/liste*.json'): T.update(json.load(open(f)))
print({k:len(v) for k,v in T.items()})
R='kosk/'
for k,res in [('ArmChair_01','2k'),('brass_diya_lantern','2k'),('brass_vase_01','1k'),('brass_vase_02','1k'),('brass_vase_04','1k'),('antique_ceramic_vase_01','2k'),('food_pomegranate_01','1k'),('throw_pillows_01','1k'),('ornate_mirror_01','1k'),('carved_wooden_plate','1k'),('chinese_tea_table','1k')]:
    d=R+'m/'+k
    if os.path.exists(d+'/'+k+'.gltf'): continue
    f=json.loads(get('https://api.polyhaven.com/files/'+k)); res=res if res in f['gltf'] else '1k'; g=f['gltf'][res]['gltf']; os.makedirs(d,exist_ok=True)
    for p,i in g['include'].items():
        assert '..' not in p and not os.path.isabs(p); os.makedirs(os.path.dirname(d+'/'+p) or d,exist_ok=True); open(d+'/'+p,'wb').write(get(i['url']))
    open(d+'/'+k+'.gltf','wb').write(get(g['url'])); print(k,res,flush=True)
for k,res in [('wood_floor_deck','2k'),('laminate_floor_02','2k'),('dark_wooden_planks','2k'),('oak_veneer_01','2k'),('marble_01','2k'),('white_plaster_02','2k'),('velour_velvet','1k')]:
    try:
        f=json.loads(get('https://api.polyhaven.com/files/'+k))
        for m in ['Diffuse','nor_gl','Rough']:
            if m in f: open(R+'t/%s_%s.jpg'%(k,m),'wb').write(get(f[m][res]['jpg']['url']))
        print(k,flush=True)
    except Exception as e: print('HATA',k,e)
