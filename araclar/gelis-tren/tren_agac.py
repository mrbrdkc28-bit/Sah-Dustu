import bpy,math,os
from mathutils import Vector
O=os.path.dirname(os.path.abspath(__file__)).replace('\\','/')+'/tren/'
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
bpy.ops.import_scene.gltf(filepath=O+'m/fir_sapling_medium/fir_sapling_medium.gltf')
A=[o for o in bpy.data.objects if o.type=='MESH']; bpy.context.view_layer.update()
for m in bpy.data.materials:
    if not m.use_nodes: continue
    t=m.node_tree; n=t.nodes; L=t.links.new; b=n.get('Principled BSDF'); 
    if not b: continue
    g=n.new('ShaderNodeNewGeometry'); s=n.new('ShaderNodeSeparateXYZ'); L(g.outputs['Normal'],s.inputs[0]); ns=n.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value=7; ns.inputs['Detail'].default_value=4; tc=n.new('ShaderNodeTexCoord'); L(tc.outputs['Object'],ns.inputs['Vector'])
    ab=n.new('ShaderNodeMath'); ab.operation='ABSOLUTE'; L(s.outputs[2],ab.inputs[0]); ao=n.new('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value=.16; ao.samples=8; ao.inputs['Normal'].default_value=(0,0,1)
    c=n.new('ShaderNodeCombineXYZ'); c.inputs[2].default_value=1; L(c.outputs[0],ao.inputs['Normal'])
    mu=n.new('ShaderNodeMath'); mu.operation='MULTIPLY'; L(ao.outputs['AO'],mu.inputs[0]); ad=n.new('ShaderNodeMath'); ad.operation='MULTIPLY_ADD'; L(ns.outputs['Fac'],ad.inputs[0]); ad.inputs[1].default_value=1.1; ad.inputs[2].default_value=.1; L(ad.outputs[0],mu.inputs[1])
    r=n.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.34; r.color_ramp.elements[1].position=.66; L(mu.outputs[0],r.inputs[0])
    mi=n.new('ShaderNodeMix'); mi.data_type='RGBA'; L(r.outputs[0],mi.inputs['Factor']); e=b.inputs['Base Color'].links
    if e: L(e[0].from_socket,mi.inputs[6])
    mi.inputs[7].default_value=(.80,.86,.95,1); L(mi.outputs[2],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.9
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.33,.50,.80,1); w.node_tree.nodes['Background'].inputs[1].default_value=.80
sc.render.engine='CYCLES'; p=bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type='OPTIX'; p.get_devices()
for d in p.devices: d.use=d.type=='OPTIX'
sc.cycles.device='GPU'; sc.cycles.samples=96; sc.render.film_transparent=True; sc.view_settings.view_transform='Standard'; sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_mode='RGBA'; sc.cycles.transparent_max_bounces=24
for i,o in enumerate(A):
    for q in A: q.hide_render=q is not o
    from mathutils import Matrix
    mw=o.matrix_world.copy(); cx=mw.translation.copy(); EK=[]
    for a,sz in((1.15,.93),(2.3,.97),(3.7,.86)):
        e=o.copy(); sc.collection.objects.link(e); e.matrix_world=Matrix.Translation(cx)@Matrix.Rotation(a,4,'Z')@Matrix.Scale(sz,4)@Matrix.Translation(-cx)@mw; e.hide_render=False; EK.append(e)
    P=[o.matrix_world@Vector(c) for c in o.bound_box]; lo=[min(q[k] for q in P) for k in range(3)]; hi=[max(q[k] for q in P) for k in range(3)]; print('AGAC',o.name,lo,hi)
    h=hi[2]-lo[2]; c=bpy.data.cameras.new('c'); c.type='ORTHO'; c.sensor_fit='VERTICAL'; c.ortho_scale=h*1.02; c.clip_end=500; k=bpy.data.objects.new('c',c); sc.collection.objects.link(k); k.location=((lo[0]+hi[0])/2,lo[1]-30,(lo[2]+hi[2])/2); k.rotation_euler=(math.pi/2,0,0); sc.camera=k
    sc.render.resolution_y=1024; sc.render.resolution_x=int(1024*(hi[0]-lo[0])/h)+8; sc.render.filepath=O+'h/agac%d.png'%i; bpy.ops.render.render(write_still=True)
    for e in EK: e.hide_render=True
