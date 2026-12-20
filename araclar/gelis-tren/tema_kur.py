from PIL import Image
A='C:/Users/Emre/Desktop/SahDustu/app/src/main/assets/'
Image.open('tren/set/yilbasi_kart.jpg').crop((152,0,1200,786)).resize((960,720),Image.LANCZOS).save(A+'tema/ekspres.webp',quality=86,method=6)
def oku(f): return open(A+f,encoding='utf8',newline='').read()
def yaz(f,s): open(A+f,'w',encoding='utf8',newline='').write(s)
def r(s,a,b):
    assert s.count(a)==1,(s.count(a),a[:90]); return s.replace(a,b)
s=oku('index.html')
s=r(s,"t=(r==='yesil')?'klasik':r; }\n  if(t!=='klasik')","t=(r==='yesil'||r==='yilbasi')?'klasik':r; }\n  if(t!=='klasik')")
s=r(s,"async function ayarOnizle(tur){","async function ayarOnizle(tur, sec){")
s=r(s,"    if(tur==='gelis'){\n      Motor.reset();","""    if(tur==='gelis'){
      /* sec: menüdeki Yılbaşı Ekspresi kartı mekânı, tahtayı ve taşları geçici seçer; bitince eskisine döner */
      if(sec){
        const e={a:aktifArena,o:aktifOrdu,m:mekanId()};
        _onzGeri.push(()=>{ aktifArena=e.a; aktifOrdu=e.o; try{ arenaKur(e.a); }catch(x){} if(mekanTercih()!==sec.mekan) mekanDegistir(e.m); });
        mekanDegistir(sec.mekan); aktifArena=ARENALAR.find(a=>a.id===sec.arena)||e.a; aktifOrdu=ORDULAR.find(o=>o.id===sec.ordu)||e.o;
        try{ arenaKur(aktifArena); }catch(x){}
      }
      Motor.reset();""")
yaz('index.html',s)
m=oku('modern.js')
m=r(m,"  {id:'safran',   ad:'Safran', ","  {id:'yilbasi',  ad:'Yılbaşı',      z:'#0d1b33', v:'#c8323a'},\n  {id:'safran',   ad:'Safran', ")
m=r(m,"t=(r==='yesil')?'klasik':r;","t=(r==='yesil'||r==='yilbasi')?'klasik':r;")
m=r(m,"r.id==='yesil'?'#262421':r.z","r.id==='yesil'?'#262421':r.id==='yilbasi'?'#060b17':r.z")
m=r(m,"""  h+='<div class="mdKaydir">'+
    '<div class="mdHero mdHeroB">""","""  h+='<div class="mdKaydir">'+
    (mrenk()==='yilbasi'?'<div class="mdHero mdHeroY"><div class="mdHeroUst"><b>'+kac(c('Yılbaşı Ekspresi'))+'</b><small>'+kac(c('Süslü vagon, ışıklı çam, yağan kar'))+'</small></div>'+
      '<button type="button" class="mdBtn" data-git="ekspres">'+kac(c('Önizle'))+'</button></div>':'')+
    '<div class="mdHero mdHeroB">""")
m=r(m,"    case 'kutuphane': if(","    case 'ekspres': if(window.ayarOnizle) window.ayarOnizle('gelis',{mekan:'yilbasi',arena:'gulmasa',ordu:'yilbasi'}); break;\n    case 'kutuphane': if(")
yaz('modern.js',m)
k=oku('modern.css')
EK="#menu,#girisEkran,#kurulumEkran,#istEkran,#arkadasEkran,#cevrimiciEkran,#lisansEkran,#liderEkran,#ogrenEkran,#kutupEkran,#panoEkran,#gizlilikEkran,#izListe,#bulmacaZorluk,#secimSayfa,#onizlemeEkran,#tasAyarPanel,#mod3B,#duzOniz,#adDegModal,#cikisPop,.modKutu"
Y='html[data-tasarim="modern"][data-mrenk="yilbasi"]'
css='''

/* =====================================================================
   YILBAŞI TEMASI (20 Aralık 2026) — karlı gece, ışıklı çam çelengi, yağan kar.
   Görseller: tema/ (kendi çizimlerimiz; araclar/gelis-tren). Yalnız transform/opacity oynar.
   ===================================================================== */
%Y%{ --mb:#0a1428; --mb2:#1a3157; --mk:rgba(22,39,70,.86); --mk2:rgba(34,56,96,.94); --my:#f8f1e2; --ms:#afbdd6;
  --ma:#c2303a; --ma2:#741820; --mat:#fff6e6; --mc:rgba(232,200,130,.20); --mbar:#081022; --mgol:rgba(2,6,16,.45); --yal:#e9c57c; }
%Y% :is(%EK%){
  --g0:#f5dca6; --g0b:#f0d293; --g0c:#faebc8; --g1:#e9c57c; --g2:#cfa455; --g2b:#dbb467; --g3:#ad8238; --g4:#7d5c22; --g1r:233,197,124; --g2r:207,164,85; --g3r:173,130,56;
  --n0:#060b17; --n1:#0a1428; --n2:#101f3b; --n3:#172b4f; --n4:#233c69; --n0r:6,11,23; --n1r:10,20,40; --n2r:16,31,59; --n3r:23,43,79; --n4r:35,60,105;
}
/* Zemin: karlı gece; diğer ekranlarda yazı okunsun diye biraz perdeli */
%Y% #menu{background:#0a1428 url(tema/gece.webp) center bottom/cover no-repeat!important}
%Y% :is(#kurulumEkran,#istEkran,#arkadasEkran,#cevrimiciEkran,#liderEkran,#ogrenEkran,#kutupEkran,#panoEkran,#lisansEkran,#gizlilikEkran){
  background:linear-gradient(180deg,rgba(8,16,33,.60),rgba(10,20,40,.80)),#0a1428 url(tema/gece.webp) center bottom/cover no-repeat fixed!important}
/* Yağan kar: iki derinlik; döşeme tam bir boy kayar, ek yeri görünmez */
%Y% #mdKabuk::before,%Y% #mdKabuk::after{content:'';position:absolute;left:0;right:0;top:-512px;bottom:0;pointer-events:none;will-change:transform}
%Y% #mdKabuk{overflow:hidden}
%Y% #mdKabuk::before{background:url(tema/kar0.webp) 0 0/512px 512px;opacity:.55;animation:yilKar 34s linear infinite}
%Y% #mdKabuk::after{background:url(tema/kar1.webp) 0 0/512px 512px;opacity:.60;z-index:3;animation:yilKar 17s linear infinite}
@keyframes yilKar{to{transform:translate3d(0,512px,0)}}
%Y% #mdKabuk>*{position:relative;z-index:1}
/* Çelenk: sayfanın tepesinde, içerikle birlikte kayar; ampuller iki sırayla nefes alır */
%Y% #mdKabuk .mdIc{padding-top:calc(env(safe-area-inset-top,0px) + 84px)}
%Y% #mdKabuk .mdIc::before,%Y% #mdKabuk .mdIc::after,%Y% #mdKabuk .mdIc>:first-child::before{content:'';position:absolute;left:0;right:0;top:env(safe-area-inset-top,0px);height:94px;pointer-events:none;background:url(tema/celenk.webp) center top/806px 94px repeat-x}
%Y% #mdKabuk .mdIc::before{filter:drop-shadow(0 7px 7px rgba(0,0,0,.45))}
%Y% #mdKabuk .mdIc::after{background-image:url(tema/isik0.webp);animation:yilIsik 4.2s ease-in-out infinite}
%Y% #mdKabuk .mdIc>:first-child::before{background-image:url(tema/isik1.webp);animation:yilIsik 4.2s ease-in-out -2.1s infinite}
@keyframes yilIsik{0%,100%{opacity:1}50%{opacity:.28}}
/* Kartlar: gece mavisi cam, ince altın çizgi */
%Y% #mdKabuk :is(.mdHero,.mdSatirK,.mdKutu,.mdSecenek,.mdGecmisK,.mdAv){box-shadow:0 3px 0 var(--mgol),inset 0 0 0 1px var(--mc)}
%Y% #mdKabuk .mdHeroB{background:linear-gradient(160deg,rgba(44,72,122,.95) 0%,rgba(20,36,66,.92) 70%)}
%Y% #mdKabuk .mdHeroY{background:linear-gradient(180deg,rgba(6,12,26,.82) 0%,rgba(6,12,26,.30) 34%,rgba(6,12,26,0) 52%,rgba(6,12,26,.55) 100%),url(tema/ekspres.webp) center/cover;min-height:270px}
%Y% #mdKabuk .mdHeroY .mdHeroUst{text-shadow:0 1px 8px rgba(0,0,0,.7)}
%Y% #mdKabuk .mdHeroY .mdHeroUst small{color:#f3e3c0}
%Y% #mdKabuk :is(.mdBtn,.mdMiniBtn){box-shadow:0 4px 0 var(--ma2),inset 0 0 0 1px rgba(245,214,150,.42)}
%Y% #mdKabuk .mdOynaBtn{background:linear-gradient(180deg,#d0404a,#b02630);box-shadow:0 5px 0 var(--ma2),inset 0 0 0 1.5px rgba(245,214,150,.6)}
%Y% #mdKabuk .mdOynaAlt{background:linear-gradient(180deg,transparent,rgba(13,25,48,.82) 34%)}
%Y% #mdKabuk .mdSekme.secili{color:var(--yal)}
%Y% #mdKabuk .mdBolum b{color:#fbf0d8}
@media (prefers-reduced-motion:reduce){ %Y% #mdKabuk::before,%Y% #mdKabuk::after,%Y% #mdKabuk .mdIc::after,%Y% #mdKabuk .mdIc>:first-child::before{animation:none} }
'''.replace('%EK%',EK).replace('%Y%',Y)
yaz('modern.css',k.rstrip('\n')+css)
