/* =====================================================================
   MODERN TASARIM (15 Aralık 2026, sahibin isteği)
   Ayarlar › Menü tasarımı › "Modern": oyun tahtası dışındaki tüm yapı, büyük satranç
   uygulamalarındaki gibi koyu zemin + yeşil ana düğme + alt sekme çubuğu + liste menüler.
   Klasik tasarıma dokunmaz: her şey html[data-tasarim="modern"] altında.
   Renk: varsayılan "Yeşil"; Tema'dan diğer temaların renkleri seçilebilir (data-mrenk).
   Mevcut düğmeler (kartlar, dil/tema/ayar/pano) gizli kalır ve vekil olarak tıklanır;
   böylece giriş, sayaç, devam eden oyun gibi tüm eski mantık aynen çalışır.
   ===================================================================== */
(function(){
'use strict';
const H=document.documentElement;
const c=t=>(typeof metniCevir==='function')?metniCevir(t):t;
const $=id=>document.getElementById(id);
const kac=s=>String(s==null?'':s).replace(/[&<>"']/g,ch=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[ch]));
const oku=(k,v)=>{ try{ return localStorage.getItem(k)||v; }catch(e){ return v; } };
const yaz=(k,v)=>{ try{ localStorage.setItem(k,v); }catch(e){} };

/* ---------- Renk paletleri ---------- */
const RENKLER=[
  {id:'yilbasi',  ad:'Yılbaşı',      z:'#0d1b33', v:'#c8323a'},
  {id:'yesil',    ad:'Yeşil',        z:'#312e2b', v:'#81b64c'},
  {id:'safran',   ad:'Safran',       z:'#f4d77a', v:'#16140e'},
  {id:'fildisi',  ad:'Fildişi',      z:'#efe8dc', v:'#1d2130'},
  {id:'gece',     ad:'Gece Altını',  z:'#0c0f19', v:'#E8B64C'},
  {id:'obsidyen', ad:'Obsidyen',     z:'#050506', v:'#cdbf98'},
  {id:'zumrut',   ad:'Zümrüt Kulüp', z:'#0d2a1f', v:'#d8b866'},
  {id:'bordo',    ad:'Bordo Kadife', z:'#2a0b14', v:'#E8B64C'},
  {id:'cam',      ad:'Buzlu Cam',    z:'#3a3f4d', v:'#e6e1d6'},
  {id:'klasik',   ad:'Klasik',       z:'#11141D', v:'#E8B64C'}
];
const tasarim=()=>oku('c64_tasarim','klasik');
const mrenk=()=>oku('c64_mrenk','yesil');
function temaOzniteligi(){
  let t;
  if(tasarim()==='modern'){ const r=mrenk(); t=(r==='yesil'||r==='yilbasi')?'klasik':r; H.setAttribute('data-tasarim','modern'); H.setAttribute('data-mrenk',r); }
  else { t=oku('c64_tema','safran'); H.removeAttribute('data-tasarim'); H.removeAttribute('data-mrenk'); }
  if(t==='klasik') H.removeAttribute('data-tema'); else H.setAttribute('data-tema',t);
}
window.tasarimAd=()=>c(tasarim()==='modern'?'Modern':'Klasik');
window.tasarimAktif=tasarim;
window.tasarimKur=function(id){
  yaz('c64_tasarim', id==='modern'?'modern':'klasik');
  temaOzniteligi(); ciz(); durumRengi();
};
function renkKur(id){ yaz('c64_mrenk',id); temaOzniteligi(); ciz(); durumRengi(); }

/* Android durum çubuğu rengi (varsa) */
function durumRengi(){
  try{
    if(typeof AndroidEkran==='undefined' || !AndroidEkran.durumRengi) return;
    if(tasarim()!=='modern') return;
    const r=RENKLER.find(x=>x.id===mrenk())||RENKLER.find(x=>x.id==='yesil');
    const acik=(r.id==='safran'||r.id==='fildisi');
    AndroidEkran.durumRengi(r.id==='yesil'?'#262421':r.id==='yilbasi'?'#060b17':r.z, !acik);
  }catch(e){}
}

/* ---------- Simgeler ---------- */
const SV=(d,vb)=>'<svg viewBox="'+(vb||'0 0 24 24')+'" aria-hidden="true">'+d+'</svg>';
const IK={
  /* alt sekmeler (dolu) */
  ana:SV('<circle cx="12" cy="6.2" r="3.6"/><path d="M8.6 11.4h6.8l1.4 6.1H7.2z"/><rect x="5.5" y="18.4" width="13" height="2.8" rx="1.2"/>'),
  bulmaca:SV('<path d="M10 3.2a2.3 2.3 0 0 1 4 1.6c0 .5-.2.9-.4 1.2H18a1 1 0 0 1 1 1v3.6c-.3-.2-.7-.4-1.2-.4a2.3 2.3 0 0 0 0 4.6c.5 0 .9-.2 1.2-.4V18a1 1 0 0 1-1 1h-3.6c.2-.3.4-.7.4-1.2a2.3 2.3 0 0 0-4.6 0c0 .5.2.9.4 1.2H6a1 1 0 0 1-1-1v-3.8c.3.3.8.5 1.3.5a2.3 2.3 0 0 0 0-4.6c-.5 0-1 .2-1.3.5V7a1 1 0 0 1 1-1h4.4c-.2-.3-.4-.7-.4-1.2 0-.6.2-1.1.6-1.6z"/>'),
  ogren:SV('<path d="M12 4 1.8 9 12 14l8.2-4v5.6h1.8V9z"/><path d="M5.5 12.6v3.6c0 1.7 3 3.3 6.5 3.3s6.5-1.6 6.5-3.3v-3.6L12 15.8z"/>'),
  lider:SV('<path d="M7 3.5h10v2h3.3v1.8c0 2.8-2 5-4.6 5.4A5 5 0 0 1 13 15.3V18h3.2v2.6H7.8V18H11v-2.7a5 5 0 0 1-2.7-2.6C5.7 12.3 3.7 10.1 3.7 7.3V5.5H7zm-1.5 3.8c0 1.4.7 2.7 1.8 3.3-.2-.6-.3-1.2-.3-1.8V7.3zm13 0H17v1.5c0 .6-.1 1.2-.3 1.8 1.1-.6 1.8-1.9 1.8-3.3z"/>'),
  daha:SV('<rect x="3.5" y="5" width="17" height="2.6" rx="1.3"/><rect x="3.5" y="10.7" width="17" height="2.6" rx="1.3"/><rect x="3.5" y="16.4" width="17" height="2.6" rx="1.3"/>'),
  geri:SV('<path d="M20 11H7.8l5.6-5.6L12 4l-8 8 8 8 1.4-1.4L7.8 13H20z"/>'),
  ok:SV('<path d="M9 5.5 15.5 12 9 18.5" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>'),
  arkadas:SV('<circle cx="8.5" cy="8" r="3.3" fill="#e9a35c"/><path d="M2.5 19.5c.4-3.6 2.8-5.6 6-5.6s5.6 2 6 5.6z" fill="#3b8fd9"/><circle cx="16.3" cy="7.3" r="2.8" fill="#f1c27d"/><path d="M15.6 12.6c3.2-.3 5.6 1.6 6 5.4h-5.2c-.3-2-1.2-3.8-2.6-4.9.5-.3 1.1-.5 1.8-.5z" fill="#8c9aa6"/>'),
  pano:SV('<path d="M4.5 4.5h15a2 2 0 0 1 2 2V15a2 2 0 0 1-2 2h-8l-5 3.6V17h-2a2 2 0 0 1-2-2V6.5a2 2 0 0 1 2-2z" fill="#5aa3e6"/><path d="M7.5 9h9M7.5 12.4h6" stroke="#fff" stroke-width="1.8" stroke-linecap="round"/>'),
  zil:SV('<path d="M12 2.8a1.4 1.4 0 0 1 1.4 1.4v.6a6 6 0 0 1 4.6 5.8v4l1.8 2.6H4.2L6 14.6v-4a6 6 0 0 1 4.6-5.8v-.6A1.4 1.4 0 0 1 12 2.8z" fill="#f5c542"/><path d="M9.6 18.6a2.4 2.4 0 0 0 4.8 0z" fill="#d99a1e"/>'),
  /* renkli liste simgeleri */
  profil:SV('<rect x="2.5" y="2.5" width="19" height="19" rx="5" fill="#6aa84f"/><circle cx="12" cy="9.5" r="3.4" fill="#fff"/><path d="M5.8 18.6c.8-3 3.2-4.6 6.2-4.6s5.4 1.6 6.2 4.6z" fill="#fff"/>'),
  ist:SV('<rect x="3" y="12" width="4.6" height="9" rx="1.2" fill="#2f86d6"/><rect x="9.7" y="7.5" width="4.6" height="13.5" rx="1.2" fill="#3b9cf0"/><rect x="16.4" y="3" width="4.6" height="18" rx="1.2" fill="#5ab2ff"/>'),
  tema:SV('<rect x="2.5" y="2.5" width="19" height="19" rx="3" fill="#e9eef2"/><path d="M2.5 12h9.5V2.5H5.5a3 3 0 0 0-3 3z" fill="#7fb24a"/><path d="M12 21.5h6.5a3 3 0 0 0 3-3V12H12z" fill="#7fb24a"/><path d="M19.5 4.2 9.8 14l-1.4-1.4 9.7-9.8z" fill="#5b4636"/><path d="M8.4 12.6 9.8 14c-.4 2-1.8 3.1-4.2 3.1.6-.9.6-1.6.8-2.6.2-1.2 1-1.9 2-1.9z" fill="#3a8fd8"/>'),
  odul:SV('<rect x="2.5" y="2.5" width="19" height="19" rx="3" fill="#f2b632"/><rect x="4.5" y="4.5" width="15" height="15" rx="2" fill="#f7cd55"/><path d="m12 6.6 1.6 3.4 3.7.4-2.8 2.5.8 3.7L12 14.7l-3.3 1.9.8-3.7-2.8-2.5 3.7-.4z" fill="#fff6d5"/>'),
  ayar:SV('<path d="M10.3 2.5h3.4l.5 2.6c.7.3 1.3.6 1.9 1.1l2.5-.9 1.7 2.9-2 1.8c.1.7.1 1.4 0 2.1l2 1.8-1.7 2.9-2.5-.9c-.6.5-1.2.8-1.9 1.1l-.5 2.6h-3.4l-.5-2.6c-.7-.3-1.3-.6-1.9-1.1l-2.5.9-1.7-2.9 2-1.8a7 7 0 0 1 0-2.1l-2-1.8 1.7-2.9 2.5.9c.6-.5 1.2-.8 1.9-1.1z" fill="#a9adb3"/><circle cx="12" cy="12" r="3.6" fill="#5d6268"/><circle cx="12" cy="12" r="1.8" fill="#a9adb3"/>'),
  dil:SV('<circle cx="12" cy="12" r="9.5" fill="#3a8fd8"/><path d="M2.5 12h19M12 2.5c2.7 2.6 4 5.8 4 9.5s-1.3 6.9-4 9.5c-2.7-2.6-4-5.8-4-9.5s1.3-6.9 4-9.5z" fill="none" stroke="#bfe0ff" stroke-width="1.5"/>'),
  tasarim:SV('<rect x="2.5" y="2.5" width="19" height="19" rx="4" fill="#2e2c29" stroke="#81b64c" stroke-width="1.6"/><rect x="5.5" y="5.5" width="13" height="4" rx="1.2" fill="#81b64c"/><rect x="5.5" y="11.5" width="6" height="7" rx="1.2" fill="#8b8986"/><rect x="13" y="11.5" width="5.5" height="7" rx="1.2" fill="#8b8986"/>'),
  lisans:SV('<path d="M6 2.5h8.5l4.5 4.5v13a1.5 1.5 0 0 1-1.5 1.5h-11A1.5 1.5 0 0 1 5 20V4a1.5 1.5 0 0 1 1-1.5z" fill="#e9eef2"/><path d="M14.5 2.5V7H19z" fill="#b8c2cc"/><path d="M8 11h8M8 14h8M8 17h5" stroke="#8a96a3" stroke-width="1.4" stroke-linecap="round"/>'),
  gizlilik:SV('<path d="M12 2.5 20 5.6v5.8c0 5-3.4 8.7-8 10.1-4.6-1.4-8-5.1-8-10.1V5.6z" fill="#6aa84f"/><path d="m8.4 12.2 2.5 2.5 4.9-5" fill="none" stroke="#fff" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>'),
  cikis:SV('<path d="M4 3.5h9v17H4z" fill="#c9524a"/><path d="M13 12h8m-3-3.5L21.5 12 18 15.5" fill="none" stroke="#e0e0e0" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/><circle cx="10.5" cy="12.4" r="1" fill="#fff"/>'),
  giris:SV('<path d="M11 3.5h9v17h-9z" fill="#6aa84f"/><path d="M2.5 12h10m-3-3.5L13 12l-3.5 3.5" fill="none" stroke="#e0e0e0" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>'),
  kitap:SV('<path d="M3 5c3-1.3 6-1.3 9 .4v15c-3-1.7-6-1.7-9-.4z" fill="#d9a441"/><path d="M21 5c-3-1.3-6-1.3-9 .4v15c3-1.7 6-1.7 9-.4z" fill="#f0c25e"/>'),
  sapka:SV('<path d="M12 4 1.8 9 12 14l8.2-4v5.6h1.8V9z" fill="#4c88c9"/><path d="M5.5 12.6v3.6c0 1.7 3 3.3 6.5 3.3s6.5-1.6 6.5-3.3v-3.6L12 15.8z" fill="#2f6aa8"/>'),
  kupa:SV('<path d="M7 3.5h10v6.3a5 5 0 0 1-10 0z" fill="#f5c542"/><path d="M7 5.5H3.7v1.8C3.7 10 5.6 12 8 12.4M17 5.5h3.3v1.8c0 2.7-1.9 4.7-4.3 5.1" fill="none" stroke="#d99a1e" stroke-width="1.6"/><path d="M11 14.5h2V18h-2z" fill="#d99a1e"/><rect x="7.8" y="18" width="8.4" height="2.8" rx="1" fill="#b77b16"/>'),
  simsek:SV('<path d="M13.5 2.5 5 13.5h6l-1.5 8 8.5-11h-6z" fill="#f5c542"/>'),
  dunya:SV('<circle cx="12" cy="12" r="9.5" fill="#6aa84f"/><path d="M5 7.5c2 .2 3 1.2 3 2.6s1.7 1.6 2.4 2.6c.7 1-.3 2.6-.3 4.4M14.5 3c-.4 1.6.4 2.8 2 3.1 1.5.3 2.5 1.6 1.6 3.2-.7 1.3.5 2.3 2.4 2.4" fill="none" stroke="#c9e8ad" stroke-width="1.5" stroke-linecap="round"/>'),
  bot:SV('<rect x="3" y="5" width="18" height="12.5" rx="2.5" fill="#cfd8e3"/><rect x="5" y="7" width="14" height="8.5" rx="1.5" fill="#5aa3e6"/><circle cx="9.5" cy="10.6" r="1.2" fill="#fff"/><circle cx="14.5" cy="10.6" r="1.2" fill="#fff"/><path d="M9.5 13c1.5 1 3.5 1 5 0" stroke="#fff" stroke-width="1.2" fill="none" stroke-linecap="round"/><path d="M9 17.5h6l1 3H8z" fill="#9aa6b2"/>'),
  ekran:SV('<rect x="2.5" y="4" width="19" height="12.5" rx="2" fill="#5d6268"/><rect x="4.3" y="5.8" width="15.4" height="8.9" rx="1" fill="#7fb7ea"/><path d="M9 20h6M12 16.5V20" stroke="#5d6268" stroke-width="2" stroke-linecap="round"/>'),
  degis:SV('<rect x="3" y="3.5" width="7.5" height="17" rx="2"/><rect x="13.5" y="3.5" width="7.5" height="17" rx="2"/><path d="M5.5 7.5h2.5M5.5 11h2.5M16 15.5h2.5"/>'),
  devam:SV('<circle cx="12" cy="12" r="9.5" fill="#81b64c"/><path d="M10 8v8l6-4z" fill="#fff"/>')
};

/* ---------- Çeviriler ---------- */
try{
  const T={
    'Modern':{en:'Modern',ru:'Современный',ar:'عصري',fr:'Moderne',de:'Modern',it:'Moderno',zh:'现代'},
    'Menü tasarımı':{en:'Menu design',ru:'Дизайн меню',ar:'تصميم القائمة',fr:'Design du menu',de:'Menüdesign',it:'Design del menu',zh:'菜单设计'},
    'Ana sayfa':{en:'Home',ru:'Главная',ar:'الرئيسية',fr:'Accueil',de:'Start',it:'Home',zh:'首页'},
    'Bulmacalar':{en:'Puzzles',ru:'Задачи',ar:'الألغاز',fr:'Problèmes',de:'Aufgaben',it:'Problemi',zh:'谜题'},
    'Daha Fazla':{en:'More',ru:'Ещё',ar:'المزيد',fr:'Plus',de:'Mehr',it:'Altro',zh:'更多'},
    'Yeni Oyun':{en:'New Game',ru:'Новая игра',ar:'لعبة جديدة',fr:'Nouvelle partie',de:'Neues Spiel',it:'Nuova partita',zh:'新对局'},
    'Oyna':{en:'Play',ru:'Играть',ar:'العب',fr:'Jouer',de:'Spielen',it:'Gioca',zh:'下棋'},
    'Hesap':{en:'Account',ru:'Аккаунт',ar:'الحساب',fr:'Compte',de:'Konto',it:'Account',zh:'账户'},
    'Uygulama':{en:'App',ru:'Приложение',ar:'التطبيق',fr:'Application',de:'App',it:'App',zh:'应用'},
    'Hakkında':{en:'About',ru:'О приложении',ar:'حول',fr:'À propos',de:'Über',it:'Info',zh:'关于'},
    'Profil':{en:'Profile',ru:'Профиль',ar:'الملف الشخصي',fr:'Profil',de:'Profil',it:'Profilo',zh:'个人资料'},
    'İstatistikler':{en:'Stats',ru:'Статистика',ar:'الإحصاءات',fr:'Statistiques',de:'Statistiken',it:'Statistiche',zh:'统计'},
    'Arkadaşlar':{en:'Friends',ru:'Друзья',ar:'الأصدقاء',fr:'Amis',de:'Freunde',it:'Amici',zh:'好友'},
    'Liderlik':{en:'Leaderboard',ru:'Рейтинг',ar:'المتصدرون',fr:'Classement',de:'Bestenliste',it:'Classifica',zh:'排行榜'},
    'Dil':{en:'Language',ru:'Язык',ar:'اللغة',fr:'Langue',de:'Sprache',it:'Lingua',zh:'语言'},
    'Öneri ve şikayetler':{en:'Feedback board',ru:'Отзывы',ar:'لوحة الملاحظات',fr:'Avis',de:'Feedback',it:'Feedback',zh:'意见板'},
    'Lisanslar & Atıflar':{en:'Licenses & Credits',ru:'Лицензии',ar:'التراخيص',fr:'Licences',de:'Lizenzen',it:'Licenze',zh:'许可'},
    'Gizlilik Politikası':{en:'Privacy Policy',ru:'Конфиденциальность',ar:'سياسة الخصوصية',fr:'Confidentialité',de:'Datenschutz',it:'Privacy',zh:'隐私政策'},
    'Çıkış yap':{en:'Sign out',ru:'Выйти',ar:'تسجيل الخروج',fr:'Se déconnecter',de:'Abmelden',it:'Esci',zh:'退出'},
    'Giriş yap':{en:'Sign in',ru:'Войти',ar:'تسجيل الدخول',fr:'Se connecter',de:'Anmelden',it:'Accedi',zh:'登录'},
    'Misafir':{en:'Guest',ru:'Гость',ar:'ضيف',fr:'Invité',de:'Gast',it:'Ospite',zh:'访客'},
    'puan':{en:'points',ru:'очков',ar:'نقطة',fr:'points',de:'Punkte',it:'punti',zh:'分'},
    'Günlük Bulmaca':{en:'Daily Puzzle',ru:'Задача дня',ar:'لغز اليوم',fr:'Problème du jour',de:'Tagesaufgabe',it:'Problema del giorno',zh:'每日谜题'},
    'Bulmaca Çöz':{en:'Solve Puzzle',ru:'Решить',ar:'حل اللغز',fr:'Résoudre',de:'Lösen',it:'Risolvi',zh:'解题'},
    'Derslere başla':{en:'Start lessons',ru:'Начать уроки',ar:'ابدأ الدروس',fr:'Commencer',de:'Lektionen starten',it:'Inizia le lezioni',zh:'开始课程'},
    'Kütüphane':{en:'Library',ru:'Библиотека',ar:'المكتبة',fr:'Bibliothèque',de:'Bibliothek',it:'Biblioteca',zh:'资料库'},
    'Göz at':{en:'Browse',ru:'Открыть',ar:'تصفح',fr:'Parcourir',de:'Ansehen',it:'Sfoglia',zh:'浏览'},
    'Açılışlar, kurallar ve efsane maçlar':{en:'Openings, rules and legendary games',ru:'Дебюты, правила и легендарные партии',ar:'الافتتاحيات والقواعد والمباريات الأسطورية',fr:'Ouvertures, règles et parties légendaires',de:'Eröffnungen, Regeln und legendäre Partien',it:'Aperture, regole e partite leggendarie',zh:'开局、规则与经典对局'},
    'Satrancı sıfırdan öğren':{en:'Learn chess from scratch'},
    'Bugünün taktiğini çöz':{en:"Solve today's tactic"},
    'Başla':{en:'Start',ru:'Начать',ar:'ابدأ',fr:'Commencer',de:'Start',it:'Inizia',zh:'开始'},
    'Puanlar':{en:'Ratings',ru:'Рейтинги',ar:'التصنيفات',fr:'Classements',de:'Wertungen',it:'Punteggi',zh:'积分'},
    'Tümünü Göster':{en:'See All',ru:'Все',ar:'عرض الكل',fr:'Tout voir',de:'Alle anzeigen',it:'Vedi tutto',zh:'查看全部'},
    'Çevrimiçi':{en:'Online',ru:'Онлайн',ar:'عبر الإنترنت',fr:'En ligne',de:'Online',it:'Online',zh:'在线'},
    'Galibiyet':{en:'Wins',ru:'Победы',ar:'انتصارات',fr:'Victoires',de:'Siege',it:'Vittorie',zh:'胜'},
    'Seri':{en:'Streak',ru:'Серия',ar:'السلسلة',fr:'Série',de:'Serie',it:'Serie',zh:'连胜'},
    'En iyi seri':{en:'Best streak',ru:'Лучшая серия',ar:'أفضل سلسلة',fr:'Meilleure série',de:'Beste Serie',it:'Serie migliore',zh:'最佳连胜'},
    'Oyun':{en:'Games',ru:'Партии',ar:'المباريات',fr:'Parties',de:'Partien',it:'Partite',zh:'对局'},
    'Puanını ve arkadaşlarını görmek için giriş yap':{en:'Sign in to see your rating and friends',ru:'Войдите, чтобы видеть рейтинг и друзей',ar:'سجّل الدخول لرؤية تصنيفك وأصدقائك',fr:'Connectez-vous pour voir votre classement et vos amis',de:'Melde dich an, um Wertung und Freunde zu sehen',it:'Accedi per vedere punteggio e amici',zh:'登录以查看积分和好友'},
    'Haftalık ve genel sıralama':{en:'Weekly and all-time ranking'},
    'Bilgisayara Karşı':{en:'Play vs Computer',ru:'Против компьютера',ar:'ضد الكمبيوتر',fr:"Contre l'ordinateur",de:'Gegen den Computer',it:'Contro il computer',zh:'人机对战'},
    'Yapay zekâ ya da aynı telefonda iki kişi':{en:'AI, or two players on one phone',ru:'ИИ или двое на одном телефоне',ar:'ذكاء اصطناعي أو لاعبان على هاتف واحد',fr:'IA ou deux joueurs sur un téléphone',de:'KI oder zwei Spieler an einem Handy',it:'IA o due giocatori su un telefono',zh:'AI 或同屏双人'},
    'Arkadaşa Karşı Oyna':{en:'Play a Friend',ru:'Играть с другом',ar:'العب ضد صديق',fr:'Jouer contre un ami',de:'Gegen einen Freund',it:'Gioca con un amico',zh:'与好友对战'},
    'Çevrimiçi Oyna':{en:'Play Online'},
    'Gerçek rakiplere karşı':{en:'Against real opponents'},
    'Son ayarlarınla hemen başla':{en:'Start right away with your last settings'},
    'Hızlı Oyna':{en:'Quick Play',ru:'Быстрая игра',ar:'لعب سريع',fr:'Partie rapide',de:'Schnellspiel',it:'Partita rapida',zh:'快速开始'},
    'Bilgisayarda Oyna':{en:'Play on Computer'},
    'Oyuna dön':{en:'Back to game',ru:'Вернуться в игру',ar:'العودة إلى اللعبة',fr:'Reprendre la partie',de:'Zurück zum Spiel',it:'Torna alla partita',zh:'返回对局'},
    'Devam eden oyunun var':{en:'You have a game in progress',ru:'У вас есть незаконченная партия',ar:'لديك مباراة جارية',fr:'Vous avez une partie en cours',de:'Du hast ein laufendes Spiel',it:'Hai una partita in corso',zh:'你有进行中的对局'},
    'Klasik tasarım':{en:'Classic design'},
    'Altın vurgulu, kartlı ana menü':{en:'Card-based main menu with gold accents',ru:'Главное меню с карточками и золотыми акцентами',ar:'قائمة رئيسية بالبطاقات ولمسات ذهبية',fr:'Menu à cartes, touches dorées',de:'Kartenmenü mit goldenen Akzenten',it:'Menu a schede con accenti dorati',zh:'金色点缀的卡片菜单'},
    'Koyu zemin, yeşil Oyna düğmesi, alt sekme çubuğu':{en:'Dark background, green Play button, bottom tab bar',ru:'Тёмный фон, зелёная кнопка «Играть», нижние вкладки',ar:'خلفية داكنة وزر لعب أخضر وشريط تبويب سفلي',fr:'Fond sombre, bouton Jouer vert, onglets en bas',de:'Dunkler Hintergrund, grüner Spielen-Knopf, Tableiste unten',it:'Sfondo scuro, pulsante Gioca verde, barra in basso',zh:'深色背景、绿色开始按钮、底部标签栏'},
    'Renkler Tema\'dan değiştirilebilir':{en:'Colours can be changed under Theme',ru:'Цвета меняются в разделе «Тема»',ar:'يمكن تغيير الألوان من السمة',fr:'Couleurs modifiables dans Thème',de:'Farben unter „Design“ änderbar',it:'Colori modificabili in Tema',zh:'颜色可在主题中更改'},
    'Yeşil':{en:'Green',ru:'Зелёная',ar:'أخضر',fr:'Vert',de:'Grün',it:'Verde',zh:'绿色'},
    'Yeni menü tasarımı':{en:'New menu design',ru:'Новый дизайн меню',ar:'تصميم قائمة جديد',fr:'Nouveau design du menu',de:'Neues Menüdesign',it:'Nuovo design del menu',zh:'全新菜单设计'},
    'Koyu zemin, yeşil Oyna düğmesi ve alt sekmelerle Modern tasarımı denemek ister misin? Bu tuşla iki tasarım arasında tek dokunuşla geçebilirsin.':{en:'Want to try the Modern design with a dark background, a green Play button and bottom tabs? This button switches between the two designs with one tap.',ru:'Попробовать современный дизайн с тёмным фоном, зелёной кнопкой «Играть» и вкладками внизу? Эта кнопка переключает дизайн одним касанием.',ar:'هل تريد تجربة التصميم العصري بخلفية داكنة وزر لعب أخضر وتبويبات سفلية؟ يبدّل هذا الزر بين التصميمين بلمسة واحدة.',fr:'Essayer le design Moderne : fond sombre, bouton Jouer vert et onglets en bas ? Ce bouton passe d\'un design à l\'autre en un geste.',de:'Das moderne Design mit dunklem Hintergrund, grünem Spielen-Knopf und Tabs unten ausprobieren? Dieser Knopf wechselt mit einem Tipp.',it:'Vuoi provare il design Moderno con sfondo scuro, pulsante Gioca verde e schede in basso? Questo pulsante cambia design con un tocco.',zh:'想试试深色背景、绿色开始按钮和底部标签的现代设计吗？此按钮可一键切换两种设计。'},
    'Bu tuşla Klasik ve Modern menü tasarımı arasında tek dokunuşla geçebilirsin.':{en:'Use this button to switch between the Classic and Modern menu designs with one tap.',ru:'Эта кнопка переключает классический и современный дизайн меню одним касанием.',ar:'استخدم هذا الزر للتبديل بين تصميم القائمة الكلاسيكي والعصري بلمسة واحدة.',fr:'Ce bouton passe du design Classique au Moderne en un geste.',de:'Mit diesem Knopf wechselst du mit einem Tipp zwischen klassischem und modernem Menüdesign.',it:'Con questo pulsante passi dal design Classico al Moderno con un tocco.',zh:'用此按钮一键切换经典与现代菜单设计。'},
    'Tamam':{en:'OK',ru:'ОК',ar:'حسنًا',fr:'OK',de:'OK',it:'OK',zh:'好的'},
    'Bulmaca Hücumu':{en:'Puzzle Rush',ru:'Штурм задач',ar:'هجوم الألغاز',fr:'Ruée de problèmes',de:'Aufgaben-Ansturm',it:'Raffica di problemi',zh:'谜题冲刺'},
    'oyun üst üste kazanıldı!':{en:'games won in a row!',ru:'побед подряд!',ar:'انتصارات متتالية!',fr:'parties gagnées d\'affilée !',de:'Siege in Folge!',it:'partite vinte di fila!',zh:'连胜！'},
    'Son oyunların':{en:'Your recent games',ru:'Последние партии',ar:'مبارياتك الأخيرة',fr:'Vos dernières parties',de:'Deine letzten Partien',it:'Le tue ultime partite',zh:'最近对局'},
    'Oyun Geçmişi':{en:'Game History',ru:'История партий',ar:'سجل المباريات',fr:'Historique',de:'Partieverlauf',it:'Cronologia partite',zh:'对局历史'},
    'Oyun':{en:'Game',ru:'Партия',ar:'مباراة',fr:'Partie',de:'Partie',it:'Partita',zh:'对局'},
    'hamle':{en:'moves',ru:'ходов',ar:'نقلة',fr:'coups',de:'Züge',it:'mosse',zh:'步'},
    'Kurşun':{en:'Bullet',ru:'Пуля',ar:'رصاصة',fr:'Bullet',de:'Bullet',it:'Bullet',zh:'子弹'},
    'Yıldırım':{en:'Blitz',ru:'Блиц',ar:'خاطف',fr:'Blitz',de:'Blitz',it:'Blitz',zh:'闪电'},
    'Sonraki':{en:'Next',ru:'Далее',ar:'التالي',fr:'Suivant',de:'Weiter',it:'Prossima',zh:'下一个'},
    'Sonraki Ders':{en:'Next Lesson',ru:'Следующий урок',ar:'الدرس التالي',fr:'Leçon suivante',de:'Nächste Lektion',it:'Prossima lezione',zh:'下一课'},
    'Tekrar et':{en:'Review',ru:'Повторить',ar:'راجع',fr:'Revoir',de:'Wiederholen',it:'Ripeti',zh:'复习'},
    'Dene':{en:'Try it',ru:'Попробовать',ar:'جرّب',fr:'Essayer',de:'Ausprobieren',it:'Prova',zh:'试试'},
    'Şimdi değil':{en:'Not now',ru:'Не сейчас',ar:'ليس الآن',fr:'Plus tard',de:'Nicht jetzt',it:'Non ora',zh:'以后再说'},
    'Modern tasarım açıldı':{en:'Modern design on',ru:'Современный дизайн включён',ar:'تم تفعيل التصميم العصري',fr:'Design Moderne activé',de:'Modernes Design aktiv',it:'Design Moderno attivo',zh:'已切换到现代设计'},
    'Klasik tasarım açıldı':{en:'Classic design on',ru:'Классический дизайн включён',ar:'تم تفعيل التصميم الكلاسيكي',fr:'Design Classique activé',de:'Klassisches Design aktiv',it:'Design Classico attivo',zh:'已切换到经典设计'},
    'Varsayılan':{en:'Default',ru:'По умолчанию',ar:'افتراضي',fr:'Par défaut',de:'Standard',it:'Predefinito',zh:'默认'}
  };
  if(typeof CEVM!=='undefined') for(const k in T){ if(!CEVM[k]) CEVM[k]=T[k]; else for(const d in T[k]) if(!CEVM[k][d]) CEVM[k][d]=T[k][d]; }
}catch(e){}

/* ---------- Kabuk ---------- */
let sayfa='ana';            // ana | oyna | daha
const menu=$('menu');
const kabuk=document.createElement('div'); kabuk.id='mdKabuk';
if(menu) menu.appendChild(kabuk);

const tik=id=>{ const b=$(id); if(b) b.click(); };
const gorunur=id=>{ const b=$(id); return !!(b && b.style.display!=='none' && getComputedStyle(b).display!=='none'); };
const girisli=()=>!!(typeof fbKullanici!=='undefined' && fbKullanici && !(typeof misafirMod!=='undefined' && misafirMod));
const ist=()=>(typeof bulutIst!=='undefined' && bulutIst) ? bulutIst : {};

function avatarHtml(){
  try{ if(girisli() && typeof avatarMiniHtml==='function') return avatarMiniHtml(40); }catch(e){}
  return '<span class="mdAvH">'+IK.ana+'</span>';
}
function profilAc(){ if(girisli()){ if(typeof istEkraniAc==='function') istEkraniAc(); } else if(typeof girisEkraniAc==='function') girisEkraniAc(); }

function ust(){
  const s=ist();
  const ad=girisli() ? (s.kullaniciAdi || (fbKullanici.email?fbKullanici.email.split('@')[0]:'Oyuncu')) : c('Misafir');
  const alt=girisli() ? (s.puan||800)+' '+c('puan') : c('Giriş yap');
  const nokta=$('panoBtn') && $('panoBtn').querySelector('.pnNokta.var, .pnNokta[style*="block"]') ? '<i class="mdNokta"></i>' : '';
  return '<div class="mdUst">'+
    '<button type="button" class="mdProfil" data-git="profil"><span class="mdAv">'+avatarHtml()+'</span>'+
      '<span class="mdAdK"><b>'+kac(ad)+'</b><small>'+kac(alt)+'</small></span></button>'+
    '<span class="mdBosluk"></span>'+
    '<button type="button" class="mdUstIk mdDegisTus" data-git="tasarimDegis" aria-label="'+kac(c('Menü tasarımı'))+'">'+IK.degis+'</button>'+
    (girisli()?'<button type="button" class="mdUstIk" data-git="arkadas" aria-label="'+kac(c('Arkadaşlar'))+'">'+IK.arkadas+'</button>':'')+
    '<button type="button" class="mdUstIk" data-git="pano" aria-label="'+kac(c('Öneri ve şikayetler'))+'">'+IK.pano+nokta+'</button>'+
  '</div>';
}

function kucukTahta(fen){
  try{ if(typeof tasSinifKur==='function') tasSinifKur(); if(typeof kutupTahta==='function') return kutupTahta(fen); }catch(e){}
  return '';
}

function hizliOzet(){ const b=$('hizliBilgi'); if(!b) return ''; return [...b.children].map(x=>(x.textContent||'').trim()).filter(Boolean).join(' · '); }
function anaSayfa(){
  let h=ust();
  /* devam eden oyunlar */
  if(gorunur('oyunaDonKart')) h+='<button type="button" class="mdDevam" data-tik="oyunaDonKart">'+IK.devam+'<span><b>'+kac(c('Oyuna dön'))+'</b><small>'+kac(c('Devam eden oyunun var'))+'</small></span><i class="mdOk">'+IK.ok+'</i></button>';
  if(gorunur('botaDonKart')){ const t=($('botaDonKart').querySelector('.kartAd')||{}).textContent||'';
    h+='<button type="button" class="mdDevam" data-tik="botaDonKart">'+IK.devam+'<span><b>'+kac(c(t.trim()||'Oyuna dön'))+'</b><small>'+kac(c('Yarım kalan oyununa devam et'))+'</small></span><i class="mdOk">'+IK.ok+'</i></button>'; }
  /* öne çıkan kartlar (yatay kaydırma) */
  h+='<div class="mdKaydir">'+
    (mrenk()==='yilbasi'?'<div class="mdHero mdHeroY"><div class="mdHeroUst"><b>'+kac(c('Yılbaşı Ekspresi'))+'</b><small>'+kac(c('Süslü vagon, ışıklı çam, yağan kar'))+'</small></div>'+
      '<button type="button" class="mdBtn" data-git="ekspres">'+kac(c('Önizle'))+'</button></div>':'')+
    '<div class="mdHero mdHeroB"><div class="mdHeroUst"><b>'+kac(c('Günlük Bulmaca'))+'</b><small>'+kac(c('Bugünün taktiğini çöz'))+'</small></div>'+
      '<div class="mdHeroTahta">'+kucukTahta('r1bqkb1r/pppp1ppp/2n2n2/4p2Q/2B1P3/8/PPPP1PPP/RNB1K1NR')+'</div>'+
      '<button type="button" class="mdBtn" data-tik="bulmacaKart">'+kac(c('Bulmaca Çöz'))+'</button></div>'+
    '<div class="mdHero mdHeroH"><div class="mdHeroUst"><b>'+kac(c('Bulmaca Hücumu'))+'</b><small>'+kac(c('3 dakika · 3 hata hakkı'))+'</small></div>'+
      '<div class="mdHeroIk mdHucumIk">'+IK.simsek+'<span><small>'+kac(c('En iyi'))+'</small><b>'+(typeof hucumRekor==='function'?hucumRekor():0)+'</b></span></div>'+
      '<button type="button" class="mdBtn" data-git="hucum">'+kac(c('Hücuma başla'))+'</button></div>'+
    '<div class="mdHero mdHeroO"><div class="mdHeroUst"><b>'+kac(c('Öğren'))+'</b><small>'+kac(c('Satrancı sıfırdan öğren'))+'</small></div>'+
      '<div class="mdHeroIk">'+IK.sapka+'</div>'+
      '<button type="button" class="mdBtn" data-tik="ogrenKart">'+kac(c('Derslere başla'))+'</button></div>'+
    '<div class="mdHero mdHeroK"><div class="mdHeroUst"><b>'+kac(c('Kütüphane'))+'</b><small>'+kac(c('Açılışlar, kurallar ve efsane maçlar'))+'</small></div>'+
      '<div class="mdHeroIk">'+IK.kitap+'</div>'+
      '<button type="button" class="mdBtn" data-git="kutuphane">'+kac(c('Göz at'))+'</button></div>'+
  '</div>';
  /* hızlı oyna */
  const hs=hizliOzet();
  h+='<button type="button" class="mdSatirK mdHizli" data-tik="hizliKart"><span class="mdSatirIk">'+IK.simsek+'</span>'+
     '<span class="mdSatirMetin"><b>'+kac(c('Hızlı Oyna'))+'</b><small>'+kac(hs||c('Son ayarlarınla hemen başla'))+'</small></span><span class="mdMiniBtn">'+kac(c('Başla'))+'</span></button>';
  /* puanlar */
  if(girisli()){
    const s=ist();
    const k=(ik,deger,ad)=>'<button type="button" class="mdKutu" data-git="profil">'+ik+'<b>'+kac(deger)+'</b><small>'+kac(c(ad))+'</small></button>';
    h+='<div class="mdBolum"><b>'+kac(c('Puanlar'))+'</b><button type="button" data-git="profil">'+kac(c('Tümünü Göster'))+'</button></div>'+
      '<div class="mdKaydir mdKutular">'+
        k(IK.dunya, s.puan||800, 'Çevrimiçi')+
        k(IK.kupa, s.galibiyet||0, 'Galibiyet')+
        k(IK.simsek, s.anlikSeri||0, 'Seri')+
        k(IK.odul, s.enIyiSeri||0, 'En iyi seri')+
      '</div>';
  } else {
    h+='<button type="button" class="mdSatirK" data-git="profil"><span class="mdSatirIk">'+IK.giris+'</span><span class="mdSatirMetin"><b>'+kac(c('Giriş yap'))+'</b><small>'+kac(c('Puanını ve arkadaşlarını görmek için giriş yap'))+'</small></span><i class="mdOk">'+IK.ok+'</i></button>';
  }
  h+=gecmisBolum();
  h+='<button type="button" class="mdSatirK" data-tik="liderKart"><span class="mdSatirIk">'+IK.kupa+'</span><span class="mdSatirMetin"><b>'+kac(c('Liderlik'))+'</b><small>'+kac(c('Haftalık ve genel sıralama'))+'</small></span><i class="mdOk">'+IK.ok+'</i></button>';
  return h;
}

/* Oyun geçmişi + son oyunlar şeridi (chess.com ana sayfası gibi; yalnız Modern) */
function gecmisBolum(){
  const s=ist(), L=Array.isArray(s.sonOyunlar)?s.sonOyunlar:[];
  if(!L.length) return '';
  const seri=s.anlikSeri||0;
  const kare=L.slice(0,20).reverse().map(o=>'<i class="'+(o.sonuc==='G'?'g':o.sonuc==='B'?'b':'m')+'"></i>').join('');
  let h='<div class="mdSeriKart"><b>'+(seri>=2 ? kac(seri+' '+c('oyun üst üste kazanıldı!')) : kac(c('Son oyunların')))+'</b><div class="mdKareler">'+kare+'</div></div>';
  h+='<div class="mdBolum"><b>'+kac(c('Oyun Geçmişi'))+' <span class="mdSayi">'+(s.oyun||L.length)+'</span></b><button type="button" data-git="profil">'+kac(c('Tümünü Göster'))+'</button></div><div class="mdGecmis">';
  L.slice(0,5).forEach((o,i)=>{
    const sn=o.sonuc==='G'?'g':o.sonuc==='B'?'b':'m';
    const rk=(typeof oyunRakipMetni==='function'?oyunRakipMetni(o):'')||c(sn==='g'?'Galibiyet':sn==='b'?'Beraberlik':'Mağlubiyet');
    h+='<button type="button" class="mdGecSatir" data-gecmis="'+i+'"><span class="mdGecIk">'+(o.rk==='o'?IK.dunya:o.rk==='b'?IK.bot:o.rk==='y'?IK.arkadas:IK.kupa)+'</span>'+
      '<span class="mdGecAd"><b data-cevirme>'+kac(rk)+'</b><small>'+kac((o.hamle||0)+' '+c('hamle'))+' · '+kac(c(o.renk==='b'?'Siyah':'Beyaz'))+'</small></span>'+
      '<span class="mdGecSonuc '+sn+'">'+(sn==='g'?'+':sn==='b'?'=':'−')+'</span></button>';
  });
  return h+'</div>';
}

function oynaSayfa(){
  const say=$('cvKartSayac'), sayi=(say && say.style.display!=='none') ? (say.innerText||'').trim() : '';
  let h='<div class="mdBaslikCubuk"><button type="button" class="mdGeri" data-sayfa="ana" aria-label="‹">'+IK.geri+'</button><b>'+kac(c('Yeni Oyun'))+'</b><span></span></div>';
  if(gorunur('oyunaDonKart')) h+='<button type="button" class="mdDevam" data-tik="oyunaDonKart">'+IK.devam+'<span><b>'+kac(c('Oyuna dön'))+'</b><small>'+kac(c('Devam eden oyunun var'))+'</small></span><i class="mdOk">'+IK.ok+'</i></button>';
  h+='<button type="button" class="mdBuyukBtn" data-tik="cevrimiciKart"><b>'+kac(c('Çevrimiçi Oyna'))+'</b><small>'+kac(c('Gerçek rakiplere karşı'))+(sayi?' · '+kac(sayi):'')+'</small></button>';
  const sat=(ik,ad,alt,ozn)=>'<button type="button" class="mdSecenek" '+ozn+'><span class="mdSatirIk">'+ik+'</span><span class="mdSatirMetin"><b>'+kac(c(ad))+'</b>'+(alt?'<small>'+kac(alt)+'</small>':'')+'</span></button>';
  const hs=hizliOzet();
  h+=sat(IK.simsek,'Hızlı Oyna',hs||c('Son ayarlarınla hemen başla'),'data-tik="hizliKart"');
  h+=sat(IK.bot,'Bilgisayara Karşı',c('Yapay zekâ ya da aynı telefonda iki kişi'),'data-tik="oynaKart"');
  if(girisli()) h+=sat(IK.arkadas,'Arkadaşa Karşı Oyna','', 'data-git="arkadas"');
  if(gorunur('bilgisayarKart')) h+=sat(IK.ekran,'Bilgisayarda Oyna',c('Tarayıcıdan, QR ile giriş'),'data-tik="bilgisayarKart"');
  h+=sat(IK.kupa,'Liderlik',c('Haftalık ve genel sıralama'),'data-tik="liderKart"');
  return h;
}

function dahaSayfa(){
  const sat=(ik,ad,ozn,alt)=>'<button type="button" class="mdListe" '+ozn+'><span class="mdListeIk">'+ik+'</span><b>'+kac(c(ad))+'</b>'+(alt?'<small>'+kac(alt)+'</small>':'')+'</button>';
  const dil=(($('dilAcBtn')||{}).innerText||'').replace(/[▾▼⌄]/g,'');
  const renk=RENKLER.find(x=>x.id===mrenk())||RENKLER.find(x=>x.id==='yesil');
  let h='<div class="mdLogo">CHESS <span>64</span></div>';
  h+='<div class="mdGrupAd">'+kac(c('Hesap'))+'</div>';
  if(girisli()){
    h+=sat(IK.profil,'Profil','data-git="profil"');
    h+=sat(IK.ist,'İstatistikler','data-git="profil"');
    h+=sat(IK.arkadas,'Arkadaşlar','data-git="arkadas"');
  } else h+=sat(IK.giris,'Giriş yap','data-git="profil"');
  h+=sat(IK.kupa,'Liderlik','data-tik="liderKart"');
  h+='<div class="mdGrupAd">'+kac(c('Uygulama'))+'</div>';
  h+=sat(IK.tema,'Tema','data-git="tema"', c(renk.ad));
  h+=sat(IK.tasarim,'Menü tasarımı','data-git="tasarim"', window.tasarimAd());
  h+=sat(IK.dil,'Dil','data-tik="dilAcBtn"', dil.trim());
  h+=sat(IK.ayar,'Ayarlar','data-tik="ayarAcBtn"');
  h+=sat(IK.pano,'Öneri ve şikayetler','data-git="pano"');
  h+='<div class="mdGrupAd">'+kac(c('Hakkında'))+'</div>';
  h+=sat(IK.lisans,'Lisanslar & Atıflar','data-git="lisans"');
  h+=sat(IK.gizlilik,'Gizlilik Politikası','data-git="gizlilik"');
  if(girisli()||(typeof misafirMod!=='undefined'&&misafirMod)) h+=sat(girisli()?IK.cikis:IK.giris, girisli()?'Çıkış yap':'Giriş yap','data-git="cikis"');
  return h;
}

function sekmeler(){
  const s=(id,ik,ad,ozn)=>'<button type="button" class="mdSekme'+((id===sayfa)?' secili':'')+'" '+ozn+'>'+ik+'<span>'+kac(c(ad))+'</span></button>';
  return '<nav class="mdSekmeler">'+
    s('ana',IK.ana,'Ana sayfa','data-sayfa="ana"')+
    s('-',IK.bulmaca,'Bulmacalar','data-tik="bulmacaKart"')+
    s('-',IK.ogren,'Öğren','data-tik="ogrenKart"')+
    s('-',IK.lider,'Liderlik','data-tik="liderKart"')+
    s('daha',IK.daha,'Daha Fazla','data-sayfa="daha"')+
  '</nav>';
}

let _kayd=0;
function ciz(){
  if(!kabuk) return;
  if(tasarim()!=='modern'){ kabuk.innerHTML=''; return; }
  const ic=kabuk.querySelector('.mdIc'); if(ic) _kayd=ic.scrollTop;
  const icerik = sayfa==='oyna' ? oynaSayfa() : sayfa==='daha' ? dahaSayfa() : anaSayfa();
  kabuk.innerHTML='<div class="mdIc mdS-'+sayfa+'">'+icerik+'</div>'+
    (sayfa==='ana' ? '<div class="mdOynaAlt"><button type="button" class="mdBtn mdOynaBtn" data-sayfa="oyna">'+kac(c('Oyna'))+'</button></div>' : '')+
    sekmeler();
  const yeni=kabuk.querySelector('.mdIc'); if(yeni && !kabuk._sayfaDegisti) yeni.scrollTop=_kayd; kabuk._sayfaDegisti=false;
}

function renkSec(){
  const ss=$('secimSayfa'); if(!ss) return;
  ss.querySelector('.ssBaslik').textContent=c('Tema');
  const l=ss.querySelector('.ssListe'); l.innerHTML='';
  const akt=mrenk();
  RENKLER.forEach(r=>{
    const b=document.createElement('button'); b.type='button'; b.className='ssSec'+(r.id===akt?' secili':'');
    b.innerHTML='<span class="ssRenk" style="background:'+r.z+'"><i style="background:'+r.v+'"></i></span><span class="ssAd"><span></span><small></small></span><span class="ssTik">✓</span>';
    b.querySelector('.ssAd span').textContent=c(r.ad);
    b.querySelector('.ssAd small').textContent=r.id==='yesil'?c('Varsayılan'):'';
    b.onclick=()=>{ renkKur(r.id); ss.classList.remove('acik'); };
    l.appendChild(b);
  });
  ss.classList.add('acik');
}
window.mdRenkSec=renkSec;

/* Menü tasarımı seçim sayfası (Daha Fazla'dan); Ayarlar'daki kategori de bunu kullanır */
function tasarimSecenekleri(kap, sonra){
  const akt=tasarim();
  [['klasik','Klasik tasarım','Altın vurgulu, kartlı ana menü'],
   ['modern','Modern','Koyu zemin, yeşil Oyna düğmesi, alt sekme çubuğu']].forEach(([id,ad,alt])=>{
    const b=document.createElement('button'); b.type='button'; b.className='ssSec mdTasSec'+(id===akt?' secili':'');
    b.innerHTML='<span class="mdTasOn mdTasOn-'+id+'"><i></i><i></i><i></i></span><span class="ssAd"><span></span><small></small></span><span class="mdKutucuk"></span>';
    b.querySelector('.ssAd span').textContent=c(ad);
    b.querySelector('.ssAd small').textContent=c(alt)+(id==='modern'?' · '+c("Renkler Tema'dan değiştirilebilir"):'');
    b.onclick=()=>{ kap.querySelectorAll('.mdTasSec').forEach(x=>x.classList.toggle('secili',x===b)); window.tasarimKur(id); if(sonra) sonra(id); };
    kap.appendChild(b);
  });
}
window.tasarimSecenekleri=tasarimSecenekleri;
function tasarimSec(){
  const ss=$('secimSayfa'); if(!ss) return;
  ss.querySelector('.ssBaslik').textContent=c('Menü tasarımı');
  const l=ss.querySelector('.ssListe'); l.innerHTML='';
  tasarimSecenekleri(l);
  const t=document.createElement('button'); t.type='button'; t.className='ssTamam'; t.textContent=c('Tamam');
  t.onclick=()=>ss.classList.remove('acik'); l.appendChild(t);
  ss.classList.add('acik');
}

/* Tıklamalar */
kabuk.addEventListener('click', e=>{
  const b=e.target.closest('button'); if(!b || !kabuk.contains(b)) return;
  if(b.dataset.sayfa){ sayfa=b.dataset.sayfa; kabuk._sayfaDegisti=true; _kayd=0; ciz(); return; }
  if(b.dataset.tik){ tik(b.dataset.tik); return; }
  if(b.dataset.gecmis!=null){
    const o=(ist().sonOyunlar||[])[+b.dataset.gecmis];
    if(o && o.hamleler && o.hamleler.length && typeof gecmisOyunIncele==='function'){
      const ac=()=>gecmisOyunIncele(o.hamleler, o.renk);
      if(typeof premiumKapi==='function') premiumKapi('analiz', null, ac); else ac();
    } else profilAc();
    return;
  }
  switch(b.dataset.git){
    case 'hucum': if(typeof hucumBaslat==='function') hucumBaslat(); break;
    case 'profil': profilAc(); break;
    case 'arkadas': if(typeof arkadasAc==='function') arkadasAc(); break;
    case 'pano': if(window.panoAc) window.panoAc(); break;
    case 'ekspres': if(window.ayarOnizle){ b.classList.add('mdBekle'); b.textContent=c('Hazırlanıyor…'); window.ayarOnizle('gelis',{mekan:'yilbasi',arena:'gulmasa',ordu:'yilbasi'}).finally(()=>{ b.classList.remove('mdBekle'); b.textContent=c('Önizle'); }); } break;
    case 'kutuphane': if(typeof kutupAc==='function') kutupAc(); break;
    case 'tema': renkSec(); break;
    case 'tasarim': tasarimSec(); break;
    case 'tasarimDegis': tasarimDegistir(); break;
    case 'lisans': { const l=$('lisansEkran'); if(l) l.classList.remove('gizli'); } break;
    case 'gizlilik': if(typeof gizlilikAc==='function') gizlilikAc(); break;
    case 'cikis': if(girisli()){ if(typeof cikisYap==='function') cikisYap(); } else if(typeof girisEkraniAc==='function') girisEkraniAc(); break;
  }
});

/* Android geri tuşu: alt sayfadan ana sayfaya (menü görünürken) */
window.mdGeri=function(){
  if(tasarim()!=='modern' || !menu || menu.classList.contains('gizli')) return false;
  if(sayfa!=='ana'){ sayfa='ana'; kabuk._sayfaDegisti=true; _kayd=0; ciz(); return true; }
  return false;
};

/* Değişiklikleri izle: menü görünürlüğü, profil çubuğu, kart görünürlükleri, sayaç */
let _bekle=0;
const tekrarCiz=()=>{ clearTimeout(_bekle); _bekle=setTimeout(()=>{ if(tasarim()==='modern') ciz(); }, 60); };
try{
  const mo=new MutationObserver(ms=>{ for(const m of ms){ if(kabuk.contains(m.target)) continue; tekrarCiz(); return; } });
  if(menu){
    mo.observe(menu,{attributes:true,attributeFilter:['class']});
    ['profilCubuk','oyunaDonKart','botaDonKart','bilgisayarKart','cvKartSayac','hizliBilgi','dilAcBtn','panoBtn'].forEach(id=>{ const el=$(id); if(el) mo.observe(el,{attributes:true,childList:true,subtree:true,characterData:true}); });
  }
}catch(e){}
document.addEventListener('dilDegisti', tekrarCiz);

/* Tema düğmesi (eski seçici) modern'de renk seçicisini açsın */
try{ const tB=$('temaAcBtn'); if(tB){ const eski=tB.onclick; tB.onclick=e=>{ if(tasarim()==='modern') renkSec(); else if(eski) eski.call(tB,e); }; } }catch(e){}
/* Eski temaKur (klasik seçici) modern'de çağrılırsa renk olarak uygula */
/* (Eski temaKur sarmalanmaz: açılışta da çağrılıyor, modern rengi bozuyordu) */

/* ---------- Süre seçimi: başlıklı gruplar (yalnız Modern; Klasik'te başlıklar CSS ile gizli) ---------- */
const SURE_IK={
  kursun:'<svg viewBox="0 0 24 24"><path d="M14.5 3.5c3 0 6 0 6 0s0 3-1 6l-7 7-5-5 7-7z" fill="#c9a15a"/><path d="M7.5 11.5 4 12l-1 2.5 3.5-.5M12.5 16.5 12 20l-2.5 1 .5-3.5" fill="#a07a3a"/><path d="M6 18l-2.5 2.5" stroke="#e8b64c" stroke-width="1.6" stroke-linecap="round"/></svg>',
  yildirim:'<svg viewBox="0 0 24 24"><path d="M13.5 2.5 5 13.5h6l-1.5 8 8.5-11h-6z" fill="#f5c542"/></svg>',
  hizli:'<svg viewBox="0 0 24 24"><circle cx="12" cy="13.5" r="7.5" fill="none" stroke="#81b64c" stroke-width="2.2"/><path d="M10 2.8h4M12 13.5V9.5" stroke="#81b64c" stroke-width="2.2" stroke-linecap="round"/></svg>',
  suresiz:'<svg viewBox="0 0 24 24"><path d="M12 12c-2-2.6-3.6-3.8-5.3-3.8a3.8 3.8 0 0 0 0 7.6c1.7 0 3.3-1.2 5.3-3.8zm0 0c2 2.6 3.6 3.8 5.3 3.8a3.8 3.8 0 0 0 0-7.6c-1.7 0-3.3 1.2-5.3 3.8z" fill="none" stroke="#9aa7b8" stroke-width="2"/></svg>'};
function sureGrupla(kap, sec, saniye){
  if(!kap || kap.querySelector('.mdSureGrup')) return;
  const grup=b=>{ const v=+b.dataset[saniye?'sure':'dk']*(saniye?1:60), inc=+b.dataset.inc||0;
    if(!v) return 'suresiz'; if(v<180) return 'kursun'; if(v<600) return 'yildirim'; return 'hizli'; };
  const AD={kursun:'Kurşun',yildirim:'Yıldırım',hizli:'Hızlı',suresiz:'Süresiz'};
  let son='';
  [...kap.querySelectorAll(sec)].forEach(b=>{
    const g=grup(b); if(g===son) return; son=g;
    const d=document.createElement('div'); d.className='mdSureGrup'; d.innerHTML=SURE_IK[g]+'<span></span>';
    d.querySelector('span').textContent=c(AD[g]); kap.insertBefore(d,b);
  });
  // kurulumdaki "Süresiz" en başta: kendi grubunda kalsın diye sona taşınmaz, yalnız başlık alır
}
function sureleriKur(){ sureGrupla($('cvSureler'),'.cvSure',false); sureGrupla($('sureler'),'.mod',true); }
sureleriKur();

/* ---------- Öğren: yol haritası (yalnız Modern) ---------- */
function ogrenYolKur(){
  const z=$('ogrenEkran'); if(!z || tasarim()!=='modern') return;
  z.querySelectorAll('.ogDers.sira').forEach(d=>d.setAttribute('data-sonraki', c('Sonraki')));
  z.querySelectorAll('.ogYol').forEach(yol=>{
    const eski=yol.querySelector('.mdYolCizgi'); if(eski) eski.remove();
    const dd=[...yol.querySelectorAll('.ogDers')]; if(dd.length<2) return;
    const yr=yol.getBoundingClientRect();
    const nk=dd.map(d=>{ const b=d.querySelector('b').getBoundingClientRect(); return [b.left+b.width/2-yr.left, b.top+b.height/2-yr.top]; });
    let p='M'+nk[0][0]+' '+nk[0][1];
    for(let i=1;i<nk.length;i++){ const a=nk[i-1], b=nk[i], my=(a[1]+b[1])/2; p+=' C'+a[0]+' '+my+' '+b[0]+' '+my+' '+b[0]+' '+b[1]; }
    const svg=document.createElementNS('http://www.w3.org/2000/svg','svg'); svg.setAttribute('class','mdYolCizgi');
    svg.setAttribute('width',yr.width); svg.setAttribute('height',yr.height);
    svg.innerHTML='<path d="'+p+'"/>'; yol.insertBefore(svg, yol.firstChild);
  });
  if(!z.querySelector('.mdSonrakiDers')){
    const hero=z.querySelector('.ogHero');
    const b=document.createElement('div'); b.className='mdSonrakiDers';
    b.innerHTML='<button type="button" class="mdBtn"></button>';
    const sm=hero && hero.querySelector('.ogHeroM small');
    b.firstChild.textContent=c(sm && /TAMAM/.test(sm.textContent)?'Tekrar et':'Sonraki Ders');
    b.firstChild.onclick=()=>{ if(hero) hero.click(); };
    z.appendChild(b);
  }
}
if(typeof window.ogrenAc==='function'){
  const eskiOgren=window.ogrenAc;
  window.ogrenAc=function(){ const r=eskiOgren.apply(this,arguments); try{ requestAnimationFrame(()=>requestAnimationFrame(ogrenYolKur)); }catch(e){} return r; };
}

/* ---------- Tek dokunuşla tasarım değiştirme ---------- */
function tasarimDegistir(){
  const yeni=tasarim()==='modern'?'klasik':'modern';
  window.tasarimKur(yeni);
  try{ if(typeof kisaBilgi==='function') kisaBilgi(c(yeni==='modern'?'Modern tasarım açıldı':'Klasik tasarım açıldı')); }catch(e){}
}
window.tasarimDegistir=tasarimDegistir;
/* Klasik ana menüde sağ üst köşe tuşu */
const kTus=document.createElement('button'); kTus.type='button'; kTus.id='tasarimBtn'; kTus.innerHTML=IK.degis;
kTus.setAttribute('aria-label', c('Menü tasarımı'));
kTus.onclick=tasarimDegistir;
if(menu) menu.appendChild(kTus);

/* ---------- Güncellemeden sonra ilk girişte tanıtım (bir kez) ---------- */
let _tanitDeneme=0;
function tanitimDene(){
  if(oku('c64_tasarimTanit','')) return;
  if(!menu || menu.classList.contains('gizli')) return;
  const modern=tasarim()==='modern';
  const hedef=modern ? kabuk.querySelector('.mdDegisTus') : kTus;
  const r=hedef && hedef.getBoundingClientRect();
  const ust=r && r.width ? document.elementFromPoint(r.left+r.width/2, r.top+r.height/2) : null;
  const ss=$('secimSayfa');
  if(!ust || !(ust===hedef || hedef.contains(ust)) || (ss && ss.classList.contains('acik'))){
    if(++_tanitDeneme<40) setTimeout(tanitimDene, 1500); return;
  }
  yaz('c64_tasarimTanit','1');
  const pad=8, d=document.createElement('div'); d.id='mdTanit';
  const halka=document.createElement('div'); halka.className='mdTanitHalka';
  halka.style.cssText='left:'+(r.left-pad)+'px;top:'+(r.top-pad)+'px;width:'+(r.width+pad*2)+'px;height:'+(r.height+pad*2)+'px';
  const kutu=document.createElement('div'); kutu.className='mdTanitKutu';
  kutu.innerHTML='<b></b><p></p><div class="mdTanitTus"><button type="button" class="mdTanitHayir"></button><button type="button" class="mdTanitEvet"></button></div>';
  kutu.querySelector('b').textContent=c('Yeni menü tasarımı');
  kutu.querySelector('p').textContent=c('Koyu zemin, yeşil Oyna düğmesi ve alt sekmelerle Modern tasarımı denemek ister misin? Bu tuşla iki tasarım arasında tek dokunuşla geçebilirsin.');
  kutu.querySelector('.mdTanitEvet').textContent=c('Dene');
  kutu.querySelector('.mdTanitHayir').textContent=c('Şimdi değil');
  if(modern){
    kutu.querySelector('p').textContent=c('Bu tuşla Klasik ve Modern menü tasarımı arasında tek dokunuşla geçebilirsin.');
    kutu.querySelector('.mdTanitEvet').textContent=c('Tamam');
    kutu.querySelector('.mdTanitHayir').style.display='none';
  }
  const alt=r.top+r.height+pad+14; kutu.style.top=alt+'px';
  d.appendChild(halka); d.appendChild(kutu); document.body.appendChild(d);
  const ok=document.createElement('i'); ok.className='mdTanitOk'; ok.style.left=Math.min(Math.max(r.left+r.width/2-8, 24), innerWidth-40)+'px'; ok.style.top=(alt-8)+'px'; d.appendChild(ok);
  const kapat=()=>{ d.classList.add('kapan'); setTimeout(()=>d.remove(),250); };
  kutu.querySelector('.mdTanitHayir').onclick=kapat;
  kutu.querySelector('.mdTanitEvet').onclick=()=>{ kapat(); if(tasarim()!=='modern') tasarimDegistir(); };
  halka.onclick=()=>{ kapat(); tasarimDegistir(); };
  d.addEventListener('click', e=>{ if(e.target===d) kapat(); });
}
window.mdTanitimGeri=()=>{ const d=$('mdTanit'); if(d){ d.remove(); return true; } return false; };
try{ new MutationObserver(()=>{ if(!menu.classList.contains('gizli')) setTimeout(tanitimDene, 1800); }).observe(menu,{attributes:true,attributeFilter:['class']}); }catch(e){}
setTimeout(tanitimDene, 2500);

temaOzniteligi();
ciz();
setTimeout(durumRengi, 800);
})();
