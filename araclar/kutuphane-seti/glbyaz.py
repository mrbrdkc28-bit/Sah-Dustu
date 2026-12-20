import json,struct
import numpy as np
def yaz(o,f,resim):
    """Blender nesnesi -> tek düğümlü GLB (Y yukarı). resim: {malzeme adı: jpg yolu}"""
    me=o.data; me.calc_loop_triangles(); n=len(me.loop_triangles)
    tl=np.empty(n*3,np.int32); me.loop_triangles.foreach_get('loops',tl); tm=np.empty(n,np.int32); me.loop_triangles.foreach_get('material_index',tm)
    L=len(me.loops); lv=np.empty(L,np.int32); me.loops.foreach_get('vertex_index',lv); co=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',co); co=co.reshape(-1,3)[lv]
    no=np.empty(L*3,np.float32); me.corner_normals.foreach_get('vector',no); no=no.reshape(-1,3); uv=np.empty(L*2,np.float32); me.uv_layers['UV'].data.foreach_get('uv',uv); uv=uv.reshape(-1,2)
    ek=lambda a:np.stack([a[:,0],a[:,2],-a[:,1]],1)
    co=ek(co)*.001; no=ek(no); uv=np.stack([uv[:,0],1-uv[:,1]],1)
    B=b''; bv=[]; ac=[]; mt=[]; pr=[]; im=[]; tx=[]
    def ekle(d,ct,ty,cnt,tgt=None,mm=None):
        nonlocal B
        B+=b'\0'*(-len(B)%4); bv.append({'buffer':0,'byteOffset':len(B),'byteLength':len(d),**({'target':tgt} if tgt else {})}); B+=d
        if ct: ac.append({'bufferView':len(bv)-1,'componentType':ct,'count':cnt,'type':ty,**(mm or {})}); return len(ac)-1
        return len(bv)-1
    for i,m in enumerate(me.materials):
        ix=tl.reshape(-1,3)[tm==i].ravel()
        if not len(ix): continue
        res=resim.get(m.name); V=np.concatenate([co[ix],no[ix]]+([uv[ix]] if res else []),1); V=np.round(V,6).astype(np.float32)
        u,inv=np.unique(V,axis=0,return_inverse=True); inv=inv.ravel(); P=u[:,:3]; at={}
        at['POSITION']=ekle(P.tobytes(),5126,'VEC3',len(u),34962,{'min':P.min(0).tolist(),'max':P.max(0).tolist()}); at['NORMAL']=ekle(u[:,3:6].tobytes(),5126,'VEC3',len(u),34962)
        if res: at['TEXCOORD_0']=ekle(u[:,6:8].tobytes(),5126,'VEC2',len(u),34962)
        big=len(u)>65535; id=ekle(inv.astype(np.uint32 if big else np.uint16).tobytes(),5125 if big else 5123,'SCALAR',len(inv),34963)
        b=m.node_tree.nodes['Principled BSDF']; p={'metallicFactor':b.inputs['Metallic'].default_value,'roughnessFactor':b.inputs['Roughness'].default_value}
        if res: im.append({'bufferView':ekle(open(res,'rb').read(),None,None,0),'mimeType':'image/webp'}); tx.append({'source':len(im)-1}); p['baseColorTexture']={'index':len(tx)-1}
        else: p['baseColorFactor']=list(b.inputs['Base Color'].default_value)
        mt.append({'name':m.name,'pbrMetallicRoughness':p}); pr.append({'attributes':at,'indices':id,'material':len(mt)-1})
    B+=b'\0'*(-len(B)%4)
    j={'asset':{'version':'2.0','generator':'chess64 kutuphane-seti'},'scene':0,'scenes':[{'nodes':[0]}],'nodes':[{'mesh':0,'name':o.name}],'meshes':[{'primitives':pr}],'materials':mt,'accessors':ac,'bufferViews':bv,'buffers':[{'byteLength':len(B)}],'images':im,'textures':tx}
    J=json.dumps(j,separators=(',',':')).encode(); J+=b' '*(-len(J)%4)
    open(f,'wb').write(struct.pack('<4sII',b'glTF',2,28+len(J)+len(B))+struct.pack('<I4s',len(J),b'JSON')+J+struct.pack('<I4s',len(B),b'BIN\0')+B)
