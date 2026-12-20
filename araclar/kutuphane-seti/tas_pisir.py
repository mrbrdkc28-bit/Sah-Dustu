import bpy,math,os,sys
from mathutils import Vector
S=os.path.dirname(os.path.abspath(__file__)).replace('\\','/')+'/'; arg=sys.argv[sys.argv.index('--')+1:]
sys.path.insert(0,S); import glbyaz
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
FIL=ahsap('fildisi',lin('F2E8D2'),lin('E2D0AC'),lin('86602F'),.30,.6)
for ad,c,me,ka in[('pirinc',lin('D9A552'),1,.22),('kece',lin('4A0D16'),0,.95)]:
    b=bpy.data.materials[ad].node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*c,1); b.inputs['Metallic'].default_value=me; b.inputs['Roughness'].default_value=ka
K={k:bpy.data.objects[k] for k in 'kqbnrp'}
def koy(t,M,x,y,a=0):
    o=K[t].copy(); o.data=K[t].data.copy(); sc.collection.objects.link(o); o.location=(x,y,0); o.rotation_euler=(0,0,a)
    for i,m in enumerate(o.data.materials):
        if m.name=='ahsap': o.data.materials[i]=M
    return o

sc.render.engine='CYCLES'; p=bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type='OPTIX'; p.get_devices()
for d in p.devices: d.use=d.type=='OPTIX'
sc.cycles.device='GPU'; sc.cycles.samples=64; sc.render.bake.margin=12
D=arg[0]
for t in 'pnbrqk':
    for q in K.values(): q.hide_render=q is not K[t]
    o=K[t]; me=o.data; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o
    w=[i for i,m in enumerate(me.materials) if m.name=='ahsap'][0]
    for x in [u.name for u in me.uv_layers]:
        if x!='UV': me.uv_layers.remove(me.uv_layers[x])
    me.uv_layers.active=me.uv_layers['UV']; me.uv_layers['UV'].active_render=True
    if t in 'rbn':
        for f in me.polygons: f.select=f.material_index==w
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.uv.smart_project(angle_limit=math.radians(80),island_margin=.006); bpy.ops.object.mode_set(mode='OBJECT')
    for c,M in(('kutuphane_%s_w',SIM),('kutuphane_%s_b',ABA),('fildisi_%s_w',FIL),('fildisi_%s_b',GUL)):
        me.materials[w]=M; N=M.node_tree.nodes; im=bpy.data.images.new(t+c,1024,1024); tn=N.new('ShaderNodeTexImage'); tn.image=im; N.active=tn
        for i,m in enumerate(me.materials):
            if i!=w:
                q=m.node_tree.nodes; y=q.get('bos') or q.new('ShaderNodeTexImage'); y.name='bos'; y.image=y.image or bpy.data.images.new('bos',8,8); q.active=y
        bpy.ops.object.bake(type='DIFFUSE',pass_filter={'COLOR'},use_clear=True)
        dk=S+'set/doku_'+c%t+'.webp'; sc.render.image_settings.file_format='WEBP'; sc.render.image_settings.color_mode='RGB'; sc.render.image_settings.quality=84; sc.view_settings.view_transform='Standard'; sc.view_settings.look='None'; im.save_render(dk,scene=sc)
        x=bpy.data.materials.new('a_'+t+c); x.use_nodes=True; b=x.node_tree.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=(.36 if M is SIM else .30); b.inputs['Metallic'].default_value=0
        tt=x.node_tree.nodes.new('ShaderNodeTexImage'); tt.image=im; x.node_tree.links.new(tt.outputs[0],b.inputs['Base Color'])
        me.materials[w]=x; N.remove(tn)
        f=D+'/'+c%t+'.glb'
        glbyaz.yaz(o,f,{x.name:dk})
        print('CIK',t,c,os.path.getsize(f)//1024,'KB')
