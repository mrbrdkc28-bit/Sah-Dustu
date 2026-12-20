import sys,json,urllib.request,os
D=sys.argv[1]; H={'User-Agent':'Mozilla/5.0'}
g=lambda u:urllib.request.urlopen(urllib.request.Request(u,headers=H),timeout=90).read()
A=json.loads(g('https://api.polyhaven.com/assets?t=models'))
print([k for k in A if 'chess' in k or 'chess' in ' '.join(A[k].get('tags',[]))])
f=json.loads(g('https://api.polyhaven.com/files/chess_set'))
r='4k' if '4k' in f['gltf'] else '2k'; x=f['gltf'][r]['gltf']
open(D+'/chess_set.gltf','wb').write(g(x['url']))
for p,v in x['include'].items():
    q=os.path.abspath(os.path.join(D,p)); assert q.startswith(os.path.abspath(D)); os.makedirs(os.path.dirname(q),exist_ok=True); open(q,'wb').write(g(v['url'])); print(p,v['size'])
j=json.load(open(D+'/chess_set.gltf')); print([(n['name'],j['accessors'][j['meshes'][n['mesh']]['primitives'][0]['indices']]['count']//3) for n in j['nodes'] if 'mesh' in n])
