import bpy,math,os,json,sys
from mathutils import Vector,Matrix
O=os.path.dirname(os.path.abspath(__file__)).replace('\\','/')+'/kosk/'
bpy.ops.wm.open_mainfile(filepath=O+'oda.blend'); sc=bpy.context.scene; col=sc.collection
src=open(O+'../isik.py',encoding='utf8').read(); exec(src[src.index("def isik("):src.index("def mumluk(")])
for x,y,z,s in json.load(open(O+'fener.json')): isik('fener','POINT',(x,y,z),7.5*s*s,(1,.70,.42),.07*s)
for o in sc.objects:   # fener ışığı camdan geçsin
    if o.name.split('.')[0] in('cam','bogaz'): o.visible_shadow=False
for c in(-1.8,0,1.8): isik('gun','AREA',(c,3.34,1.75),85,(1,.62,.50),1.25,(0,-1,-.22),1.4)
g=bpy.data.lights.new('gunes','SUN'); g.energy=11; g.color=(1,.47,.22); g.angle=math.radians(1.6); go=bpy.data.objects.new('gunes',g); col.objects.link(go); go.rotation_euler=Vector((.62,-1,-.30)).to_track_quat('-Z','Y').to_euler()
isik('ates','AREA',(-2.9-.08,.10,.30),20,(1,.36,.09),.5,(1,0,-.02),.30); isik('ates2','POINT',(-2.9-.08,.10,.34),8,(1,.32,.07),.08)
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.05,.032,.030,1)
sc.render.engine='CYCLES'; p=bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type='OPTIX'; p.get_devices()
for d in p.devices: d.use=d.type=='OPTIX'
sc.cycles.device='GPU'; sc.cycles.samples=160; sc.cycles.use_denoising=True; sc.cycles.denoiser='OPENIMAGEDENOISE'; sc.cycles.sample_clamp_indirect=6
sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=.2
bpy.ops.wm.save_as_mainfile(filepath=O+'isikli.blend')
def cek(ad,yer,hedef,fov,w=720,h=1280):
    c=bpy.data.cameras.new('k'); c.sensor_fit='VERTICAL'; c.angle=math.radians(fov); o=bpy.data.objects.new('k',c); col.objects.link(o); o.location=yer; o.rotation_euler=(Vector(hedef)-Vector(yer)).to_track_quat('-Z','Y').to_euler(); sc.camera=o; sc.render.resolution_x,sc.render.resolution_y=w,h; sc.render.filepath=O+ad+'.jpg'; sc.render.image_settings.file_format='JPEG'; bpy.ops.render.render(write_still=True)
def oyun(yaw,pitch,uz,hy,hz):   # oyundaki geliş kamerası
    s=.055; t=Vector((0,-(-hz*s),.734+.36*s+hy*s)); d=uz*s; return t+Vector((math.sin(yaw)*math.cos(pitch)*d,-math.cos(yaw)*math.cos(pitch)*d,math.sin(pitch)*d)),t
n=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['dik','yan']
y,t=oyun(.55,.16,61,9,6.4); 
if 'dik' in n: cek('r_dik',y,t,62)
y,t=oyun(.62,.22,54,5,3)
if 'yan' in n: cek('r_yan',y,t,50,1600,900)
if 'sol' in n: cek('r_sol',(1.9,-1.2,1.5),(-2.9,.3,1.4),62,1400,1000)
if 'sag' in n: cek('r_sag',(-1.9,-1.2,1.5),(2.9,.3,1.4),62,1400,1000)
if 'tav' in n: cek('r_tav',(0,-2.2,1.2),(0,.4,3.2),70,1400,1000)
if 'masa' in n: cek('r_masa',(.45,-1.15,1.5),(0,.05,.72),44,1300,1000)
