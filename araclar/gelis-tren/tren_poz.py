import bpy,math,os,sys
K_=os.path.dirname(os.path.abspath(__file__)).replace('\\','/')+'/'; A=sys.argv[sys.argv.index('--')+1:]; SET=A[0]
t=open(K_+'tren_isik.py',encoding='utf8').read(); sys.argv=['x','--','yok']; exec(t.replace('__file__','K_+"a"').replace("bpy.ops.wm.save_as_mainfile(filepath=O+'isikli.blend')",""))
exec(open(K_+'set_renk.py',encoding='utf8').read())
with bpy.data.libraries.load(K_+'tren/set/%s.blend'%SET) as (a,b): b.objects=list('kqbnrp')
P=dict(zip('kqbnrp',b.objects)); D=[malzemeler(SET,0,.001),malzemeler(SET,1,.001)]
def duzm(ad,r,ro): m=bpy.data.materials.new(ad); m.use_nodes=True; q=m.node_tree.nodes['Principled BSDF']; q.inputs['Base Color'].default_value=(*r,1); q.inputs['Roughness'].default_value=ro; return m
img=bpy.data.images.load(O+'h/maun_d.png')
def ah(ad,k):
    m=duzm(ad,(1,1,1),.22); n=m.node_tree; q=n.nodes.new('ShaderNodeTexImage'); q.image=img; tc=n.nodes.new('ShaderNodeTexCoord'); n.links.new(tc.outputs['Object'],q.inputs[0]); x=n.nodes.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type='MULTIPLY'; x.inputs[0].default_value=1; x.inputs[7].default_value=(*k,1); n.links.new(q.outputs[0],x.inputs[6]); n.links.new(x.outputs[2],n.nodes['Principled BSDF'].inputs['Base Color']); x.clamp_result=False; return m
KO,AC,CE=ah('ko',(.9,.8,.75)),duzm('ac',(.60,.46,.29),.22),ah('ce',(.35,.3,.3)); Z=.734
def kt(x,y,z,sx,sy,sz,m): bpy.ops.mesh.primitive_cube_add(size=1,location=(x,y,z)); o=bpy.context.object; o.scale=(sx,sy,sz); o.data.materials.append(m)
kt(0,0,Z+.010,.49,.49,.020,CE)
for i in range(8):
    for j in range(8): kt((i-3.5)*.055,(j-3.5)*.055,Z+.0205,.0548,.0548,.002,AC if (i+j)%2 else KO)
for o in list(sc.objects):
    if o.name.split('.')[0] in('porselen','kahve') or (o.name.startswith('altinm') and abs(o.location.z-Z)<.01 and math.hypot(o.location.x,o.location.y)>.1): o.hide_render=True
def tas(k,y,i,j,a):
    o=P[k].copy(); o.data=P[k].data.copy(); col.objects.link(o); o.location=((i-3.5)*.055,(j-3.5)*.055,Z+.0215); o.scale=(.001,)*3; o.rotation_euler=(0,0,a); giydir(o,D[y])
for i,w in enumerate('rnbqkbnr'): tas(w,0,i,0,math.pi); tas(w,1,i,7,0)
for i in range(8): tas('p',0,i,{4:3,3:3}.get(i,1),math.pi); tas('p',1,i,{4:4,2:5}.get(i,6),0)
sc.cycles.samples=260
if len(A)<2 or 'o' in A: cek('set/%s_oyuncu'%SET,(0.16,-.90,1.36),(0,.14,.82),48,1080,1500)
if len(A)<2 or 'y' in A: cek('set/%s_yakin'%SET,(-.36,.60,1.0),(.0,.12,.79),44,1600,1100)
