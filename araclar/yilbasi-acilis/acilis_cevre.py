# Yılbaşı açılışı 2/2: kar, çamlar, gök, buhar, kamera, çizim (acilis_tren.py içinden çalışır)
def hatx(y): s=y-NY; return NX-R*(1-math.sqrt(max(0,1-(min(s,R*.97)/R)**2)))
def zemin(x,y):
    d=abs(x-hatx(y)); g=min(1,max(0,(d-2.2)/5)); g=g*g*(3-2*g)
    return -.12-.55*min(1,max(0,(d-1.7)/1.6))*(1-g)+g*(.1+.9*noise.noise(Vector((x*.07,y*.07,0)))+.10*noise.noise(Vector((x*.33,y*.33,3)))+.02*max(0,d-12))
xs=sorted(set([round(-12+i*.16,3) for i in range(151)]+[round(-95+i*1.6,3) for i in range(119)])); ys=[]; y=-3
while y<260: ys.append(y); y+=.16+max(0,y-8)*.018
n=len(xs); obj('kar',[(x,y,zemin(x,y)+.022*noise.noise(Vector((x*2.2,y*2.2,7)))+.05*noise.noise(Vector((x*.9,y*.9,4)))) for y in ys for x in xs],[(j*n+i,j*n+i+1,(j+1)*n+i+1,(j+1)*n+i) for j in range(len(ys)-1) for i in range(n-1)],KARM)
nt=KARM.node_tree; b=nt.nodes['Principled BSDF']; ns=nt.nodes.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value=5; ns.inputs['Detail'].default_value=8; bu=nt.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=.6; bu.inputs['Distance'].default_value=.05; tc=nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(tc.outputs['Object'],ns.inputs['Vector']); nt.links.new(ns.outputs['Fac'],bu.inputs['Height']); nt.links.new(bu.outputs['Normal'],b.inputs['Normal'])
for sd in(-.76,.76):
    V=[];F=[]
    for k in range(260):
        p,a=yol(-13+k*.55 if k<200 else 97+(k-200)*1.2); e=Vector((math.cos(a),math.sin(a),0))
        for dx,z in((-.035,-.14),(-.035,0),(.035,0),(.035,-.14)): V.append(p+e*(sd+dx)+Vector((0,0,z)))
    for k in range(259):
        for j in range(3): F.append((4*k+j,4*k+j+1,4*k+5+j,4*k+4+j))
    obj('ray',V,F,CEL,None,False)
random.seed(1)
for k in range(150): p,a=yol(-13+k*.62); g=ekle(bpy.data.objects.new('tr',None)); g.location=p+Vector((0,0,-.14)); g.rotation_euler=(0,0,a+random.uniform(-.02,.02)); kutu(-1.25,1.25,-.12,.12,-.12,random.uniform(.03,.06),AHS,g,.01)
# --- çamlar ---
once=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=K+'tren/m/fir_sapling_medium/fir_sapling_medium.gltf'); FI=[o for o in bpy.data.objects if o not in once and o.type=='MESH']; bpy.context.view_layer.update()
for m in {s.material for o in FI for s in o.material_slots}:
    t=m.node_tree; N=t.nodes.new; Li=t.links.new; b=t.nodes.get('Principled BSDF')
    if not b: continue
    g=N('ShaderNodeNewGeometry'); s=N('ShaderNodeSeparateXYZ'); Li(g.outputs['Normal'],s.inputs[0]); ab=N('ShaderNodeMath'); ab.operation='ABSOLUTE'; Li(s.outputs[2],ab.inputs[0]); ns=N('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value=6; tc=N('ShaderNodeTexCoord'); Li(tc.outputs['Object'],ns.inputs['Vector']); mu=N('ShaderNodeMath'); mu.operation='MULTIPLY_ADD'; Li(ns.outputs['Fac'],mu.inputs[0]); mu.inputs[1].default_value=1.2; Li(ab.outputs[0],mu.inputs[2]); r=N('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.72; r.color_ramp.elements[1].position=1.0; Li(mu.outputs[0],r.inputs[0])
    mi=N('ShaderNodeMix'); mi.data_type='RGBA'; Li(r.outputs[0],mi.inputs['Factor']); e=b.inputs['Base Color'].links
    if e: Li(e[0].from_socket,mi.inputs[6])
    mi.inputs[7].default_value=(.78,.85,.96,1); Li(mi.outputs[2],b.inputs['Base Color'])
FB=[]
for o in FI:
    P=[o.matrix_world@Vector(c) for c in o.bound_box]; lo=min(q[2] for q in P); hi=max(q[2] for q in P); w=o.matrix_world; me=o.data.copy(); me.transform(Matrix.Scale(1/(hi-lo),4)@Matrix.Translation((-w.translation.x,-w.translation.y,-lo))@w); FB.append(me); print('CAM',o.name,len(me.polygons)); o.hide_render=True
random.seed(12); nag=0; EXY=(1.5,60) if YON=='dik' else (-19,34)
for k in range(1500):
    y=random.uniform(6,210); x=random.uniform(-70,60)*(.35+.65*min(1,y/90)); d=x-hatx(y)
    if -7.5<d<5.2 or (d<0 and y<34 and x>-5.5-.22*y): continue
    if abs(x-EXY[0])<4.5 and -16<y-EXY[1]<4: continue
    h=random.uniform(5,11)*(1+.2*(y>80))
    for a in(0,2.2): o=ekle(bpy.data.objects.new('cam',random.choice(FB))); o.location=(x,y,zemin(x,y)-.1); o.rotation_euler=(random.uniform(-.03,.03),0,random.uniform(0,6.3)+a); o.scale=(h*1.15,h*1.15,h); nag+=1
print('AGAC',nag)
# --- pencereleri yanan kulübe ---
EV=ekle(bpy.data.objects.new('ev',None)); ex,ey=(1.5,60) if YON=='dik' else (-19,34); EV.location=(ex,ey,zemin(ex,ey)); EV.rotation_euler=(0,0,.35); kutu(-2.2,2.2,-1.8,1.8,-.5,2.3,AHS,EV,.03)
for x in(-1.2,1.2): kutu(x-.42,x+.42,-1.84,-1.79,.8,1.75,CAM,EV,0); kutu(x-.03,x+.03,-1.87,-1.83,.8,1.75,AHS,EV,0)
for s in(-1,1): obj('c',[(0,-2.4,4.1),(0,2.4,4.1),(s*2.9,2.4,1.9),(s*2.9,-2.4,1.9)],[(0,1,2,3)],KARM,EV).modifiers.new('s','SOLIDIFY').thickness=.35
obj('u',[(-2.2,-1.8,2.3),(2.2,-1.8,2.3),(0,-1.8,4.0)],[(0,1,2)],AHS,EV); kutu(1.0,1.5,.2,.7,2.5,4.6,SIY,EV)
# --- ön planda fener ---
fx,fy=(-3.95,8.9) if YON=='dik' else (-5.1,10.5); FN=ekle(bpy.data.objects.new('fener',None)); FN.location=(fx,fy,zemin(fx,fy)-.05); FN.rotation_euler=(0,0,.3)
torna([(.17,0),(.17,.25),(.11,.32),(.07,.45),(.055,.6),(.045,2.45),(.09,2.50),(.05,2.56)],SIY,FN,(0,0,0),'z',24); torna([(.10,2.56),(.17,2.62),(.17,2.65)],SIY,FN,(0,0,0),'z',6); torna([(.135,2.65),(.185,3.02)],CAM,FN,(0,0,0),'z',6); torna([(.25,3.02),(.20,3.08),(.07,3.22),(.05,3.30),(.0001,3.36)],SIY,FN,(0,0,0),'z',6); torna([(.235,3.065),(.20,3.14),(.08,3.28),(.0001,3.31)],KARM,FN,(0,0,0),'z',12)
for i in range(6): a=2*pi*i/6; boru((.145*math.cos(a),.145*math.sin(a),2.65),(.195*math.cos(a),.195*math.sin(a),3.02),.013,SIY,FN)
celenk([Vector((.24*math.sin(2*pi*i/14),-.07,2.12+.24*math.cos(2*pi*i/14))) for i in range(15)],FN,.42,.024,2); fiyonk((0,-.14,1.90),.22,FN)
# --- dağ silueti: katmanlı gürültü sırtları ---
def sirt(y0,boy,ta,c,ek,al=0):
    m=bpy.data.materials.new('sirt'); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=1; N=nt.nodes.new; Li=nt.links.new
    g=N('ShaderNodeNewGeometry'); s=N('ShaderNodeSeparateXYZ'); Li(g.outputs['Normal'],s.inputs[0]); r=N('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.30; r.color_ramp.elements[0].color=(.03,.04,.06,1); r.color_ramp.elements[1].position=.50; r.color_ramp.elements[1].color=(.70,.78,.90,1); Li(s.outputs[2],r.inputs[0]); Li(r.outputs[0],b.inputs['Base Color'])
    nx,ny=420,60; V=[]
    for j in range(ny):
        for i in range(nx):
            x=-420+840*i/(nx-1); q=j/(ny-1); v=Vector((x*.006+ta,q*1.4,ta)); h=0; a=1; f=1
            for k in range(6): h+=a*(1-abs(noise.noise(v*f)*1.7)); a*=.47; f*=2.1
            V.append((x,y0+q*130,boy*(h/1.9)**2.2*math.sin(min(1,q*1.6)*pi/2)-8))
    obj('sirt',V,[(j*nx+i,j*nx+i+1,(j+1)*nx+i+1,(j+1)*nx+i) for j in range(ny-1) for i in range(nx-1)],m)
sirt(330,185,ek=0,ta=3.3,c=0); sirt(250,85,ek=0,ta=8.1,c=0)
# --- gök: yıldızlı gece ---
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; nt=w.node_tree; nt.nodes.clear(); N=nt.nodes.new; Li=nt.links.new
def mat(op,a,b=None):
    q=N('ShaderNodeMath'); q.operation=op; Li(a,q.inputs[0])
    if b is not None:
        if isinstance(b,(int,float)): q.inputs[1].default_value=b
        else: Li(b,q.inputs[1])
    return q.outputs[0]
tc=N('ShaderNodeTexCoord'); sx=N('ShaderNodeSeparateXYZ'); Li(tc.outputs['Generated'],sx.inputs[0]); r=N('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].position=0; e[0].color=(.085,.15,.30,1); e[1].position=.60; e[1].color=(.006,.014,.045,1); q=e.new(.18); q.color=(.035,.075,.19,1); Li(sx.outputs[2],r.inputs[0])
vo=N('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value=95; Li(tc.outputs['Generated'],vo.inputs['Vector']); sp=N('ShaderNodeSeparateColor'); Li(vo.outputs['Color'],sp.inputs[0]); yl=mat('MULTIPLY',mat('MULTIPLY',mat('LESS_THAN',vo.outputs['Distance'],.075),mat('POWER',sp.outputs[0],5)),2.6)
cc=N('ShaderNodeCombineColor'); [Li(yl,cc.inputs[k]) for k in range(3)]; ad=N('ShaderNodeMix'); ad.data_type='RGBA'; ad.blend_type='ADD'; ad.inputs['Factor'].default_value=1; Li(r.outputs[0],ad.inputs[6]); Li(cc.outputs[0],ad.inputs[7]); bg=N('ShaderNodeBackground'); Li(ad.outputs[2],bg.inputs[0]); ou=N('ShaderNodeOutputWorld'); Li(bg.outputs[0],ou.inputs[0])
# --- ışıklar ---
def isik(tip,yer,hed,en,rk,by,ata=None,**k):
    l=bpy.data.lights.new('l',tip); l.energy=en; l.color=rk
    if tip=='AREA': l.size=by
    elif tip=='SUN': l.angle=by
    else: l.shadow_soft_size=by
    for a,v in k.items(): setattr(l,a,v)
    o=ekle(bpy.data.objects.new('l',l),ata); o.location=yer; o.rotation_euler=(Vector(hed)-Vector(yer)).to_track_quat('-Z','Y').to_euler(); return o
isik('SUN',(-60,20,45),(0,0,0),1.35,(.50,.68,1),.03)
isik('SPOT',(0,.40,3.58),(0,-30,.6),5200,(1,.80,.52),.10,L,spot_size=math.radians(46),spot_blend=.8)
isik('AREA',(-2.8,-2.6,3.4),(0,.5,2.2),150,(1,.80,.58),1.6,L); isik('AREA',(-3.4,3.2,3.2),(0,3.6,2),130,(1,.76,.52),2.4,L)
isik('POINT',(0,-1.3,.75),(0,0,0),28,(1,.62,.3),.2,L); isik('POINT',(0,7.3,3.0),(0,0,0),60,(1,.55,.22),.3,L)
isik('POINT',(fx,fy-.05,zemin(fx,fy)+2.35),(0,0,0),95,(1,.62,.28),.12)
# --- kar taneleri ---
random.seed(33); TM=mal('tane',(.9,.93,1),.8,0,.10,(.6,.75,1))
for hz,wx in((1.5,.5),(2.1,.8),(1.8,.2)):
    V=[];F=[]
    for k in range(1500):
        y=1.6+29*random.random()**1.3; x=random.uniform(-.5,.5)*(6+y*.9)*(1 if YON=='dik' else 2.2); z=random.uniform(-1,28); r=random.uniform(.004,.010)*(1+.03*y); n0=len(V); V+=[(x+a*r,y+b*r,z+c*r) for a,b,c in((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1))]; F+=[(n0+a,n0+b,n0+c) for a,b,c in((0,2,4),(2,1,4),(1,3,4),(3,0,4),(2,0,5),(1,2,5),(3,1,5),(0,3,5))]
    o=obj('tane',V,F,TM); o.visible_shadow=False; o.keyframe_insert('location',frame=0); o.location=(wx*SON/FPS,0,-hz*SON/FPS); o.keyframe_insert('location',frame=SON); dogrusal(o)
# --- buhar: büyüyen hacim topları ---
B=bpy.data.materials.new('buhar'); B.use_nodes=True; nt=B.node_tree; nt.nodes.clear(); N=nt.nodes.new; Li=nt.links.new; tc=N('ShaderNodeTexCoord'); ln=N('ShaderNodeVectorMath'); ln.operation='LENGTH'; Li(tc.outputs['Object'],ln.inputs[0]); oi=N('ShaderNodeObjectInfo'); cmb=N('ShaderNodeCombineXYZ'); rk=mat('MULTIPLY',oi.outputs['Random'],40.); [Li(rk,cmb.inputs[k]) for k in range(3)]; va=N('ShaderNodeVectorMath'); va.operation='ADD'; Li(tc.outputs['Object'],va.inputs[0]); Li(cmb.outputs[0],va.inputs[1])
ns=N('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value=1.9; ns.inputs['Detail'].default_value=4; ns.inputs['Roughness'].default_value=.6; Li(va.outputs[0],ns.inputs['Vector']); at=N('ShaderNodeAttribute'); at.attribute_type='OBJECT'; at.attribute_name='yog'
dn=mat('MULTIPLY',mat('MAXIMUM',mat('SUBTRACT',mat('ADD',mat('MULTIPLY',ns.outputs['Fac'],1.7),.12),ln.outputs['Value']),0.),at.outputs['Fac']); vp=N('ShaderNodeVolumePrincipled'); vp.inputs['Color'].default_value=(.92,.94,.98,1); vp.inputs['Anisotropy'].default_value=.35; Li(dn,vp.inputs['Density']); ou=N('ShaderNodeOutputMaterial'); Li(vp.outputs[0],ou.inputs['Volume'])
bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=2,radius=1); BM=bpy.data.meshes.new('b'); bm.to_mesh(BM); bm.free(); BM.materials.append(B)
PUF=[]; random.seed(6); tt=-1.6
while tt<SON/FPS:
    s=konum(max(0,tt))+max(0,-tt)*38; p,a=yol(s+BY); hz=abs(konum(max(0,tt))-konum(max(0,tt)+.05))/.05; PUF.append((tt,p+Vector((0,0,4.25)),Vector((random.uniform(-.25,.25)+.35,random.uniform(-.2,.3)+.4,1.0)),random.uniform(.85,1.2),1)); tt+=.085 if hz>6 else .14
for sd in(-1,1):
    tt=2.6
    while tt<6.5: p,a=yol(konum(tt)+1.2); e=Vector((math.cos(a),math.sin(a),0)); PUF.append((tt,p+e*sd*1.5+Vector((0,0,.55)),Vector((sd*1.5,-.2,.25)),random.uniform(.5,.8),0)); tt+=.22
PO=[]
for k in range(len(PUF)): o=ekle(bpy.data.objects.new('puf%03d'%k,BM)); o['yog']=0.0; PO.append(o)
def pufler(f):
    for (t0,p,v,b,ba),o in zip(PUF,PO):
        y=f/FPS-t0; om=3.2 if ba else 1.5; o.hide_render=not 0<=y<om
        if o.hide_render: continue
        if ba: g=(.26+1.15*y**.62)*b; h=2.5*(1-math.exp(-y*1.3)); o.location=p+Vector((v.x*y*.9,v.y*y*.9,h*v.z+g*.35)); yg=7.5*(1-y/om)**1.5/(.35+g)
        else: g=(.14+.85*y**.6)*b; o.location=p+v*(1-math.exp(-y*1.8)); yg=3.0*(1-y/om)**1.6/(.35+g)
        o.scale=(g,g,g); o['yog']=float(yg)
# --- kamera ---
c=bpy.data.cameras.new('c'); c.clip_end=2000; c.sensor_fit='VERTICAL'; kam=ekle(bpy.data.objects.new('kam',c)); sc.camera=kam; kam.rotation_mode='QUATERNION'; c.angle=math.radians(58 if YON=='dik' else 40)
for f in range(0,SON+1):
    q=min(1,f/FPS/5.2); e=q*q*(3-2*q); s_=.010*math.exp(-((f/FPS-4.2)/1.0)**2)
    if YON=='dik': y=Vector((-3.3+.2*e,-.6+.9*e,2.25-.05*e)); h=Vector((-4.2+3.75*e,16,4.5+.65*e))
    else: y=Vector((-2.2+.4*e,-.8+.8*e,1.9-.1*e)); h=Vector((-2.4+3.2*e,16,3.3+.35*e))
    y+=Vector((math.sin(f*2.1)*s_,0,math.sin(f*2.9+1)*s_)); kam.location=y; kam.rotation_quaternion=(h-y).to_track_quat('-Z','Y'); kam.keyframe_insert('location',frame=f); kam.keyframe_insert('rotation_quaternion',frame=f)
dogrusal(kam)
es=FAR.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
for f,v in((0,70),(95,60),(150,14),(240,12)): es.default_value=v; es.keyframe_insert('default_value',frame=f)
# --- çizim ---
sc.render.engine='CYCLES'; p=bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type='OPTIX'; p.get_devices()
for d in p.devices: d.use=d.type=='OPTIX'
cy=sc.cycles; cy.device='GPU'; cy.samples=ORN; cy.use_adaptive_sampling=True; cy.adaptive_threshold=.03; cy.use_denoising=True; cy.denoiser='OPENIMAGEDENOISE'; cy.denoising_use_gpu=True; cy.sample_clamp_indirect=4; cy.max_bounces=5; cy.diffuse_bounces=2; cy.glossy_bounces=2; cy.volume_bounces=3; cy.transparent_max_bounces=12; cy.volume_step_rate=2.5; cy.volume_max_steps=96; cy.use_light_tree=True
sc.render.use_persistent_data=True; sc.render.use_motion_blur=True; sc.render.motion_blur_shutter=.45
sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=.45
sc.render.resolution_x,sc.render.resolution_y=(1080,2340) if YON=='dik' else (1920,1080); sc.render.resolution_percentage=OLC; sc.render.image_settings.file_format='PNG'; sc.render.image_settings.compression=30
vl=sc.view_layers[0]; vl.use_pass_mist=True; ms=w.mist_settings; ms.start=14; ms.depth=330; ms.falloff='QUADRATIC'; sc.use_nodes=True; nt=sc.node_tree; nt.nodes.clear(); N=nt.nodes.new; Li=nt.links.new; rl=N('CompositorNodeRLayers'); mx=N('CompositorNodeMixRGB')
def cm_(op,a,b):
    q=N('CompositorNodeMath'); q.operation=op; Li(a,q.inputs[0])
    if isinstance(b,float): q.inputs[1].default_value=b
    else: Li(b,q.inputs[1])
    return q.outputs[0]
mi=rl.outputs['Mist']; mx.inputs[0].default_value=0; Li(rl.outputs['Image'],mx.inputs[1])
gl=N('CompositorNodeGlare'); gl.glare_type='BLOOM'; gl.quality='HIGH'
for k,v in(('Threshold',1.1),('Strength',.55),('Size',.62),('Maximum',30.0)):
    if k in gl.inputs: gl.inputs[k].default_value=v
Li(mx.outputs[0],gl.inputs['Image']); cm=N('CompositorNodeComposite'); Li(gl.outputs['Image'],cm.inputs[0])
import time
if '-' in KA: a_,b_=[int(x) for x in KA.split('-')]; KL=range(a_,b_+1)
else: KL=[int(x) for x in KA.split(',')]
for f in KL:
    yol_=K+'acilis/%s/%s_%04d.png'%('f' if '-' in KA else 'dene',YON,f)
    if '-' in KA and os.path.exists(yol_): continue
    t0=time.time(); sc.frame_set(f); pufler(f); sc.render.filepath=yol_; bpy.ops.render.render(write_still=True); print('KARE',f,round(time.time()-t0,1),flush=True)
