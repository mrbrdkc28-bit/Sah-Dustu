/* TRENİN DIŞI (20 Aralık 2026): kar, ray, travers, telgraf direkleri, çamlar ve uzakta gün doğumunda dağlar. Dışarısı pişmez;
   'yol' (metre) arttıkça hepsi trenin ardında geriye akar. Telefon için tek parça geometriler, hareket köşe gölgelendiricisinde. */
function trenDis(Y, D){
  const G=new THREE.Group(), yol={value:0}, zaman={value:0}, ZG=-1.15, rnd=_gelisRnd(77), buyuk=new THREE.Sphere(new THREE.Vector3(),1e5), UZ=.62;
  const pay=m=>{ m.userData={paylasilanDoku:true}; m.fog=false; return m; };
  const ekle=(g,m,sira)=>{ g.boundingSphere=buyuk; const o=new THREE.Mesh(g,m); o.userData.paylasilanGeo=true; o.renderOrder=sira||0; G.add(o); return o; };
  const geo=(P,N,U,I)=>{ const g=new THREE.BufferGeometry(); g.setAttribute('position',new THREE.Float32BufferAttribute(P,3)); if(N) g.setAttribute('normal',new THREE.Float32BufferAttribute(N,3)); if(U) g.setAttribute('uv',new THREE.Float32BufferAttribute(U,2)); if(I) g.setIndex(I); return g; };
  /* ortak yama: köşe hareketi + uzakta mavi sise karışma */
  const yama=(m,ad,bas,hareket,sis)=>{ m.customProgramCacheKey=()=>'tren'+ad; m.onBeforeCompile=sh=>{ sh.uniforms.yol=yol; sh.uniforms.zaman=zaman;
      sh.vertexShader=sh.vertexShader.replace('#include <common>','#include <common>\nuniform float yol, zaman; varying float vUz;\n'+bas).replace('#include <project_vertex>',hareket+'\nvUz=-mvPosition.z*'+(1/GELIS_OLCEK).toFixed(5)+';');
      sh.fragmentShader=sh.fragmentShader.replace('#include <common>','#include <common>\nvarying float vUz;').replace('#include <map_fragment>','#include <map_fragment>\n'+sis); }; return m; };
  const DUZ='vec4 mvPosition=modelViewMatrix*vec4(transformed,1.0); gl_Position=projectionMatrix*mvPosition;';
  const SIS=(a,b,k)=>`diffuseColor.rgb=mix(diffuseColor.rgb, vec3(.50,.62,.80), smoothstep(${a.toFixed(1)},${b.toFixed(1)},vUz)*${k.toFixed(2)});`;
  /* dağlar: silindirin içine fotoğraf; ikinci yarısı aynalı kopya */
  { const R=390, P=[], U=[], I=[], FG=40, alt=1.45+R*Math.tan(-4.2*Math.PI/180), h=R*FG*Math.PI/180*(1475/2048), n=110;
    for(let i=0;i<=n;i++){ const d=-110+i*2, a=d*Math.PI/180, u=(d+31+FG/2)/(2*FG); for(const t of [0,1]){ P.push(R*Math.sin(a),alt+h*t,-R*Math.cos(a)); U.push(u,1-t); } if(i<n){ const q=i*2; I.push(q,q+2,q+3,q,q+3,q+1); } }
    ekle(geo(P,null,U,I), pay(new THREE.MeshBasicMaterial({map:D.dag_d,color:new THREE.Color(1.25,1.25,1.25),side:THREE.DoubleSide})),-3); }
  /* kar: ortada hat, iki yanda hafif yığın */
  { const X=[-200,-9,-5,-2.6,-1.7,1.7,2.6,5,9,200], Hk=[0,0,.35,.22,.02,.02,.22,.35,0,0], P=[], U=[], I=[]; const Z=[60,20,0,-20,-60,-140,-388];
    for(const z of Z) X.forEach((x,i)=>{ P.push(x,ZG+Hk[i],z); U.push(x/7,z/7); }); const w=X.length; for(let j=0;j<Z.length-1;j++) for(let i=0;i<w-1;i++){ const q=j*w+i; I.push(q,q+1,q+w+1,q,q+w+1,q+w); }
    ekle(geo(P,null,U,I), yama(pay(new THREE.MeshBasicMaterial({map:D.kar_d,color:new THREE.Color(1.12,1.12,1.12),side:THREE.DoubleSide})),'Kar','','vUv.y+=mod(yol,700.0)/7.0;\n'+DUZ,SIS(20,360,.55)),-2); }
  const kutu=(P,C,I,x0,x1,y0,y1,z0,z1,ust,yan)=>{ const q=P.length/3; for(const [a,b,c] of [[x0,y1,z0],[x1,y1,z0],[x1,y1,z1],[x0,y1,z1],[x0,y0,z0],[x1,y0,z0],[x1,y0,z1],[x0,y0,z1]]) P.push(a,b,c); for(let i=0;i<8;i++) C.push(...(i<4?ust:yan));
    for(const [a,b,c,d] of [[0,1,2,3],[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7]]) I.push(q+a,q+b,q+c,q+a,q+c,q+d); };
  const renkli=(P,C,I)=>{ const g=geo(P,null,null,I); g.setAttribute('color',new THREE.Float32BufferAttribute(C,3)); return g; };
  { const P=[],C=[],I=[]; for(const s of [-1,1]) kutu(P,C,I,s*.72-.035,s*.72+.035,ZG+.05,ZG+.17,-385,-3.1,[.34,.38,.46],[.05,.05,.06]);   // raylar yerinde durur
    ekle(renkli(P,C,I), yama(pay(new THREE.MeshBasicMaterial({vertexColors:true,side:THREE.DoubleSide})),'Ray','',DUZ,SIS(30,200,.8)),-1); }
  { const P=[],C=[],I=[]; for(let i=0;i<200;i++){ const z=-2.4-i*UZ; kutu(P,C,I,-1.25,1.25,ZG-.02,ZG+.06,z-.24,z,[.085,.065,.058],[.03,.022,.02]); }
    ekle(renkli(P,C,I), yama(pay(new THREE.MeshBasicMaterial({vertexColors:true,side:THREE.DoubleSide})),'Trv','','transformed.z-=mod(yol,'+UZ+');\n'+DUZ,SIS(18,100,.95)),-1); }
  { const P=[],C=[],I=[],K=[.045,.036,.034]; for(let k=-2;k<9;k++){ const z=-4-k*34, x=-4.6; kutu(P,C,I,x-.09,x+.09,ZG,ZG+6.6,z-.09,z+.09,K,K); kutu(P,C,I,x-.8,x+.8,ZG+5.9,ZG+6.05,z-.05,z+.05,[.5,.56,.66],K);
      for(const dx of [-.7,.7]) for(let j=0;j<8;j++){ const a=j/8,b=(j+1)/8, y=t=>ZG+6.08-3.2*t*(1-t), q=P.length/3; P.push(x+dx,y(a),z-34*a, x+dx,y(a)+.018,z-34*a, x+dx,y(b)+.018,z-34*b, x+dx,y(b),z-34*b); for(let m=0;m<4;m++) C.push(...K); I.push(q,q+1,q+2,q,q+2,q+3); } }
    ekle(renkli(P,C,I), yama(pay(new THREE.MeshBasicMaterial({vertexColors:true,side:THREE.DoubleSide})),'Dir','','transformed.z-=mod(yol,34.0);\n'+DUZ,SIS(40,260,.75)),-1); }
  /* çamlar: kameraya dönen kartlar; tek dokuda üç ağaç. Öndekiler seyrek ki dağlar görünsün */
  { const EN=Y.agacEn, P=[],U=[],K=[],I=[], L=320, N=900;
    for(let i=0;i<N;i++){ const s=rnd()<.5?-1:1, t=rnd(), x=s*(t<.05?9+rnd()*9:t<.22?20+rnd()*26:46+rnd()*70), h=(4.5+rnd()*4.5)*(Math.abs(x)<19?.85:1), j=Math.floor(rnd()*3), w=h*EN[j], z=20-rnd()*L, ay=rnd()<.5?1:-1, q=P.length/3;
      for(const [a,b] of [[-.5,0],[.5,0],[.5,1],[-.5,1]]){ P.push(x,ZG-.12,z); K.push(a*w,b*h); U.push((j+.5+a*ay*.985)/3,1-b*.99-.005); } I.push(q,q+1,q+2,q,q+2,q+3); }
    const g=geo(P,null,U,I); g.setAttribute('kose',new THREE.Float32BufferAttribute(K,2));
    ekle(g, yama(pay(new THREE.MeshBasicMaterial({map:D.agac_d,color:new THREE.Color(1.15,1.15,1.15),alphaTest:.42,side:THREE.DoubleSide})),'Agc','attribute vec2 kose;',
      `transformed.z=20.0-mod(20.0-position.z+yol,${L}.0); float buy=smoothstep(-300.0,-255.0,transformed.z); vec4 mvPosition=modelViewMatrix*vec4(transformed,1.0); vec3 yuk=(modelViewMatrix*vec4(0.0,1.0,0.0,0.0)).xyz; float olc=length(yuk); vec3 sag=normalize(cross(yuk,-mvPosition.xyz));
       mvPosition.xyz+=sag*kose.x*olc*buy+yuk*kose.y*buy; gl_Position=projectionMatrix*mvPosition;`, SIS(35,300,.62)),0); }
  /* yağan kar: yalnız dışarıda */
  { const P=[], n=Y.sus?1500:420, B=[]; for(let i=0;i<n;i++){ const s=rnd()<.5?-1:1; P.push(s*(rnd()*rnd()*16),rnd()*8,rnd()*60); B.push(.5+rnd()*.9); }
    const g=geo(P); g.setAttribute('buy',new THREE.Float32BufferAttribute(B,1)); g.boundingSphere=buyuk;
    const m=new THREE.ShaderMaterial({transparent:true,depthWrite:false,uniforms:{yol,zaman,boy:{value:innerHeight*Math.min(2,devicePixelRatio)}},
      vertexShader:`uniform float yol,zaman,boy; attribute float buy; varying float o; void main(){ vec3 p=position; p.z=12.0-mod(position.z+yol*1.15,60.0); p.y=7.0-mod(8.0-position.y+zaman*(.75+buy*.45),8.4); p.x+=sin(zaman*(.6+buy)+position.z*3.0)*.22;
        float ic=step(abs(p.x),2.35)*step(-3.5,p.z); vec4 q=modelViewMatrix*vec4(p,1.0); float d=-q.z*${(1/GELIS_OLCEK).toFixed(5)}; o=(1.0-ic)*smoothstep(58.0,30.0,d)*.85; gl_Position=projectionMatrix*q; gl_PointSize=ic>.5?0.0:clamp(boy*.020*buy/max(d,.5),1.2,9.0); }`,
      fragmentShader:`varying float o; void main(){ float r=length(gl_PointCoord-.5); float a=smoothstep(.5,.12,r)*o; if(a<.02) discard; gl_FragColor=vec4(vec3(.95,.97,1.0),a); }`});
    m.userData={paylasilanDoku:true}; const o=new THREE.Points(g,m); o.userData.paylasilanGeo=true; o.renderOrder=3; G.add(o); }
  return {G,yol,zaman};
}
