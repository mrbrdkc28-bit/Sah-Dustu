import bpy,math,os,json
from mathutils import Vector,Matrix
O=os.path.dirname(os.path.abspath(__file__)).replace('\\','/')+'/oda/'
bpy.ops.wm.open_mainfile(filepath=O+'oda.blend'); sc=bpy.context.scene; col=sc.collection; ALEV=[]
def isik(ad,tip,yer,w,renk,boy=.02,yon=None,b2=None):
    l=bpy.data.lights.new(ad,tip); l.energy=w; l.color=renk
    if tip=='AREA': l.shape='RECTANGLE'; l.size=boy; l.size_y=b2 or boy
    else: l.shadow_soft_size=boy
    o=bpy.data.objects.new(ad,l); o.location=yer; col.objects.link(o)
    if yon: o.rotation_euler=Vector(yon).to_track_quat('-Z','Y').to_euler()
    return o
def mumluk(sec,yer,s,ry):
    es=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=O+'m/brass_candleholders/brass_candleholders.gltf')
    for o in [o for o in bpy.data.objects if o not in es]:
        if o.type!='MESH' or not o.name.startswith(sec): bpy.data.objects.remove(o); continue
        o.parent=None; o.matrix_world=Matrix.Translation(Vector(yer))@Matrix.Rotation(ry,4,'Z')@Matrix.Scale(s,4); o['m']='brass_candleholders'
        V=sorted(((o.matrix_world@v.co) for v in o.data.vertices),key=lambda v:-v.z); T=[]
        for v in V:
            if v.z<V[0].z-.28*s: break
            if all((Vector((v.x-t.x,v.y-t.y))).length>.05*s for t in T): T.append(v.copy())
        T=[t for t in T if sum(1 for v in V if (Vector((v.x-t.x,v.y-t.y))).length<.012*s and abs(v.z-t.z)<.03)>3]
        for t in T: ALEV.append([*t,.020*s/.9]); isik('mum','POINT',t+Vector((0,0,.012)),1.0,(1,.52,.2),.008)
        print(sec,len(T),[round(t.z,2) for t in T])
        t=sum(len(p.vertices)-2 for p in o.data.polygons)
        if t>6000: q=o.modifiers.new('d','DECIMATE'); q.ratio=6000/t
yb=3.0-.38
mumluk('brass_candleholder_02',(-.60,yb-.11,1.16),.9,0); mumluk('brass_candleholder_02',(.60,yb-.11,1.16),.9,0)
es=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=O+'m/side_table_tall_01/side_table_tall_01.gltf')
for o in [o for o in bpy.data.objects if o not in es]:
    if o.type=='MESH': o.parent=None; o.matrix_world=Matrix.Translation((-1.62,2.02,0)); o['m']='side_table_tall_01'
    else: bpy.data.objects.remove(o)
mumluk('brass_candleholder_03',(-1.62,2.02,.761),.85,.4)
AV=[]
for n,z,r,b in((6,-.584,.233,1.05),(12,-.661,.347,.27)):
    for i in range(n): t=b+i/n*2*math.pi; p=(math.sin(t)*r,-math.cos(t)*r,3.3+z); AV.append(p); isik('avize','POINT',(p[0],p[1],p[2]+.012),9.5,(1,.66,.38),.012)
isik('ates','AREA',(0,yb+.10,.36),34,(1,.36,.09),.62,(0,-1,-.05),.34); isik('ates2','POINT',(0,yb+.15,.40),12,(1,.32,.07),.10)
isik('ay','AREA',(-3.02,.4,1.6),55,(.42,.60,1),1.45,(1,.05,-.35),2.2)
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.02,.018,.015,1)
json.dump(dict(mum=ALEV,avize=AV),open(O+'alev.json','w'))
sc.render.engine='CYCLES'; p=bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type='OPTIX'; p.get_devices()
for d in p.devices: d.use=d.type=='OPTIX'
sc.cycles.device='GPU'; sc.cycles.samples=96; sc.cycles.use_denoising=True; sc.cycles.denoiser='OPENIMAGEDENOISE'; sc.cycles.sample_clamp_indirect=6
sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'
bpy.ops.wm.save_as_mainfile(filepath=O+'isikli.blend')
