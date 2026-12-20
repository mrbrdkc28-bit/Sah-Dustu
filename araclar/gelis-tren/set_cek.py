import bpy,math,os,sys
from mathutils import Vector
K_=os.path.dirname(os.path.abspath(__file__)).replace('\\','/')+'/'; A=sys.argv[sys.argv.index('--')+1:]; SET=A[0]
bpy.ops.wm.open_mainfile(filepath=K_+'tren/set/%s.blend'%SET); sc=bpy.context.scene; exec(open(K_+'set_renk.py',encoding='utf8').read())
K={k:bpy.data.objects[k] for k in 'kqbnrp'}; D=[malzemeler(SET,0),malzemeler(SET,1)]
for j,y in enumerate((1,0)):
    for i,t in enumerate('kqbnrp'):
        o=K[t].copy(); o.data=K[t].data.copy(); sc.collection.objects.link(o); o.location=((i-2.5)*56+(j*14-14),-j*84+40,0); o.rotation_euler=(0,0,math.radians(-62) if t=='n' else math.radians(-38) if t=='b' else math.radians(-10 if t=='k' else 0)); giydir(o,D[y])
for o in K.values(): o.hide_render=True
c=open(K_+'kosk_tascek.py',encoding='utf8').read(); c=c[c.index("sc.render.engine='CYCLES'"):c.index("V=[((0,-760")]; exec(c.replace("arg","A"))
V=[((0,-760,330),(0,-6,34),75,1800,1200),((-70,-340,130),(-60,-40,46),62,1300,1100),((-150,-250,90),(-139,-30,62),95,1100,1100),((-60,-420,150),(-95,0,52),85,1300,1100)]
for i,(l,h,f,x,y) in enumerate(V):
    if len(A)>1 and str(i) not in A[1:]: continue
    o=sc.camera; o.location=l; o.data.lens=f; o.rotation_euler=(Vector(h)-o.location).to_track_quat('-Z','Y').to_euler(); sc.render.resolution_x,sc.render.resolution_y=x,y; sc.render.image_settings.file_format='JPEG'; sc.render.filepath=K_+'tren/set/%s_%d.jpg'%(SET,i); bpy.ops.render.render(write_still=True)
