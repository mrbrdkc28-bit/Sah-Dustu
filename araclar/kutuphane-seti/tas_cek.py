import bpy,math,os,sys
from mathutils import Vector
S=os.path.dirname(os.path.abspath(__file__)).replace('\\','/')+'/'; arg=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.open_mainfile(filepath=S+'set/taslar.blend'); sc=bpy.context.scene
def ahsap(ad,ac,ko,rg,kaba,cila):
    m=bpy.data.materials.new(ad); m.use_nodes=True; n=m.node_tree.nodes; l=m.node_tree.links; b=n['Principled BSDF']
    tc=n.new('ShaderNodeTexCoord'); oi=n.new('ShaderNodeObjectInfo')
    mp=n.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value=(.10,.07,0); mp.inputs['Location'].default_value=(23,9,0); l.new(tc.outputs['Object'],mp.inputs[0])
    wv=n.new('ShaderNodeTexWave'); wv.wave_type='RINGS'; wv.rings_direction='Z'; wv.inputs['Scale'].default_value=.045; wv.inputs['Distortion'].default_value=5.5; wv.inputs['Detail'].default_value=3; wv.inputs['Detail Scale'].default_value=.5; l.new(mp.outputs[0],wv.inputs['Vector'])
    m2=n.new('ShaderNodeMapping'); m2.inputs['Scale'].default_value=(1.,1.,.035); l.new(tc.outputs['Object'],m2.inputs[0]); ns=n.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value=1.4; ns.inputs['Detail'].default_value=5; l.new(m2.outputs[0],ns.inputs['Vector'])
    mx=n.new('ShaderNodeMath'); mx.operation='MULTIPLY_ADD'; mx.inputs[1].default_value=.34; l.new(wv.outputs['Fac'],mx.inputs[0]); m3=n.new('ShaderNodeMath'); m3.operation='MULTIPLY'; m3.inputs[1].default_value=.80; l.new(ns.outputs['Fac'],m3.inputs[0]); l.new(m3.outputs[0],mx.inputs[2])
    cr=n.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].position=.22; cr.color_ramp.elements[1].position=.80; cr.color_ramp.elements[0].color=(*ac,1); cr.color_ramp.elements[1].color=(*ko,1); l.new(mx.outputs[0],cr.inputs[0])
    ao=n.new('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value=4; ao.samples=16; pw=n.new('ShaderNodeMath'); pw.operation='POWER'; pw.inputs[1].default_value=1.6; l.new(ao.outputs['AO'],pw.inputs[0])
    mi=n.new('ShaderNodeMix'); mi.data_type='RGBA'; l.new(pw.outputs[0],mi.inputs['Factor']); mi.inputs[6].default_value=(*rg,1); l.new(cr.outputs[0],mi.inputs[7]); l.new(mi.outputs[2],b.inputs['Base Color'])
    b.inputs['Roughness'].default_value=kaba; b.inputs['Coat Weight'].default_value=cila; b.inputs['Coat Roughness'].default_value=.12; return m
lin=lambda h:tuple(((c/255)/12.92 if c/255<=.04045 else ((c/255+.055)/1.055)**2.4) for c in bytes.fromhex(h))
SIM=ahsap('simsir',lin('DDB071'),lin('B9803F'),lin('6B3F17'),.34,.5); ABA=ahsap('abanoz',lin('2A1C15'),lin('0E0A09'),lin('030202'),.28,.6); GUL=ahsap('gul',lin('6E1D16'),lin('35090A'),lin('100303'),.30,.6)
for ad,c,me,ka in[('pirinc',lin('D9A552'),1,.22),('kece',lin('4A0D16'),0,.95)]:
    b=bpy.data.materials[ad].node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*c,1); b.inputs['Metallic'].default_value=me; b.inputs['Roughness'].default_value=ka
K={k:bpy.data.objects[k] for k in 'kqbnrp'}
def koy(t,M,x,y,a=0):
    o=K[t].copy(); o.data=K[t].data.copy(); sc.collection.objects.link(o); o.location=(x,y,0); o.rotation_euler=(0,0,a)
    for i,m in enumerate(o.data.materials):
        if m.name=='ahsap': o.data.materials[i]=M
    return o
sira='kqbnrp'
for j,M in enumerate([SIM,ABA,GUL]):
    for i,t in enumerate(sira): koy(t,M,(i-2.5)*56+(j*14-14),-j*74+74,math.radians(-62) if t=='n' else (math.radians(-38) if t=='b' else 0.))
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
    if arg and str(i) not in arg: continue
    o.location=l; c.lens=f; o.rotation_euler=(Vector(h)-o.location).to_track_quat('-Z','Y').to_euler(); sc.render.resolution_x,sc.render.resolution_y=x,y; sc.render.filepath=S+'set/cek%d.png'%i; bpy.ops.render.render(write_still=True)
