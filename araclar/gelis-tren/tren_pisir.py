import bpy,math,os,sys,json,time
import numpy as np
from mathutils import Vector
O=os.path.dirname(os.path.abspath(__file__)).replace('\\','/')+'/tren/'; bpy.ops.wm.open_mainfile(filepath=O+'isikli.blend'); sc=bpy.context.scene
p=bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type='OPTIX'; p.get_devices()
for d in p.devices: d.use=d.type=='OPTIX'
HIZLI='hizli' in sys.argv; sc.cycles.use_denoising=False; sc.cycles.samples=64 if HIZLI else 1400; sc.cycles.use_adaptive_sampling=False
def sec(L):
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in L]; bpy.context.view_layer.objects.active=L[0]
MESH=[o for o in sc.objects if o.type=='MESH']
for o in MESH:
    if len(o.data.uv_layers)==0: o.data.uv_layers.new(name='UVMap')
    o.data.uv_layers[0].name='UVMap'
    while len(o.data.uv_layers)>1: o.data.uv_layers.remove(o.data.uv_layers[-1])
    if o.data.users>1: o.data=o.data.copy()
sec(MESH); bpy.ops.object.convert(target='MESH'); bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
DIS=('dag','agac','kar','ray','travers','direk')
def grup(o):
    n=o.name.split('.')[0]; m=o.get('m','')
    if o.name.startswith('Y_'): return 'Y'
    if n in DIS: return 'D'
    if n=='cam': return 'X'
    if n in('zemin','tavan','duvar','kaburga'): return 'C'
    if n in('masa','masak'): return 'A'
    if m or n in('koltuk','minder','sirt','kirlent','perde','kalla','porselen','kahve','krom','altinl','altinm','altink','dikme') or n.startswith('Torus') or n.startswith('porselen'): return 'V'
    return 'B'
G={}
for o in MESH: G.setdefault(grup(o),[]).append(o)
DISN=G.pop('D'); J={}
for k,L in G.items(): sec(L); bpy.ops.object.join(); o=bpy.context.object; o.name='G_'+k; J[k]=o; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.quads_convert_to_tris(); bpy.ops.object.mode_set(mode='OBJECT'); print(k,len(L),'üçgen',len(o.data.polygons),'malzeme',len(o.data.materials))
def goster(v):
    J['Y'].hide_render=not v
    for o in sc.objects:
        if o.type=='LIGHT' and o.name.startswith('yil'): o.hide_render=not v
goster(False)
# tahtanın masaya gölgesi (dışa aktarılmaz)
bpy.ops.mesh.primitive_cube_add(size=1,location=(0,0,.734+.011)); t=bpy.context.object; t.scale=(.474,.474,.022); t.name='tahta'
# pişirme için metal/saydamlık kapalı
geri=[]
for m in bpy.data.materials:
    if not m.use_nodes: continue
    for b in m.node_tree.nodes:
        if b.type=='BSDF_PRINCIPLED':
            for ad in('Metallic','Transmission Weight'):
                q=b.inputs[ad]; geri.append((m,q,q.default_value,[l.from_socket for l in q.links])); [m.node_tree.links.remove(l) for l in list(q.links)]; q.default_value=0
sc.render.bake.use_pass_direct=True; sc.render.bake.use_pass_indirect=True; sc.render.bake.use_pass_color=False
for k in 'ABC':
    o=J[k]; sec([o]); u=o.data.uv_layers.new(name='LM'); o.data.uv_layers.active=u
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    # zemin/halı/masa için yoğunluk eşit kalsın: gerçek alan oranlı
    bpy.ops.uv.smart_project(angle_limit=math.radians(66),island_margin=.0012,scale_to_bounds=False,correct_aspect=False); bpy.ops.object.mode_set(mode='OBJECT')
    N=2048; im=bpy.data.images.new('LM_'+k,N,N,float_buffer=True,alpha=False); im.colorspace_settings.name='Non-Color'
    for m in o.data.materials:
        q=m.node_tree.nodes.new('ShaderNodeTexImage'); q.image=im; m.node_tree.nodes.active=q; [setattr(x,'select',x==q) for x in m.node_tree.nodes]
    # taban UV render'da kullanılsın
    o.data.uv_layers['UVMap'].active_render=True
    t0=time.time(); bpy.ops.object.bake(type='DIFFUSE',margin=8,use_clear=True); print('pişti',k,round(time.time()-t0),'sn')
    a=np.empty(N*N*4,np.float32); im.pixels.foreach_get(a); np.save(O+'lm_%s.npy'%k,a.reshape(N,N,4)[::-1,:,:3])
    im.filepath_raw=O+'lm_%s.exr'%k; im.file_format='OPEN_EXR'; im.save()
for k in 'VY':
  goster(k=='Y'); o=J[k]; sec([o]); c=o.data.color_attributes.new(name='ISIK',type='FLOAT_COLOR',domain='POINT'); o.data.color_attributes.active_color=c
  t0=time.time(); bpy.ops.object.bake(type='DIFFUSE',target='VERTEX_COLORS'); print('köşe pişti',k,round(time.time()-t0))
goster(False)
for m,q,v,L in geri:
    q.default_value=v; [m.node_tree.links.new(s,q) for s in L]
bpy.data.objects.remove(t)
# yansıma küresi
c=bpy.data.cameras.new('pan'); c.clip_end=2000; c.type='PANO'; c.panorama_type='EQUIRECTANGULAR'; co=bpy.data.objects.new('pan',c); sc.collection.objects.link(co); co.location=(0,-.05,1.15); co.rotation_euler=(math.pi/2,0,0); sc.camera=co
sc.render.resolution_x,sc.render.resolution_y=1024,512; sc.cycles.use_denoising=True; sc.cycles.samples=512; sc.view_settings.view_transform='Raw'; sc.view_settings.look='None'; sc.render.image_settings.file_format='OPEN_EXR'; sc.render.filepath=O+'cevre.exr'; bpy.ops.render.render(write_still=True)
i=bpy.data.images.load(O+'cevre.exr'); a=np.empty(1024*512*4,np.float32); i.pixels.foreach_get(a); np.save(O+'cevre.npy',a.reshape(512,1024,4)[::-1,:,:3])
bpy.ops.wm.save_as_mainfile(filepath=O+'pismis.blend')
# dışa aktar: malzeme başına parça
H=[];B=bytearray()
def ekle(a): 
    while len(B)%4: B.append(0)
    s=len(B); B.extend(a.tobytes()); return [s,int(a.size)]
for k in J:
    me=J[k].data; me.calc_loop_triangles(); nl=len(me.loops); vi=np.empty(nl,np.int32); me.loops.foreach_get('vertex_index',vi); P=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',P); P=P.reshape(-1,3)[vi]
    n=np.empty(nl*3,np.float32); me.corner_normals.foreach_get('vector',n); n=n.reshape(-1,3); uv=np.empty(nl*2,np.float32); me.uv_layers['UVMap'].data.foreach_get('uv',uv); uv=uv.reshape(-1,2)
    lm=np.zeros((nl,2),np.float32)
    if k in 'ABC': q=np.empty(nl*2,np.float32); me.uv_layers['LM'].data.foreach_get('uv',q); lm=q.reshape(-1,2)
    cr=np.zeros((nl,3),np.float32)
    if k in 'VY': q=np.empty(len(me.vertices)*4,np.float32); me.color_attributes['ISIK'].data.foreach_get('color',q); cr=q.reshape(-1,4)[vi,:3]
    pm=np.empty(len(me.polygons),np.int32); me.polygons.foreach_get('material_index',pm)
    tv=np.empty(len(me.loop_triangles)*3,np.int32); me.loop_triangles.foreach_get('loops',tv); tv=tv.reshape(-1,3); tp=np.empty(len(me.loop_triangles),np.int32); me.loop_triangles.foreach_get('polygon_index',tp)
    adlar={}
    for mi,m in enumerate(me.materials): adlar.setdefault(m.name.split('.')[0],[]).append(mi)
    for ad,ids in adlar.items():
        T=tv[np.isin(pm[tp],ids)].ravel()
        if not len(T): continue
        # Blender(x,y,z)->oyun(x,z,-y)
        pp=P[T][:,[0,2,1]]*[1,1,-1]; nn=n[T][:,[0,2,1]]*[1,1,-1]; uu=uv[T]; ll=lm[T]; cc=cr[T]
        lo,hi=pp.min(0),pp.max(0); ul,uh=uu.min(0),uu.max(0); f=lambda a,l,h:np.round((a-l)/np.maximum(h-l,1e-9)*65535).astype(np.uint16)
        pq=f(pp,lo,hi); nq=np.round(nn*127).astype(np.int8).view(np.uint8).astype(np.uint16); uq=f(uu,ul,uh); lq=np.round(np.clip(ll,0,1)*65535).astype(np.uint16); cq=np.round(np.sqrt(np.clip(cc/6,0,1))*255).astype(np.uint16)
        uq=f(np.stack([uu[:,0],1-uu[:,1]],1),np.array([ul[0],1-uh[1]]),np.array([uh[0],1-ul[1]])); lq[:,1]=65535-lq[:,1]; al=np.concatenate([pq,nq,uq,lq,cq],1); tek,ters=np.unique(al,axis=0,return_inverse=True); ters=ters.ravel(); nv=len(tek)
        h=dict(m=ad,g=k,nv=nv,lo=lo.tolist(),hi=hi.tolist(),ul=[float(ul[0]),float(1-uh[1])],uh=[float(uh[0]),float(1-ul[1])]); h['p']=ekle(tek[:,0:3].astype(np.uint16)); h['n']=ekle(tek[:,3:6].astype(np.uint8)); h['u']=ekle(tek[:,6:8].astype(np.uint16))
        if k in 'VY': h['c']=ekle(tek[:,10:13].astype(np.uint8))
        else: h['l']=ekle(tek[:,8:10].astype(np.uint16))
        h['b']=4 if nv>65535 else 2; h['i']=ekle(ters.astype(np.uint32 if nv>65535 else np.uint16)); H.append(h); print(k,ad,nv,len(T)//3)
open(O+'oda.bin','wb').write(B); json.dump(H,open(O+'oda.json','w')); print('bin',len(B)//1024,'KB')
