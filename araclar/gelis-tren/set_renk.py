# iki setin renkleri; exec edilir. bpy, K_ hazır olmalı
lin=lambda h:tuple(((c/255)/12.92 if c/255<=.04045 else ((c/255+.055)/1.055)**2.4) for c in bytes.fromhex(h))
def sirli(ad,c,ao_,kaba,uzak=4.5,coat=.6,dal=.09):
    m=bpy.data.materials.new(ad); m.use_nodes=True; n=m.node_tree.nodes; l=m.node_tree.links; b=n['Principled BSDF']
    tc=n.new('ShaderNodeTexCoord'); ns=n.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value=dal; ns.inputs['Detail'].default_value=3; l.new(tc.outputs['Object'],ns.inputs['Vector'])
    cr=n.new('ShaderNodeMix'); cr.data_type='RGBA'; cr.inputs[6].default_value=(*[v*.90 for v in c],1); cr.inputs[7].default_value=(*[min(1,v*1.10) for v in c],1); l.new(ns.outputs['Fac'],cr.inputs['Factor'])
    ao=n.new('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value=uzak; ao.samples=16; pw=n.new('ShaderNodeMath'); pw.operation='POWER'; pw.inputs[1].default_value=1.8; l.new(ao.outputs['AO'],pw.inputs[0])
    mi=n.new('ShaderNodeMix'); mi.data_type='RGBA'; l.new(pw.outputs[0],mi.inputs['Factor']); mi.inputs[6].default_value=(*ao_,1); l.new(cr.outputs[2],mi.inputs[7]); l.new(mi.outputs[2],b.inputs['Base Color'])
    b.inputs['Roughness'].default_value=kaba; b.inputs['Coat Weight'].default_value=coat; b.inputs['Coat Roughness'].default_value=.06; return m
RENK={'ekspres':{
 'ana':(('F1E5CB','8A6E48',.20),('0E4433','03140E',.16)),'ikinci':(('CDB78E','7A6040',.2),('0C0F0E','020303',.16)),'kece':(('3A2A1C','1A120C',.95),)*2},
 'yilbasi':{
 'geyik':(('EDE3D2','8A7A68',.3),('6A3B1E','241006',.28)),'kaftan':(('A9C6DA','4E7088',.3),('A30F1B','2E0206',.22)),
 'ana':(('F1F1EC','8FA3B8',.18),('A30F1B','2E0206',.16)),'ikinci':(('B9CBD8','6F8597',.6),('6A4A2A','2A1A0C',.8)),'kece':(('2B4A5E','14222C',.95),('12301F','081810',.95)),
 'agac':(('BFD3DC','5F7C90',.4),('0F4A2B','03160C',.45)),'kar':(('F7FAFC','9DB4CC',.55),('F3F5F7','9AA9BC',.55)),'ten':(('E3AE8C','9C5A40',.5),)*2,'siyah':(('3C4C5A','1A222A',.35),('15120F','050404',.35)),
 'turuncu':(('E07A1E','8A3A08',.5),)*2,'alev':(('FFC65A','FF8A1E',.3),)*2,'seker':(('8FB4CC','456A84',.2),('C01523','4A040A',.18))}}
METAL={'ekspres':(('D4D6D8',.14),('D4D6D8',.14)),'yilbasi':(('D9DCE0',.17),('E6B25A',.20))}
def malzemeler(SET,yan,olcek=1.):
    """yan 0 beyaz, 1 siyah -> {yuva adı: malzeme}"""
    D={k:sirli('%s_%s_%d'%(SET[:3],k,yan),lin(v[yan][0]),lin(v[yan][1]),v[yan][2],4.5*olcek,.0 if k in('kar','kece','ten') else .6) for k,v in RENK[SET].items()}
    h,r=METAL[SET][yan]; m=bpy.data.materials.new('%s_metal_%d'%(SET[:3],yan)); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*lin(h),1); b.inputs['Metallic'].default_value=1; b.inputs['Roughness'].default_value=r; D['metal']=m
    if 'alev' in D: b=D['alev'].node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value=(1,.45,.10,1); b.inputs['Emission Strength'].default_value=1.6
    return D
def giydir(o,D):
    for i,m in enumerate(o.data.materials): o.data.materials[i]=D[m.name.split('.')[0]]
