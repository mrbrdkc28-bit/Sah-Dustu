import bpy,math,os,random
from mathutils import Vector,Matrix
O=os.path.dirname(os.path.abspath(__file__)).replace('\\','/')+'/tren/'; bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; random.seed(3); pi=math.pi
V=[];F=[];MI=[]
def cubuk(a,b,r0,r1,mi):
    t=(b-a).normalized(); u=t.cross(Vector((.3,.2,1))).normalized(); v=t.cross(u); n=len(V)
    for p,r in((a,r0),(b,r1)):
        for k in range(4): V.append(p+(u*math.cos(k*pi/2)+v*math.sin(k*pi/2))*r)
    for k in range(4): F.append((n+k,n+(k+1)%4,n+4+(k+1)%4,n+4+k)); MI.append(mi)
def dal(a,yon,L,kal,der):
    n=int(L/.0062); p=a.copy(); d=yon.normalized()
    for i in range(n):
        q=i/n; e=p+d*(L/n); cubuk(p,e,kal*(1-q*.7),kal*(1-q*.7),0); p=e; d=(d+Vector((random.gauss(0,.012),random.gauss(0,.012),-.0015))).normalized()
        yan=d.cross(Vector((0,0,1))).normalized(); ust=yan.cross(d)
        for k in range(5 if der else 4):
            an=random.uniform(-.25,pi+.25); y=yan*math.cos(an)+ust*math.sin(an)*.7; l=.046*random.uniform(.75,1.1)*(1 if q<.93 else .8); t=(y*random.uniform(.75,1.05)+d*random.uniform(.45,.8)).normalized(); cubuk(p,p+t*l,.0021,.0007,1+random.randrange(3))
        if der==0 and q>.06 and i%9==0:
            s=1 if (i//9)%2 else -1; dal(p,d+yan*s*random.uniform(.85,1.15),(.40*(1-q)**.8+.07)*random.uniform(.85,1.1),.0035,1)
        if der==1 and L>.2 and i%14==7 and q<.75: dal(p,d+yan*(1 if (i//14)%2 else -1),.10*(1-q)+.05,.0025,2)
dal(Vector((0,0,0)),Vector((1,0,0)),1.0,.006,0)
me=bpy.data.meshes.new('d'); me.from_pydata(V,[],F); 
for c in((.16,.075,.03),(.020,.105,.030),(.035,.150,.040),(.060,.195,.060)):
    m=bpy.data.materials.new('m'); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=.6; me.materials.append(m)
for p,i in zip(me.polygons,MI): p.material_index=i
o=bpy.data.objects.new('d',me); sc.collection.objects.link(o); xs=[v[1] for v in V]; zs=[v[0] for v in V]; print('DAL',len(F),min(xs),max(xs),min(zs),max(zs))
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1); w.node_tree.nodes['Background'].inputs[1].default_value=1.1
l=bpy.data.lights.new('l','SUN'); l.energy=1.6; l.angle=.3; q=bpy.data.objects.new('l',l); sc.collection.objects.link(q); q.rotation_euler=(.5,.4,0)
c=bpy.data.cameras.new('c'); c.type='ORTHO'; c.ortho_scale=1.06; k=bpy.data.objects.new('c',c); sc.collection.objects.link(k); k.location=(.52,0,5); sc.camera=k
sc.render.engine='CYCLES'; p=bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type='OPTIX'; p.get_devices()
for d in p.devices: d.use=d.type=='OPTIX'
sc.cycles.device='GPU'; sc.cycles.samples=128; sc.render.film_transparent=True; sc.view_settings.view_transform='Standard'; sc.render.resolution_x=1024; sc.render.resolution_y=1024; sc.render.image_settings.color_mode='RGBA'; sc.render.filepath=O+'h/dal_ham.png'; bpy.ops.render.render(write_still=True)
