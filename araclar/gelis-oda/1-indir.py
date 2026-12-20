import json,urllib.request,os
def get(u): return urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'asset-fetch/1.0'}),timeout=120).read()
R='oda/'; os.makedirs(R,exist_ok=True)
for k,res in [('round_wooden_table_01','2k'),('GreenChair_01','2k'),('Chandelier_03','1k'),('tea_set_01','2k'),('vintage_grandfather_clock_01','1k'),('mantel_clock_01','1k'),('marble_bust_01','1k'),('horse_head','1k'),('lion_head','1k'),('brass_candleholders','1k'),('antique_ceramic_vase_01','1k'),('brass_vase_03','1k'),('fancy_picture_frame_01','1k'),('fancy_picture_frame_02','1k'),('book_encyclopedia_set_01','1k'),('brass_goblets','1k'),('side_table_tall_01','1k')]:
    try:
        f=json.loads(get('https://api.polyhaven.com/files/'+k)); res=res if res in f['gltf'] else '1k'; g=f['gltf'][res]['gltf']; d=R+'m/'+k; os.makedirs(d,exist_ok=True)
        open(d+'/'+k+'.gltf','wb').write(get(g['url']))
        for p,i in g['include'].items():
            assert '..' not in p and not os.path.isabs(p); os.makedirs(os.path.dirname(d+'/'+p) or d,exist_ok=True); open(d+'/'+p,'wb').write(get(i['url']))
        print(k,res)
    except Exception as e: print('HATA',k,e)
os.makedirs(R+'t',exist_ok=True)
for k,res in [('herringbone_parquet','2k'),('walnut_veneer','2k'),('walnut_veneer_02','2k'),('floral_jacquard','2k'),('quatrefoil_jacquard_fabric','1k'),('marble_01','2k'),('velour_velvet','1k'),('brown_leather','1k'),('leather_red_02','1k'),('white_plaster_02','1k'),('brick_wall_04','1k'),('bark_brown_01','1k'),('european_walnut_veneer_04','2k')]:
    try:
        f=json.loads(get('https://api.polyhaven.com/files/'+k))
        for m in ['Diffuse','nor_gl','Rough']:
            if m in f: open(R+'t/%s_%s.jpg'%(k,m),'wb').write(get(f[m][res]['jpg']['url']))
        print(k,res)
    except Exception as e: print('HATA',k,e)
for o in json.load(open('ph/met2/liste.json')):
    if o['n'] in (37,56): open(R+'%s.jpg'%o['tag'],'wb').write(get(o['url'])); print(o['t'],o['url'])
