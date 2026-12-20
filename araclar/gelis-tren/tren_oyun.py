import json
K=__import__('os').path.dirname(__import__('os').path.abspath(__file__)).replace('\\','/')+'/'; F='C:/Users/Emre/Desktop/SahDustu/app/src/main/assets/index.html'
s=open(F,encoding='utf8',newline='').read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
L=json.load(open(K+'tren/lamba.json')); av=[[round(x,3),round(z,3),round(-y,3)] for k,x,y,z,q in L]
r("const MEKANLAR={\n","""/* Üçüncü mekân (20 Aralık 2026): karlı dağlarda giden trenin arka salonu (kaynak: araclar/gelis-tren). Aynı oda iki kez listelenir:
   'tren' sade, 'yilbasi' süslü (çam, çelenk, hediyeler). Dağ fotoğrafı "Electric Peak at sunrise", Jacob W. Frank / NPS, kamu malı. */
const TREN_MLZ={
  maun:{d:'maun_d',r:.24}, abanoz:{d:'abanoz_d',r:.22,iki:1}, pano:{d:'pano_d',a:'pano_a'}, altpano:{d:'altpano_d',a:'altpano_a'}, kusak:{d:'kusak_d',a:'kusak_a'}, masaust:{d:'masaust_d',a:'masaust_a'},
  hali:{d:'hali_d',r:1}, kadife:{d:'kadife_d',r:.95}, lacivert:{d:'lacivert_d',r:.95,iki:1}, krem:{c:[.66,.54,.36],r:.6}, altin:{c:[.83,.56,.22],r:.24,m:1,iki:1}, porselen:{c:[.82,.80,.76],r:.14}, kahve:{c:[.035,.012,.004],r:.06},
  kalla:{c:[.86,.83,.74],r:.5,iki:1}, yesil:{c:[.05,.13,.04],r:.5}, sari:{c:[.85,.48,.04],r:.6}, binoculars:{d:'durbun_d',a:'durbun_a'},
  yildal:{d:'yildal_d',r:.75,iki:1,kes:.40}, yilkirmizi:{c:[.50,.010,.018],r:.18,iki:1}, yilaltin:{c:[.90,.60,.22],r:.18,m:1,iki:1}, yillaci:{c:[.02,.055,.20],r:.22,iki:1}, yilfildisi:{c:[.80,.74,.62],r:.4,iki:1}, yilgovde:{c:[.09,.045,.02],r:.9}
};
const TREN_ORTAK={ yol:'gelis/tren/', mlz:TREN_MLZ, alev:{mum:[],avize:"""+json.dumps(av,separators=(',',':'))+"""}, avizeBoy:.62, avizeOp:.20, ust:[1.85,3.12,3.7], alt:[-1.85,0,-2.95], sicak:[0,-50,0], isik:1.75, yansi:1.5, taban:.05,
  isiltilar:{buzlu:['buzlu_d',1.9],yilisik:[null,3.2,1.9,.75]}, dis:true, agacEn:[/*EN*/], kam:{dik:[.52,.065,60,62,9,6.4],yatay:[.58,.11,53,54,7,3]} };
"""+open(K+'tren_dis.js',encoding='utf8').read()+"const MEKANLAR={\n")
r("isiltilar:{bogaz:['bogaz_d',1.45],fener:['fener_d',2.6],revzen:['revzen_d',1.7]} }\n};","isiltilar:{bogaz:['bogaz_d',1.45],fener:['fener_d',2.6],revzen:['revzen_d',1.7]} },\n  tren:Object.assign({ad:'Ekspres Vagonu'},TREN_ORTAK), yilbasi:Object.assign({ad:'Yılbaşı Ekspresi',sus:true},TREN_ORTAK)\n};")
r("/* Tercih: 'sira' (her maçta öbürü), 'kutuphane', 'kosk'.","""/* Sırayla: her maçta sıradaki; aralık ve ocağın ilk yarısında trenin süslü hâli gelir */
function mekanSonraki(son){ const d=new Date(), a=d.getMonth(), L=[a===11||(a===0&&d.getDate()<=15)?'yilbasi':'tren','kosk','kutuphane']; return L[(L.indexOf(son==='tren'||son==='yilbasi'?L[0]:son)+1)%3]; }
/* Tercih: 'sira' ya da MEKANLAR'dan biri.""")
r("_mekan=t!=='sira'?t:(son==='kosk'?'kutuphane':'kosk');","_mekan=t!=='sira'?t:mekanSonraki(son);"); r("mekanDegistir(mekanId()==='kosk'?'kutuphane':'kosk'); },900)","mekanDegistir(mekanSonraki(mekanId())); },900)")
r("for(const k in Y.mlz) for(const h of 'dna')","if(Y.dis) ['dag_d','kar_d','agac_d'].forEach(k=>adlar.add(k));\n  for(const k in Y.mlz) if(Y.sus || k.indexOf('yil')!==0) for(const h of 'dna')")
r("for(const k in Y.isiltilar) adlar.add(Y.isiltilar[k][0]);","for(const k in Y.isiltilar) if(Y.isiltilar[k][0]) adlar.add(Y.isiltilar[k][0]);")
r("  let bas, bin, cev; isler.push(","  let bas, bin, cev; if(Y.sus) isler.push(al('yilisik.json','json').then(v=>{ D.ampul=v; }));\n  isler.push(")
r("_gelisMal.sira=Object.values(h.D);","_gelisMal.sira=Object.values(h.D).filter(t=>t.isTexture);")
r("for(const k in D) D[k].dispose(); return false;","for(const k in D) if(D[k].dispose) D[k].dispose(); return false;")
r("for(const k in H.D){ const t=H.D[k]; try{","for(const k in H.D){ const t=H.D[k]; if(t.isTexture) try{")
r("  for(const h of bas){\n","  for(const h of bas){\n    if(h.g==='Y' && !Y.sus) continue;\n")
r("const yama=(m,grup)=>{ m.defines","const yama=(m,grup)=>{ if(grup==='Y') grup='V'; m.defines")
r("pay(new THREE.MeshBasicMaterial({map:D[isl[0]],color:new THREE.Color(isl[1],isl[1],isl[1]),fog:false})","pay(new THREE.MeshBasicMaterial({map:isl[0]?D[isl[0]]:null,color:new THREE.Color(isl[1],isl[2]||isl[1],isl[3]||isl[1]),fog:false})")
r("envMap:env, side:a.iki?THREE.DoubleSide:THREE.FrontSide, fog:false })),h.g)); if(a.n)","envMap:env, alphaTest:a.kes||0, side:a.iki?THREE.DoubleSide:THREE.FrontSide, fog:false })),h.g)); if(a.n)")
r("hM=Y.alev.mum.length?nokta(Y.alev.mum,.17*GELIS_OLCEK,.85):{material:{}};","hM=Y.alev.mum.length?nokta(Y.alev.mum,.17*GELIS_OLCEK,.85):{material:{}}, hY=Y.sus?nokta(D.ampul,.085*GELIS_OLCEK,.75):null, AT=Y.ates||{p:[0,-50,0],b:[.01,.01],y:0};")
r("new THREE.PlaneGeometry(Y.ates.b[0],Y.ates.b[1])","new THREE.PlaneGeometry(AT.b[0],AT.b[1])")
r("ates.position.set(Y.ates.p[0],Y.ates.p[1],Y.ates.p[2]); ates.rotation.y=Y.ates.y;","ates.position.set(AT.p[0],AT.p[1],AT.p[2]); ates.rotation.y=AT.y; ates.visible=!!Y.ates;")
r("  return {kok,U,ates,hA,hM,korM,M,env};","  const dis=Y.dis?trenDis(Y,D):null; if(dis) kok.add(dis.G);\n  return {kok,U,ates,hA,hM,hY,dis,korM,M,env};")
r("function gelisDekorKur(a, yaw){","function odaUzak(v){ if(camera && camera.far!==v){ camera.far=v; camera.updateProjectionMatrix(); } }   // trenin dışı 390 m'ye uzanır\nfunction gelisDekorKur(a, yaw){")
r("if(a && a.kaide) G.add(gelisKaide());","if(a && a.kaide) G.add(gelisKaide()); odaUzak(R.dis?9000:200);")
r("R.hM.material.opacity=.78+.1*Math.sin(t*13)*Math.sin(t*5.3); };","R.hM.material.opacity=.78+.1*Math.sin(t*13)*Math.sin(t*5.3); if(R.hY) R.hY.material.opacity=.62+.16*Math.sin(t*2.1);\n    if(R.dis){ const g=R.disSon?Math.min(.1,Math.max(0,t-R.disSon)):0; R.disSon=t; R.dis.yol.value=(R.dis.yol.value+g*8)%71400; R.dis.zaman.value=(R.dis.zaman.value+g)%2000; } };")
r("scene.remove(dekor); dekor.clear(); isikGeri();","scene.remove(dekor); dekor.clear(); odaUzak(200); isikGeri();")
r("scene.remove(o.G); o.G.clear();","scene.remove(o.G); o.G.clear(); odaUzak(200);")
r("Object.assign(bas,{yaw:son.yaw+(dik?.55:.62), pitch:dik?.16:.22, uzak:dik?61:54, fov:dik?62:50, hy:dik?9:5, hz:dik?6.4:3}); };","const q=(MEKANLAR[mekanId()].kam||{dik:[.55,.16,61,62,9,6.4],yatay:[.62,.22,54,50,5,3]})[dik?'dik':'yatay']; Object.assign(bas,{yaw:son.yaw+q[0], pitch:q[1], uzak:q[2], fov:q[3], hy:q[4], hz:q[5]}); };")
r("#izleEkran .izOda.kosk{background-image:url(gelis/kosk/masa_ust.webp)}","#izleEkran .izOda.kosk{background-image:url(gelis/kosk/masa_ust.webp)}\n#izleEkran .izOda.tren,#izleEkran .izOda.yilbasi{background-image:url(gelis/tren/masa_ust.webp)}")
r("{id:'kosk',ad:'Boğaz Köşkü',alt:c('Gün","{id:'yilbasi',ad:'Yılbaşı Ekspresi',alt:c('Süslü vagon, ışıklı çam, yağan kar')},{id:'tren',ad:'Ekspres Vagonu',alt:c('Karlı dağlarda giden trenin salonu')},{id:'kosk',ad:'Boğaz Köşkü',alt:c('Gün")
r("c('Her maçta öbür mekân')","c('Her maçta başka mekân')")
# setler
r("  {id:'cizgigoz', ad:'Oynak Gözler'","""  /* 20 Aralık 2026: trenin takımı ve yılbaşı takımı, kendi modellerimiz (araclar/gelis-tren); at başları Poly Haven "horse_head" (CC0) */
  {id:'yilbasi', ad:'Yılbaşı', desc:'Noel Baba şah, süslü çam vezir, mum, ren geyiği ve karlı kale.',
    w:0xF1F1EC, b:0xA30F1B, glb:true, cila:.35, olcekAyar:{p:.88, r:.85, n:1.05, b:1.07, q:1.10, k:1.06}},
  {id:'ekspres', ad:'Ekspres', desc:'Art deco: fildişine karşı zümrüt yeşili, krom halkalar, gökdelen hatlar.',
    w:0xF1E5CB, b:0x0E4433, glb:true, cila:.45, olcekAyar:{p:.85, r:.85, n:.98, b:1.07, q:1.07, k:1.08}},
  {id:'cizgigoz', ad:'Oynak Gözler'""")
r("const A={bogazici:-Math.PI/2,","const A={ekspres:-Math.PI/2, yilbasi:-Math.PI/2, bogazici:-Math.PI/2,")
D=["en","ru","ar","fr","de","it","zh"]
C={"Her maçta başka mekân":["A different place each game","В каждой партии другое место","مكان مختلف في كل مباراة","Un autre lieu à chaque partie","In jeder Partie ein anderer Ort","Un luogo diverso a ogni partita","每局换一个场景"],
"Yılbaşı Ekspresi":["New Year Express","Новогодний экспресс","قطار رأس السنة","Express du Nouvel An","Neujahrsexpress","Espresso di Capodanno","新年快车"],
"Süslü vagon, ışıklı çam, yağan kar":["Decorated carriage, glowing tree, falling snow","Украшенный вагон, огни на ёлке, снегопад","عربة مزينة وشجرة مضيئة وثلج متساقط","Wagon décoré, sapin illuminé, neige qui tombe","Geschmückter Wagen, Lichterbaum, Schneefall","Carrozza addobbata, albero illuminato, neve che cade","装饰车厢、彩灯圣诞树与飘雪"],
"Ekspres Vagonu":["Express Carriage","Вагон экспресса","عربة القطار السريع","Voiture de l'Express","Express-Salonwagen","Carrozza dell'Espresso","快车车厢"],
"Karlı dağlarda giden trenin salonu":["Saloon of a train crossing snowy mountains","Салон поезда среди снежных гор","صالون قطار يعبر الجبال الثلجية","Salon d'un train à travers les montagnes enneigées","Salon eines Zuges durch verschneite Berge","Salotto di un treno tra i monti innevati","穿越雪山的列车沙龙"],
"Yılbaşı":["New Year","Новый год","رأس السنة","Nouvel An","Neujahr","Capodanno","新年"],
"Noel Baba şah, süslü çam vezir, mum, ren geyiği ve karlı kale.":["Santa king, decorated-tree queen, candles, reindeer and snowy rooks.","Король — Санта, ферзь — ёлка, свечи, олени и заснеженные ладьи.","الملك بابا نويل والوزير شجرة مزينة وشموع ورنّة وقلاع مكسوة بالثلج.","Roi Père Noël, dame sapin décoré, bougies, rennes et tours enneigées.","Weihnachtsmann-König, Christbaum-Dame, Kerzen, Rentiere und verschneite Türme.","Re Babbo Natale, donna albero addobbato, candele, renne e torri innevate.","圣诞老人国王、圣诞树王后、蜡烛、驯鹿与雪堡。"],
"Ekspres":["Express","Экспресс","إكسبرس","Express","Express","Espresso","快车"],
"Art deco: fildişine karşı zümrüt yeşili, krom halkalar, gökdelen hatlar.":["Art deco: ivory against emerald green, chrome rings, skyscraper lines.","Ар-деко: слоновая кость против изумруда, хромовые кольца, линии небоскрёбов.","آرت ديكو: عاجي مقابل زمردي وحلقات كروم وخطوط ناطحات السحاب.","Art déco : ivoire contre vert émeraude, anneaux chromés, lignes de gratte-ciel.","Art déco: Elfenbein gegen Smaragdgrün, Chromringe, Wolkenkratzer-Linien.","Art déco: avorio contro verde smeraldo, anelli cromati, linee da grattacielo.","装饰艺术风格：象牙白对祖母绿，镀铬环，摩天楼线条。"]}
i=s.index('  CEVM["Boğaz Köşkü"]='); s=s[:i]+''.join('  CEVM[%s]=Object.assign(%s,CEVM[%s]||{});\n'%(json.dumps(k,ensure_ascii=False),json.dumps(dict(zip(D,v)),ensure_ascii=False),json.dumps(k,ensure_ascii=False)) for k,v in C.items())+s[i:]
from PIL import Image
en=[round(Image.open(K+'tren/h/agac%d.png'%j).width/Image.open(K+'tren/h/agac%d.png'%j).height,3) for j in range(3)]; s=s.replace('/*EN*/',','.join(map(str,en)))
open(F,'w',encoding='utf8',newline='').write(s); print('tamam',en)
