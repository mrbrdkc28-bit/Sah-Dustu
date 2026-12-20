import bpy,math,os,sys
from mathutils import Vector
K_=os.path.dirname(os.path.abspath(__file__)).replace('\\','/')+'/'
t=open(K_+'kosk_isik.py',encoding='utf8').read(); arg=['yok']; sys.argv=['x','--','yok']; S=K_; exec(t.replace('__file__','K_+"a"').replace("bpy.ops.wm.save_as_mainfile(filepath=O+'isikli.blend')",""))
c=open(K_+'kosk_tascek.py',encoding='utf8').read(); exec(c[c.index("import numpy as np\ndef sir"):c.index("lin=lambda")]); exec(c[c.index("lin=lambda"):c.index("BEY=sir")])
with bpy.data.libraries.load(K_+'kosk/set/taslar.blend') as (a,b): b.objects=list('kqbnrp')
P=dict(zip('kqbnrp',b.objects)); exec(c[c.index("BEY=sir"):c.index("K={k:")])
for m in (BEY,LAC):
    for n in m.node_tree.nodes:
        if n.type=='AMBIENT_OCCLUSION': n.inputs['Distance'].default_value=.0045
        if n.type=='TEX_NOISE': n.inputs['Scale'].default_value=.09
for m in {m for o in P.values() for m in o.data.materials}:
    b=m.node_tree.nodes['Principled BSDF']; a=m.name.split('.')[0]
    if a=='altin': b.inputs['Base Color'].default_value=(*lin('E0AE58'),1); b.inputs['Metallic'].default_value=1; b.inputs['Roughness'].default_value=.20
    if a=='kece': b.inputs['Base Color'].default_value=(*lin('14403F'),1); b.inputs['Roughness'].default_value=.95
def duzm(ad,r,ro): m=bpy.data.materials.new(ad); m.use_nodes=True; q=m.node_tree.nodes['Principled BSDF']; q.inputs['Base Color'].default_value=(*r,1); q.inputs['Roughness'].default_value=ro; return m
img=bpy.data.images.load(O+'h/ceviz_d.png'); 
def ah(ad,k):
    m=duzm(ad,(1,1,1),.25); n=m.node_tree; q=n.nodes.new('ShaderNodeTexImage'); q.image=img; tc=n.nodes.new('ShaderNodeTexCoord'); n.links.new(tc.outputs['Object'],q.inputs[0]); x=n.nodes.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type='MULTIPLY'; x.inputs[0].default_value=1; x.inputs[7].default_value=(*k,1); n.links.new(q.outputs[0],x.inputs[6]); n.links.new(x.outputs[2],n.nodes['Principled BSDF'].inputs['Base Color']); x.clamp_result=False; return m
KO,AC,CE=ah('ko',(.95,.85,.8)),duzm('ac',(.60,.49,.34),.25),ah('ce',(.6,.5,.45)); Z=.734
def kt(x,y,z,sx,sy,sz,m): bpy.ops.mesh.primitive_cube_add(size=1,location=(x,y,z)); o=bpy.context.object; o.scale=(sx,sy,sz); o.data.materials.append(m)
kt(0,0,Z+.010,.49,.49,.020,CE)
for i in range(8):
    for j in range(8): kt((i-3.5)*.055,(j-3.5)*.055,Z+.0205,.0548,.0548,.002,AC if (i+j)%2 else KO)
def tas(k,M,i,j,a):
    o=P[k].copy(); o.data=P[k].data.copy(); col.objects.link(o); o.location=((i-3.5)*.055,(j-3.5)*.055,Z+.0215); o.scale=(.001,)*3; o.rotation_euler=(0,0,a)
    for q,m in enumerate(o.data.materials):
        if m.name.startswith('govde'): o.data.materials[q]=M
        if m.name.startswith('kusak'): o.data.materials[q]=KB if M is BEY else KS
YON=math.radians(200)
W='rnbqkbnr'
for i in range(8): tas(W[i],BEY,i,0,math.pi if W[i]=='n' else 0); tas(W[i],LAC,i,7,0)
for i in range(8): tas('p',BEY,i,{4:3,3:3}.get(i,1),0); tas('p',LAC,i,{4:4,2:5}.get(i,6),0)
sc.cycles.samples=300
cek('p_oyuncu',(0.16,-.86,1.36),(0,.12,.80),48,1080,1500)
cek('p_yakin',(.36,-.40,.94),(-.03,-.02,.775),36,1600,1100)
