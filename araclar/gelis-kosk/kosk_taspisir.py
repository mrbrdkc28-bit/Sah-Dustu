import bpy,math,os,sys
from mathutils import Vector
S=os.path.dirname(os.path.abspath(__file__)).replace('\\','/')+'/'; arg=sys.argv[sys.argv.index('--')+1:]
sys.path.insert(0,S); import glbyaz
bpy.ops.wm.open_mainfile(filepath=S+'kosk/set/taslar.blend'); sc=bpy.context.scene
import numpy as np
def sir(ad,c,ao_,kaba):
    """sırlı porselen: düz renk, oyuklarda koyu toplanma, çok hafif dalga"""
    m=bpy.data.materials.new(ad); m.use_nodes=True; n=m.node_tree.nodes; l=m.node_tree.links; b=n['Principled BSDF']
    tc=n.new('ShaderNodeTexCoord'); ns=n.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value=.09; ns.inputs['Detail'].default_value=3; l.new(tc.outputs['Object'],ns.inputs['Vector'])
    cr=n.new('ShaderNodeMix'); cr.data_type='RGBA'; cr.inputs[6].default_value=(*[v*.90 for v in c],1); cr.inputs[7].default_value=(*[min(1,v*1.10) for v in c],1); l.new(ns.outputs['Fac'],cr.inputs['Factor'])
    ao=n.new('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value=4.5; ao.samples=16; pw=n.new('ShaderNodeMath'); pw.operation='POWER'; pw.inputs[1].default_value=2.0; l.new(ao.outputs['AO'],pw.inputs[0])
    mi=n.new('ShaderNodeMix'); mi.data_type='RGBA'; l.new(pw.outputs[0],mi.inputs['Factor']); mi.inputs[6].default_value=(*ao_,1); l.new(cr.outputs[2],mi.inputs[7]); l.new(mi.outputs[2],b.inputs['Base Color'])
    b.inputs['Roughness'].default_value=kaba; b.inputs['Coat Weight'].default_value=.6; b.inputs['Coat Roughness'].default_value=.06; return m
def resimli(ad,f):
    m=bpy.data.materials.new(ad); m.use_nodes=True; n=m.node_tree; b=n.nodes['Principled BSDF']; t=n.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(S+f); n.links.new(t.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.18; b.inputs['Coat Weight'].default_value=.5; return m
lin=lambda h:tuple(((c/255)/12.92 if c/255<=.04045 else ((c/255+.055)/1.055)**2.4) for c in bytes.fromhex(h))
BEY=sir('bey',lin('F4ECDA'),lin('7C8FA8'),.16); LAC=sir('lac',lin('0E2A5E'),lin('040B1E'),.14)
KB=resimli('kb','kosk/set/kusak_w_serit.png'); KS=resimli('ks','kosk/set/kusak_b_serit.png')
for ad,c,me,ka in[('altin',lin('E0AE58'),1,.20),('kece',lin('14403F'),0,.95)]:
    b=bpy.data.materials[ad].node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*c,1); b.inputs['Metallic'].default_value=me; b.inputs['Roughness'].default_value=ka
K={k:bpy.data.objects[k] for k in 'kqbnrp'}
def koy(t,M,x,y,a=0):
    o=K[t].copy(); o.data=K[t].data.copy(); sc.collection.objects.link(o); o.location=(x,y,0); o.rotation_euler=(0,0,a)
    for i,m in enumerate(o.data.materials):
        if m.name=='govde': o.data.materials[i]=M
    return o

sc.render.engine='CYCLES'; p=bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type='OPTIX'; p.get_devices()
for d in p.devices: d.use=d.type=='OPTIX'
sc.cycles.device='GPU'; sc.cycles.samples=64; sc.render.bake.margin=12
D=arg[0]
from types import SimpleNamespace
for t in 'pnbrqk':
    for q in K.values(): q.hide_render=q is not K[t]
    o=K[t]; me=o.data; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o
    w=[i for i,m in enumerate(me.materials) if m.name=='govde'][0]
    for x in [u.name for u in me.uv_layers]:
        if x!='UV': me.uv_layers.remove(me.uv_layers[x])
    me.uv_layers.active=me.uv_layers['UV']; me.uv_layers['UV'].active_render=True
    if t in 'pkqrbn':
        for f in me.polygons: f.select=f.material_index==w
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.uv.smart_project(angle_limit=math.radians(80),island_margin=.006); bpy.ops.object.mode_set(mode='OBJECT')
    for c,M in(('bogazici_%s_w',BEY),('bogazici_%s_b',LAC)):
        ku=[i for i,m in enumerate(me.materials) if m.name.split('.')[0] in('kusak','kb','ks')]; KU_=KB if M is BEY else KS
        for q in ku: me.materials[q]=KU_
        me.materials[w]=M; N=M.node_tree.nodes; im=bpy.data.images.new(t+c,1024,1024); tn=N.new('ShaderNodeTexImage'); tn.image=im; N.active=tn
        for i,m in enumerate(me.materials):
            if i!=w:
                q=m.node_tree.nodes; y=q.get('bos') or q.new('ShaderNodeTexImage'); y.name='bos'; y.image=y.image or bpy.data.images.new('bos',8,8); q.active=y
        bpy.ops.object.bake(type='DIFFUSE',pass_filter={'COLOR'},use_clear=True)
        dk=S+'kosk/set/doku_'+c%t+'.webp'; sc.render.image_settings.file_format='WEBP'; sc.render.image_settings.color_mode='RGB'; sc.render.image_settings.quality=88; sc.view_settings.view_transform='Standard'; sc.view_settings.look='None'; im.save_render(dk,scene=sc)
        x=bpy.data.materials.new('a_'+t+c); x.use_nodes=True; b=x.node_tree.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=.16; b.inputs['Metallic'].default_value=0
        tt=x.node_tree.nodes.new('ShaderNodeTexImage'); tt.image=im; x.node_tree.links.new(tt.outputs[0],b.inputs['Base Color'])
        me.materials[w]=x; N.remove(tn)
        f=D+'/'+c%t+'.glb'
        glbyaz.yaz(o,f,{x.name:dk,KU_.name:S+'kosk/set/'+KU_.name+'.webp'})
        print('CIK',t,c,os.path.getsize(f)//1024,'KB')
