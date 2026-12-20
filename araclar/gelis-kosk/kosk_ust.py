import sys
K_=__import__('os').path.dirname(__import__('os').path.abspath(__file__)).replace('\\','/')+'/'; import bpy
bpy.ops.wm.open_mainfile(filepath=K_+'kosk/isikli.blend'); sc=bpy.context.scene
for o in sc.objects:
    n=o.name.split('.')[0]
    if n in('cam','fenera','Cylinder','tavan','gobek','gobeki','gobeka'): o.visible_camera=False
    if n in('porselen','cay') or (n=='saltin' and o.type=='MESH' and max((v.co.xy.length for v in o.data.vertices))<.6 and max(v.co.z for v in o.data.vertices)>.735): o.hide_render=True
c=bpy.data.cameras.new('u'); c.type='ORTHO'; c.sensor_fit='HORIZONTAL'; c.ortho_scale=.574; o=bpy.data.objects.new('u',c); sc.collection.objects.link(o); o.location=(0,0,2.2); sc.camera=o
sc.render.resolution_x,sc.render.resolution_y=824,1784; sc.cycles.samples=300; sc.view_settings.exposure=-.5; sc.render.image_settings.file_format='PNG'; sc.render.filepath=K_+'kosk/masa_ust.png'; bpy.ops.render.render(write_still=True)
