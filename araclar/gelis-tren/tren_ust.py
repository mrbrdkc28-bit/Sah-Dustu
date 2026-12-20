import sys
K_=__import__('os').path.dirname(__import__('os').path.abspath(__file__)).replace('\\','/')+'/'; import bpy
bpy.ops.wm.open_mainfile(filepath=K_+'tren/isikli.blend'); sc=bpy.context.scene
for o in sc.objects:
    n=o.name.split('.')[0]
    if n in('cam','altinl','tavan','kaburga','altinc'): o.visible_camera=False
    if o.name.startswith('Y_') or n in('porselen','kahve') or n.startswith('Torus') or (n=='altinm' and o.type=='MESH' and (lambda V:sum((o.matrix_world@v.co).z for v in V)/len(V)>.737)(o.data.vertices)): o.hide_render=True
c=bpy.data.cameras.new('u'); c.type='ORTHO'; c.sensor_fit='HORIZONTAL'; c.ortho_scale=.574; o=bpy.data.objects.new('u',c); sc.collection.objects.link(o); o.location=(0,0,2.2); sc.camera=o
p=bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type='OPTIX'; p.get_devices()
for d in p.devices: d.use=d.type=='OPTIX'
sc.cycles.device='GPU'
sc.render.resolution_x,sc.render.resolution_y=824,1784; sc.cycles.samples=300; sc.view_settings.exposure=-.5; sc.render.image_settings.file_format='PNG'; sc.render.filepath=K_+'tren/masa_ust.png'; bpy.ops.render.render(write_still=True)
