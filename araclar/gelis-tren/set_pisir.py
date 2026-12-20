# Taş dokularını pişirip GLB yazar: blender -b -P set_pisir.py -- <set> <çıkış klasörü>
# Boyalı yuvaların hepsi tek dokuya pişer; metal (ve alev) ayrı düz renk kalır.
import bpy,math,os,sys
K_=os.path.dirname(os.path.abspath(__file__)).replace('\\','/')+'/'; SET,D_=sys.argv[sys.argv.index('--')+1:][:2]; sys.path.insert(0,K_); import glbyaz
bpy.ops.wm.open_mainfile(filepath=K_+'tren/set/%s.blend'%SET); sc=bpy.context.scene; exec(open(K_+'set_renk.py',encoding='utf8').read())
sc.render.engine='CYCLES'; p=bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type='OPTIX'; p.get_devices()
for d in p.devices: d.use=d.type=='OPTIX'
sc.cycles.device='GPU'; sc.cycles.samples=64; sc.render.bake.margin=10
K={k:bpy.data.objects[k] for k in 'kqbnrp'}; SINIR={'p':9000,'r':14000,'b':14000,'n':16000,'q':20000,'k':20000}; KABA={'ekspres':.18,'yilbasi':.26}[SET]
for t in 'pnbrqk':
    for q in K.values(): q.hide_render=q is not K[t]
    o=K[t]; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o
    n=sum(len(f.vertices)-2 for f in o.data.polygons)
    if n>SINIR[t]: m=o.modifiers.new('d','DECIMATE'); m.ratio=SINIR[t]/n; bpy.ops.object.modifier_apply(modifier='d')
    me=o.data; YUVA=[m.name.split('.')[0] for m in me.materials]; AYRI=[i for i,y in enumerate(YUVA) if y in('metal','alev')]
    for x in [u.name for u in me.uv_layers][1:]: me.uv_layers.remove(me.uv_layers[x])
    me.uv_layers[0].name='UV'; me.uv_layers.active=me.uv_layers[0]; me.uv_layers[0].active_render=True
    for f in me.polygons: f.select=f.material_index not in AYRI
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.uv.smart_project(angle_limit=math.radians(80),island_margin=.004); bpy.ops.object.mode_set(mode='OBJECT')
    MI0=[f.material_index for f in me.polygons]
    for yan,c in((0,'w'),(1,'b')):
        M=malzemeler(SET,yan); im=bpy.data.images.new(t+c,1024,1024); bos=bpy.data.images.get('bos') or bpy.data.images.new('bos',8,8)
        me.materials.clear()
        for y in YUVA: me.materials.append(M[y])
        me.polygons.foreach_set('material_index',MI0)
        for m in set(M.values()):
            q=m.node_tree.nodes.new('ShaderNodeTexImage'); q.image=bos if m is M['metal'] or m is M.get('alev') else im; m.node_tree.nodes.active=q
        bpy.ops.object.bake(type='DIFFUSE',pass_filter={'COLOR'},use_clear=True)
        dk=K_+'tren/set/doku_%s_%s_%s.webp'%(SET,t,c); r=sc.render.image_settings; r.file_format='WEBP'; r.color_mode='RGB'; r.quality=88; sc.view_settings.view_transform='Standard'; sc.view_settings.look='None'; im.save_render(dk,scene=sc)
        x=bpy.data.materials.new('govde_'+t+c); x.use_nodes=True; b=x.node_tree.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=KABA; b.inputs['Metallic'].default_value=0
        me.materials.clear(); me.materials.append(x); me.materials.append(M['metal']); idx=[0 if y not in('metal','alev') else 1 if y=='metal' else 2 for y in YUVA]
        if 'alev' in YUVA: M['alev'].node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(1,.62,.20,1); [M['alev'].node_tree.links.remove(l) for l in list(M['alev'].node_tree.nodes['Principled BSDF'].inputs['Base Color'].links)]; me.materials.append(M['alev'])
        me.polygons.foreach_set('material_index',[idx[i] for i in MI0]); me.update()
        f='%s/%s_%s_%s.glb'%(D_,SET,t,c); glbyaz.yaz(o,f,{x.name:dk}); print('CIK',SET,t,c,sum(len(q.vertices)-2 for q in me.polygons),os.path.getsize(f)//1024,'KB')
