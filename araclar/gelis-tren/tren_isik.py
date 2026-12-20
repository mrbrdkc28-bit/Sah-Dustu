import bpy,math,os,json,sys
from mathutils import Vector,Matrix
O=os.path.dirname(os.path.abspath(__file__)).replace('\\','/')+'/tren/'
bpy.ops.wm.open_mainfile(filepath=O+'oda.blend'); sc=bpy.context.scene; col=sc.collection
src=open(O+'../isik.py',encoding='utf8').read(); exec(src[src.index("def isik("):src.index("def mumluk(")])
SIC=(1,.58,.27)
for k,x,y,z,s in json.load(open(O+'lamba.json')):
    if k=='tavan': isik('lamba','POINT',(x,y,z-.06),40*s*s,SIC,.12*s)
    elif k=='aplik': isik('lamba','POINT',(x,y,z),8,SIC,.05)
    else: isik('lamba','POINT',(x,y,z),12,SIC,.05)
for o in sc.objects:
    n=o.name.split('.')[0]
    if n in('cam','dag','agac','kar'): o.visible_shadow=False
    if n in('dag','agac','kar'): o.visible_diffuse=False
MV=(.50,.70,1)
for s in(-1,1):
    for y in(-3.05,-1.45,.15): isik('gun','AREA',(s*2.02,y,1.6),26,MV,1.05,(-s,0,-.18),1.1)
for a in(18,54,90,126,162): x,y=-1.95*math.cos(math.radians(a)),1.95+1.14*math.sin(math.radians(a)); isik('gun','AREA',(x,y,1.45),24,MV,.8,(-x,-(y-1.2),-.35),1.1)
isik('yil','POINT',(-1.15,.45,1.0),5,(1,.60,.28),.30)
if 'sade' in sys.argv:
    for o in list(sc.objects):
        if o.name.startswith('Y_') or o.name.startswith('yil'): o.hide_render=True
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.10,.14,.22,1)
sc.render.engine='CYCLES'; p=bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type='OPTIX'; p.get_devices()
for d in p.devices: d.use=d.type=='OPTIX'
sc.cycles.device='GPU'; sc.cycles.samples=160; sc.cycles.use_denoising=True; sc.cycles.denoiser='OPENIMAGEDENOISE'; sc.cycles.sample_clamp_indirect=6; sc.cycles.transparent_max_bounces=32
sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=.25
bpy.ops.wm.save_as_mainfile(filepath=O+'isikli.blend')
k=open(O+'../kosk_isik.py',encoding='utf8').read(); exec(k[k.index("def cek("):k.index("n=sys.argv")].replace("o.location=yer;","o.location=yer; c.clip_end=2000;"))
n=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['dik','yan']
y,t=oyun(.52,.065,60,9,6.4)
if 'dik' in n: cek('r_dik',y,t,62)
y,t=oyun(.58,.11,53,7,3)
if 'yan' in n: cek('r_yan',y,t,54,1600,900)
if 'tav' in n: cek('r_tav',(0,-2.2,1.2),(0,.6,2.5),70,1400,1000)
if 'masa' in n: cek('r_masa',(.55,-1.25,1.55),(0,.05,.70),44,1300,1000)
if 'kol' in n: cek('r_kol',(1.2,-.4,1.35),(-.2,1.3,.6),50,1300,1000)
if 'sol' in n: cek('r_sol',(1.4,-.8,1.4),(-1.85,.2,1.3),62,1400,1000)
