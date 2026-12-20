import bpy,math,os,sys
from mathutils import Vector
S=os.path.dirname(os.path.abspath(__file__)).replace('\\','/')+'/'; arg=sys.argv[sys.argv.index('--')+1:]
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
        if m.name=='kusak': o.data.materials[i]=KB if M is BEY else KS
    return o
sira='kqbnrp'
for j,M in enumerate([LAC,BEY]):
    for i,t in enumerate(sira): koy(t,M,(i-2.5)*56+(j*14-14),-j*80+40,math.radians(-62) if t=='n' else (math.radians(-38) if t=='b' else 0.))
for o in K.values(): o.hide_render=True
sc.render.engine='CYCLES'; p=bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type='OPTIX'; p.get_devices()
for d in p.devices: d.use=d.type=='OPTIX'
sc.cycles.device='GPU'; sc.cycles.samples=220; sc.cycles.use_denoising=True; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; bg=w.node_tree.nodes['Background']; bg.inputs[0].default_value=(.5,.36,.25,1); bg.inputs[1].default_value=.25
bpy.ops.mesh.primitive_plane_add(size=4000); m=bpy.data.materials.new('z'); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*lin('4A2A1A'),1); b.inputs['Roughness'].default_value=.6; bpy.context.object.data.materials.append(m)
def isik(loc,e,s,c):
    l=bpy.data.lights.new('l','AREA'); l.energy=e; l.size=s; l.color=c; o=bpy.data.objects.new('l',l); sc.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector((0,0,30))-o.location).to_track_quat('-Z','Y').to_euler()
isik((-420,-260,520),5.2e6,220,(1,.86,.70)); isik((460,260,380),4.2e6,160,(1,.62,.34)); isik((60,520,300),2.2e6,300,(.6,.72,1))
c=bpy.data.cameras.new('c'); c.clip_end=5000; o=bpy.data.objects.new('c',c); sc.collection.objects.link(o); sc.camera=o; c.lens=75
V=[((0,-760,330),(0,-6,34),75,1700,1150),((-60,-330,120),(22,-60,40),70,1200,1100)]
for i,(l,h,f,x,y) in enumerate(V):
    if arg and arg[0]!='-' and str(i) not in arg: continue
    o.location=l; c.lens=f; o.rotation_euler=(Vector(h)-o.location).to_track_quat('-Z','Y').to_euler(); sc.render.resolution_x,sc.render.resolution_y=x,y; sc.render.filepath=S+'kosk/set/cek%d.png'%i; bpy.ops.render.render(write_still=True)
