/* Chess64 — sunucu işlevleri (Firebase Cloud Functions, Blaze planı).
   oyunIstegiBildir: davetler/{id} oluşunca davet edilen oyuncunun telefonlarına bildirim gönderir
   (uygulama kapalıyken de). Android: Firebase Cloud Messaging. iOS: doğrudan Apple (APNs, .p8 anahtarı).
   Bildirim adresleri oyuncular/{uid}/ozel/bildirim belgesinde: {android:[...], ios:[...], dil:'tr'}.
   Aynı gönderen → aynı alıcı en çok 5 saniyede bir bildirim (çift basma koruması; 28 Kasım 2026'ya kadar 10 dk). */
const { onDocumentCreated, onDocumentWritten } = require('firebase-functions/v2/firestore');
const { onCall, HttpsError } = require('firebase-functions/v2/https');
const { defineSecret } = require('firebase-functions/params');
const logger = require('firebase-functions/logger');
const admin = require('firebase-admin');
const http2 = require('http2');
const crypto = require('crypto');

admin.initializeApp();
const db = admin.firestore();

const APNS_ANAHTAR = defineSecret('APNS_ANAHTAR');       // .p8 dosyasının içeriği
const APNS_ANAHTAR_ID = 'AQKFN55HZS';   // Key ID (gizli değil): Apple Developer → Keys → "Ucuzcum Push" (takım geneli)
const APPLE_TAKIM = 'PSZ843QLH4';
const PAKET = 'com.emre.sahdustu';
const SINIR_MS = 10 * 60 * 1000;   // bildirimin geçerlilik süresi (davet ömrü)
/* 28 Kasım 2026 (sahibin isteği): davet sıklığı sınırsız; yalnız çift basmaya karşı 5 sn (eskiden 10 dk) */
const BILDIRIM_ARA_MS = 5 * 1000;

const METIN = {
  tr: { b: 'Oyun isteği', g: (ad, s) => `${ad} seni oyuna davet ediyor (${s})` },
  en: { b: 'Game request', g: (ad, s) => `${ad} invites you to a game (${s})` },
  ru: { b: 'Приглашение в игру', g: (ad, s) => `${ad} приглашает вас сыграть (${s})` },
  ar: { b: 'طلب لعب', g: (ad, s) => `${ad} يدعوك إلى مباراة (${s})` },
  fr: { b: 'Demande de partie', g: (ad, s) => `${ad} vous invite à jouer (${s})` },
  de: { b: 'Spielanfrage', g: (ad, s) => `${ad} lädt dich zu einer Partie ein (${s})` },
  it: { b: 'Richiesta di partita', g: (ad, s) => `${ad} ti invita a giocare (${s})` },
  zh: { b: '对局邀请', g: (ad, s) => `${ad} 邀请你下棋（${s}）` },
};

function sureMetni(d) {
  const dk = +(d.sure != null ? d.sure : 3), inc = +(d.inc || 0);
  return dk > 0 ? `${dk}+${inc}` : '∞';
}

/* ---- APNs (Apple) ---- */
let apnsJwt = null, apnsJwtZaman = 0;
function apnsJetonu(anahtar, anahtarId) {
  if (apnsJwt && Date.now() - apnsJwtZaman < 40 * 60 * 1000) return apnsJwt;
  const b64 = o => Buffer.from(JSON.stringify(o)).toString('base64url');
  const govde = b64({ alg: 'ES256', kid: anahtarId }) + '.' + b64({ iss: APPLE_TAKIM, iat: Math.floor(Date.now() / 1000) });
  const imza = crypto.sign('sha256', Buffer.from(govde), { key: anahtar, dsaEncoding: 'ieee-p1363' }).toString('base64url');
  apnsJwt = govde + '.' + imza; apnsJwtZaman = Date.now();
  return apnsJwt;
}
function apnsGonder(istemci, jwt, cihaz, yuk) {
  return new Promise(coz => {
    const istek = istemci.request({
      ':method': 'POST', ':path': '/3/device/' + cihaz,
      authorization: 'bearer ' + jwt, 'apns-topic': PAKET, 'apns-push-type': 'alert',
      'apns-priority': '10', 'apns-expiration': String(Math.floor((Date.now() + SINIR_MS) / 1000)),
    });
    let durum = 0, cevap = '';
    istek.on('response', h => { durum = h[':status']; });
    istek.on('data', p => { cevap += p; });
    istek.on('end', () => coz({ durum, cevap }));
    istek.on('error', e => coz({ durum: 0, cevap: String(e) }));
    istek.end(JSON.stringify(yuk));
  });
}

/* Alıcının seçtiği bildirim saatleri (22 Kasım 2026): k.saat {tur:'tum'|'gunduz'|'ozel', bas, bit} alıcının YEREL saati,
   k.tz dakika (uygulama yazar; yoksa Türkiye +180). Seçim hiç yapılmadıysa varsayılan gündüz 08:00-22:00.
   bas > bit ise gece aşan aralık (ör. 20-02); bas == bit tüm gün sayılır. */
function saatUygun(k) {
  const s = (k && k.saat) || { tur: 'gunduz' };
  if (s.tur === 'tum') return true;
  const bas = s.tur === 'ozel' ? Number(s.bas) : 8, bit = s.tur === 'ozel' ? Number(s.bit) : 22;
  if (!Number.isFinite(bas) || !Number.isFinite(bit) || bas === bit) return true;
  const tz = Number.isFinite(Number(k.tz)) ? Number(k.tz) : 180;
  const yerel = new Date(Date.now() + tz * 60000).getUTCHours();
  return bas < bit ? (yerel >= bas && yerel < bit) : (yerel >= bas || yerel < bit);
}

exports.oyunIstegiBildir = onDocumentCreated(
  { document: 'davetler/{davetId}', region: 'europe-west1', secrets: [APNS_ANAHTAR] },
  async (olay) => {
    const d = olay.data && olay.data.data();
    if (!d || !d.hedef || !d.gonderen || d.hedef === d.gonderen) return;

    // Önce adres: alıcının adresi yoksa gönderilecek bir şey yok, sınır da sayılmaz
    const kayit = await db.doc(`oyuncular/${d.hedef}/ozel/bildirim`).get();
    if (!kayit.exists) { logger.info('adres yok: alıcı bildirim adresi kaydetmemiş', { hedef: d.hedef }); return; }
    const k = kayit.data() || {};
    if (!(k.android || []).length && !(k.ios || []).length) { logger.info('adres yok: liste boş', { hedef: d.hedef }); return; }
    if (k.davetKapali) { logger.info('alıcı maç isteği bildirimlerini kapatmış', { hedef: d.hedef }); return; }
    if (!saatUygun(k)) { logger.info('alıcının bildirim saatleri dışında', { hedef: d.hedef }); return; }

    // Sunucu tarafı sınır: aynı gönderen → aynı alıcı 5 sn'de bir (yalnız gerçekten gönderilecekse sayılır)
    const sinirRef = db.collection('bildirimSinir').doc(d.hedef + '_' + d.gonderen);
    const gec = await db.runTransaction(async tx => {
      const s = await tx.get(sinirRef);
      if (s.exists && Date.now() - (s.get('ts') || 0) < BILDIRIM_ARA_MS) return false;
      tx.set(sinirRef, { ts: Date.now() });
      return true;
    });
    if (!gec) { logger.info('sınır: bildirim atlandı', olay.params.davetId); return; }
    logger.info('gönderiliyor', { hedef: d.hedef, android: (k.android || []).length, ios: (k.ios || []).length, dil: k.dil });
    const m = METIN[k.dil] || METIN.en;
    const ad = String(d.ad || 'Chess64').slice(0, 30);
    const baslik = m.b, govde = m.g(ad, sureMetni(d));
    const silinecek = { android: [], ios: [] };

    // Android (FCM)
    const android = (k.android || []).filter(Boolean);
    if (android.length) {
      const sonuc = await admin.messaging().sendEachForMulticast({
        tokens: android,
        notification: { title: baslik, body: govde },
        data: { tur: 'davet', davet: olay.params.davetId },
        android: { priority: 'high', ttl: SINIR_MS, notification: { channelId: 'davet_ses', tag: 'davet_' + d.gonderen } },
      });
      logger.info('FCM sonuç', { basarili: sonuc.successCount, hatali: sonuc.failureCount,
        hatalar: sonuc.responses.filter(x => x.error).map(x => x.error.code) });
      sonuc.responses.forEach((r, i) => {
        const kod = r.error && r.error.code;
        if (kod === 'messaging/registration-token-not-registered' || kod === 'messaging/invalid-registration-token')
          silinecek.android.push(android[i]);
      });
    }

    // iOS (APNs)
    const ios = (k.ios || []).filter(Boolean);
    if (ios.length) {
      const anahtar = APNS_ANAHTAR.value(), anahtarId = APNS_ANAHTAR_ID;
      if (anahtar && anahtarId) {
        const istemci = http2.connect('https://api.push.apple.com');
        try {
          const jwt = apnsJetonu(anahtar, anahtarId);
          const yuk = { aps: { alert: { title: baslik, body: govde }, sound: 'ses_davet.wav', 'thread-id': 'davet' }, tur: 'davet', davet: olay.params.davetId };
          for (const cihaz of ios) {
            const r = await apnsGonder(istemci, jwt, cihaz, yuk);
            if (r.durum === 410 || (r.durum === 400 && /BadDeviceToken/.test(r.cevap))) silinecek.ios.push(cihaz);
            else if (r.durum !== 200) logger.warn('APNs', r.durum, r.cevap);
            else logger.info('APNs gönderildi');
          }
        } finally { istemci.close(); }
      }
    }

    if (silinecek.android.length || silinecek.ios.length) {
      const g = {};
      if (silinecek.android.length) g.android = admin.firestore.FieldValue.arrayRemove(...silinecek.android);
      if (silinecek.ios.length) g.ios = admin.firestore.FieldValue.arrayRemove(...silinecek.ios);
      await kayit.ref.update(g).catch(() => {});
    }
  });

/* ---- "X şu an çevrimiçi" (Kasım 2026, sahibin isteği) ----
   Bir oyuncu en az 30 dakika sonra yeniden çevrimiçi olunca, lobideki çevrimdışı oyunculara haber verilir.
   22 Kasım 2026 (sahibin isteği): alıcıya "günde 1" sınırı ve sabit gece yasağı kaldırıldı; her gelişte haber verilir,
   ama yalnız alıcının seçtiği saatlerde (saatUygun: tüm gün / 08-22 / özel). Aynı oyuncu en erken 30 dk arayla duyurulur.
   Lobide gizli olan duyurulmaz. Alıcı Ayarlar'dan kapatabilir (oyuncular/{uid}/ozel/bildirim.cvKapali). */
const CV_METIN = {
  tr: { b: (ad) => `${ad} şu an çevrimiçi`, g: 'Hemen oyun isteği gönder!' },
  en: { b: (ad) => `${ad} is online now`, g: 'Send a game request!' },
  ru: { b: (ad) => `${ad} сейчас в сети`, g: 'Пригласите на партию!' },
  ar: { b: (ad) => `${ad} متصل الآن`, g: 'أرسل طلب لعب الآن!' },
  fr: { b: (ad) => `${ad} est en ligne`, g: 'Proposez-lui une partie !' },
  de: { b: (ad) => `${ad} ist jetzt online`, g: 'Sende eine Spielanfrage!' },
  it: { b: (ad) => `${ad} è online ora`, g: 'Invia una richiesta di partita!' },
  zh: { b: (ad) => `${ad} 现在在线`, g: '马上发起对局邀请！' },
};
const YOKLUK_MS = 30 * 60 * 1000, DUYURU_MS = 30 * 60 * 1000, CEVRIMICI_MS = 5 * 60 * 1000;
const msAl = (s) => { const t = s && s.exists ? s.get('ts') : null; return t && t.toMillis ? t.toMillis() : 0; };

exports.cevrimiciBildir = onDocumentWritten(
  { document: 'cevrimici/{uid}', region: 'europe-west1', secrets: [APNS_ANAHTAR] },
  async (olay) => {
    const once = msAl(olay.data.before), simdi = msAl(olay.data.after);
    if (!simdi || simdi - once < YOKLUK_MS) return;          // 2 dakikalık kalp atışı: yeni gelmiş değil
    const uid = olay.params.uid;
    const prof = await db.doc(`oyuncular/${uid}`).get();
    if (!prof.exists || prof.get('lobiGizli')) return;
    const ad = String(prof.get('kullaniciAdi') || '').slice(0, 30);
    if (!ad) return;

    const sinirRef = db.collection('bildirimSinir').doc('cvG_' + uid);
    const gec = await db.runTransaction(async tx => {
      const s = await tx.get(sinirRef);
      if (s.exists && Date.now() - (s.get('ts') || 0) < DUYURU_MS) return false;
      tx.set(sinirRef, { ts: Date.now() });
      return true;
    });
    if (!gec) return;

    // Alıcılar: lobideki son 60 oyuncudan şu an çevrimdışı olanlar
    const lobi = await db.collection('cevrimici').orderBy('ts', 'desc').limit(60).get();
    const adaylar = lobi.docs.filter(d => d.id !== uid && Date.now() - msAl(d) > CEVRIMICI_MS).map(d => d.id);
    if (!adaylar.length) return;
    const kayitlar = await db.getAll(...adaylar.map(a => db.doc(`oyuncular/${a}/ozel/bildirim`)));
    const hedefler = [];
    adaylar.forEach((a, i) => {
      const k = kayitlar[i].exists ? kayitlar[i].data() : null;
      if (!k || k.cvKapali || (!(k.android || []).length && !(k.ios || []).length)) return;
      if (!saatUygun(k)) return;
      hedefler.push({ uid: a, k, ref: kayitlar[i].ref });
    });
    if (!hedefler.length) return;
    logger.info('çevrimiçi duyurusu', { uid, alici: hedefler.length });

    let istemci = null, jwt = null;
    try {
      for (const h of hedefler) {
        const m = CV_METIN[h.k.dil] || CV_METIN.en;
        const baslik = m.b(ad), govde = m.g;
        const silinecek = { android: [], ios: [] };
        const android = (h.k.android || []).filter(Boolean);
        if (android.length) {
          const sonuc = await admin.messaging().sendEachForMulticast({
            tokens: android, notification: { title: baslik, body: govde }, data: { tur: 'cevrimici', uid },
            android: { priority: 'normal', ttl: YOKLUK_MS, notification: { channelId: 'cevrimici', tag: 'cevrimici' } },
          });
          sonuc.responses.forEach((r, i) => {
            const kod = r.error && r.error.code;
            if (kod === 'messaging/registration-token-not-registered' || kod === 'messaging/invalid-registration-token') silinecek.android.push(android[i]);
          });
        }
        const ios = (h.k.ios || []).filter(Boolean);
        if (ios.length && APNS_ANAHTAR.value()) {
          if (!istemci) { istemci = http2.connect('https://api.push.apple.com'); jwt = apnsJetonu(APNS_ANAHTAR.value(), APNS_ANAHTAR_ID); }
          const yuk = { aps: { alert: { title: baslik, body: govde }, sound: 'ses_genel.wav', 'thread-id': 'cevrimici' }, tur: 'cevrimici', uid };
          for (const cihaz of ios) {
            const r = await apnsGonder(istemci, jwt, cihaz, yuk);
            if (r.durum === 410 || (r.durum === 400 && /BadDeviceToken/.test(r.cevap))) silinecek.ios.push(cihaz);
            else if (r.durum !== 200) logger.warn('APNs', r.durum, r.cevap);
          }
        }
        if (silinecek.android.length || silinecek.ios.length) {
          const g = {};
          if (silinecek.android.length) g.android = admin.firestore.FieldValue.arrayRemove(...silinecek.android);
          if (silinecek.ios.length) g.ios = admin.firestore.FieldValue.arrayRemove(...silinecek.ios);
          await h.ref.update(g).catch(() => {});
        }
      }
    } finally { if (istemci) istemci.close(); }
  });

/* ---- Tarayıcıya QR ile giriş (Kasım 2026) ----
   qrBaslat: tarayıcı tek kullanımlık kod alır. qrOnayla: giriş yapmış telefon kodu onaylar.
   qrAl: tarayıcı, yalnız kendisinin bildiği "gizli" ile oturum anahtarını alır; kod bir kez kullanılır, 2 dakika geçerlidir.
   qrGiris koleksiyonuna istemciden erişim yoktur (kurallarda izin yok); yalnız sunucu okur/yazar. */
const QR_OMUR = 2 * 60 * 1000;
const qrKimlikGecerli = (id) => typeof id === 'string' && /^[0-9a-f]{32}$/.test(id);

exports.qrBaslat = onCall({ region: 'europe-west1', maxInstances: 5 }, async () => {
  const id = crypto.randomBytes(16).toString('hex'), gizli = crypto.randomBytes(24).toString('hex');
  await db.collection('qrGiris').doc(id).set({ gizli, ts: Date.now(), durum: 'bekliyor' });
  const eski = await db.collection('qrGiris').where('ts', '<', Date.now() - 10 * 60 * 1000).limit(20).get();
  if (!eski.empty) { const b = db.batch(); eski.forEach(d => b.delete(d.ref)); await b.commit(); }
  return { id, gizli, omur: QR_OMUR };
});

exports.qrOnayla = onCall({ region: 'europe-west1', maxInstances: 5 }, async (istek) => {
  if (!istek.auth) throw new HttpsError('unauthenticated', 'giris gerekli');
  const id = istek.data && istek.data.id;
  if (!qrKimlikGecerli(id)) throw new HttpsError('invalid-argument', 'gecersiz kod');
  const ref = db.collection('qrGiris').doc(id);
  await db.runTransaction(async tx => {
    const d = await tx.get(ref);
    if (!d.exists || d.get('durum') !== 'bekliyor' || Date.now() - d.get('ts') > QR_OMUR) throw new HttpsError('failed-precondition', 'kodun suresi doldu');
    tx.update(ref, { durum: 'onay', uid: istek.auth.uid });
  });
  return { tamam: true };
});

exports.qrAl = onCall({ region: 'europe-west1', maxInstances: 10, serviceAccount: 'firebase-adminsdk-fbsvc@chess64-c6ff1.iam.gserviceaccount.com' }, async (istek) => {
  const id = istek.data && istek.data.id, gizli = istek.data && istek.data.gizli;
  if (!qrKimlikGecerli(id) || typeof gizli !== 'string') throw new HttpsError('invalid-argument', 'gecersiz');
  const ref = db.collection('qrGiris').doc(id), d = await ref.get();
  if (!d.exists || d.get('gizli') !== gizli || Date.now() - d.get('ts') > QR_OMUR) return { durum: 'bitti' };
  if (d.get('durum') !== 'onay') return { durum: 'bekliyor' };
  const token = await admin.auth().createCustomToken(d.get('uid'));
  await ref.delete();
  return { durum: 'tamam', token };
});

/* ===================== BOT OYUNCULAR (28 Kasım 2026, sahibin kararı) =====================
   10 bot oyuncu oyuncular/{uid} kayıtlarıyla var olur (giriş yapılan hesap değildir). Oyunu oyuncunun telefonu
   botun yerine oynatır; maç bitince istemci botSonuc/{oda} yazar, botSonucIsle botun puanını gerçek oyuncu gibi
   işler (oyun başına bir kez: oyunlar/{oda}/sayim/{botUid}). botNabiz 2 saatte bir kayıtları kurar ve botların
   başkalarıyla da oynuyormuş gibi görünmesi için puanlarını hedef güçlerine doğru küçük adımlarla kaydırır.
   Hepsini kaldırmak: BOTLAR listesini boşalt, iki işlevi sil, oyuncular'daki bu kayıtları sil (bot:true). */
const { onSchedule } = require('firebase-functions/v2/scheduler');
const BOTLAR = [
  { uid: 'gKby1KpvP1cllle2yyqOTjuaU343', ad: "qaraambar", ulke: 'TR', avatar: '♜', guc: 1250 },
  { uid: 'EC2bvpCyBSZx59W32Z0ooxaSk2jI', ad: "darkknight", ulke: 'TR', avatar: '♞', guc: 1550 },
  { uid: '5wIJiebWGs6TronqXK45uEb0rWtr', ad: "foxxmulder", ulke: 'TR', avatar: '♝', guc: 1100 },
  { uid: 'SGP67meK3aDejqAPrOvFI05dOAmX', ad: "Heisennberg", ulke: 'DE', avatar: '♚', guc: 1800 },
  { uid: '1dv4rVR8vM8SDhPkLlcQrjKcT6lE', ad: "trueelove", ulke: 'US', avatar: '♛', guc: 950 },
  { uid: '08W65AfcqyGv35zJTrvuz5Avc2ef', ad: "realcastle", ulke: 'ES', avatar: '♜', guc: 1650 },
  { uid: 'KDIdhweMXKkAP0HJVn9XOwgTEeyM', ad: "leooomate", ulke: 'BR', avatar: '♟', guc: 1350 },
  { uid: '10g8KGZxxvgCwimpvopKVGQ5q70c', ad: "icecream", ulke: 'IT', avatar: '♕', guc: 1000 },
  { uid: 'umAJGzNzkfKLW1bRVJG7m6ZpMKzR', ad: "malatyalıı", ulke: 'TR', avatar: '⚔', guc: 1450 },
  { uid: 'AuASIQXz8SubhMxLBeMDB7O0c8pf', ad: "statics", ulke: 'GB', avatar: '♗', guc: 2000 },
  { uid: 'hUljJig0bF5CRHzGw0xjzTBR0dJs', ad: "kocabeyy", ulke: 'TR', avatar: '♜', guc: 1200 },
  { uid: 'bHCc4emaXKBZRVX1s0zFOZmBHk3U', ad: "mrtcn34", ulke: 'TR', avatar: '♞', guc: 1500 },
  { uid: '0mBBNNiawVaSSrPJJ4UwWUyvTqSn', ad: "zeyno.d4", ulke: 'TR', avatar: '♛', guc: 1050 },
  { uid: 'ev5W9EEl7WwGO2RM8veOXHbN7pno', ad: "umutpiyon", ulke: 'TR', avatar: '♟', guc: 1300 },
  { uid: 'sjyELSIUKgO8ph64nEULD68tKSO9', ad: "srhtkale", ulke: 'TR', avatar: '♜', guc: 1700 },
  { uid: 'rAwWdZ3c0kiIDDmo6nPvjFT1eqRU', ad: "efsanefil", ulke: 'TR', avatar: '♝', guc: 900 },
  { uid: 'oE99NZeUurpwXU9c350kLLGjY0SD', ad: "elif_e4", ulke: 'TR', avatar: '♕', guc: 1150 },
  { uid: 'NctnBdFxRiQsNWgYMGUfTflZz9D8', ad: "lena_rook", ulke: 'DE', avatar: '♜', guc: 1600 },
  { uid: 'NiEJyIPNhQakFEDVOqOSikyjH1Kc', ad: "pawnstorm88", ulke: 'US', avatar: '♟', guc: 1400 },
  { uid: 'LLMjjg8A4IU7dJJ7U2HJCqZdH9sA', ad: "sasha_v", ulke: 'RU', avatar: '♚', guc: 1900 },
  { uid: 'UFVZQdJnwGnBm0ssWNE95sppcmsd', ad: "ilkinn", ulke: 'AZ', avatar: '♞', guc: 1350 },
  { uid: 'Al1lQP82ZgXyegsfuKUfRC3VTgep', ad: "rafa_e5", ulke: 'BR', avatar: '♟', guc: 1250 },
  { uid: 'tS7nWhMezuGxOTWjGyqJDnqCzdZy', ad: "elalfil", ulke: 'ES', avatar: '♝', guc: 1550 },
  { uid: 'bfjLtHRacUwAPqVQd6hYRNMnaGBX', ad: "mathiss", ulke: 'FR', avatar: '♞', guc: 1100 },
  { uid: 'KPkRFWTYtZeHlCmdF4TrixHwjouW', ad: "arjun_k7", ulke: 'IN', avatar: '♚', guc: 2100 },
  { uid: 'xCToeGPp2TLYqEYkqesZ0KYgV7Bs', ad: "budi_catur", ulke: 'ID', avatar: '♟', guc: 980 },
  { uid: 'wUQ08fL1PPhJ1V2O9vHarNGWrpVg', ad: "omarnasr_", ulke: 'EG', avatar: '♜', guc: 1450 },
  { uid: 'CsSW2aOjGMxApmZxKvk6c1zN3bQ9', ad: "rezaaa", ulke: 'IR', avatar: '♝', guc: 1750 },
  { uid: 'Xct96L2dTUJDJNrqaDCUPIdFJX6j', ad: "kacper_h", ulke: 'PL', avatar: '♞', guc: 1320 },
  { uid: '0m8A7ScKWWx6bE7ocCWkpzdkAnZP', ad: "jeroenv", ulke: 'NL', avatar: '♗', guc: 1600 },
];
/* Bot fotoğrafları (5 Aralık 2026): Unsplash lisanslı, yüzsüz görseller; 256×256 JPEG, gerçek oyuncu yüklemesiyle aynı biçim */
const BOT_FOTO = require('./bot-foto.json');
const botBul = uid => BOTLAR.find(b => b.uid === uid);

/* İstemcideki haftaId ile birebir aynı: hafta pazar 00:00'da (Türkiye saati) başlar */
function haftaId() {
  const tr = new Date(Date.now() + 3 * 3600000);
  const pazar = new Date(Date.UTC(tr.getUTCFullYear(), tr.getUTCMonth(), tr.getUTCDate() - tr.getUTCDay()));
  const d = new Date(pazar.getTime() + 86400000);
  const t = new Date(Date.UTC(d.getUTCFullYear(), d.getUTCMonth(), d.getUTCDate()));
  const gun = (t.getUTCDay() + 6) % 7;
  t.setUTCDate(t.getUTCDate() - gun + 3);
  const ilk = new Date(Date.UTC(t.getUTCFullYear(), 0, 4));
  const hafta = 1 + Math.round(((t - ilk) / 86400000 - 3 + ((ilk.getUTCDay() + 6) % 7)) / 7);
  return t.getUTCFullYear() + '_' + (hafta < 10 ? '0' : '') + hafta;
}

/* OYUN GEÇMİŞİ (28 Kasım 2026, sahibin isteği): profilde "SON OYUNLAR" görünsün. Kayıt biçimi uygulamadakiyle aynı:
   {sonuc:'G'|'B'|'M', renk:'w'|'b', hamle, tarih, rk:'o', rAd, rUid}. Gerçek maçlarda rakip gerçek oyuncu; botNabiz'in
   "başka oyuncularla" maçlarında rakip adı aşağıdaki havuzdan (gerçek kişi adı değil, takma ad gibi). En fazla 20 kayıt. */
const RAKIP_HAVUZ = ['kral_06', 'satrancsever', 'mehmet1903', 'aysek', 'deniz34', 'emirhan_x', 'burak.tr', 'zeynepchess',
  'kaanmate', 'ali_rook', 'selin44', 'mert.b', 'ozan_knight', 'elifpiyon', 'yusuf35', 'tunahan61', 'berkay_07', 'irem.s',
  'cem_d4', 'efe1453', 'pawnstorm', 'nightowl88', 'luca_it', 'max.de', 'knightrider7', 'gambitboy', 'sicilian_k', 'ruy_lopez22',
  'blitzqueen', 'e4e5', 'ahmet.k', 'hakan_61', 'oguz.chess', 'yasin16', 'busra_m', 'canberk', 'umut_42', 'kerem.ss'];
const rastgeleRakip = () => RAKIP_HAVUZ[Math.floor(Math.random() * RAKIP_HAVUZ.length)];
function gecmiseEkle(p, kayit) {
  const l = Array.isArray(p.sonOyunlar) ? p.sonOyunlar.slice() : [];
  l.unshift(kayit);
  return l.slice(0, 20);
}
const harf = g => g === 1 ? 'G' : (g === 0.5 ? 'B' : 'M');
function seriYaz(p, gercek) {
  const anlik = gercek === 1 ? (p.anlikSeri || 0) + 1 : 0;
  return { anlikSeri: anlik, enIyiSeri: Math.max(p.enIyiSeri || 0, anlik) };
}

/* Bir sonucu bot kaydına işler (gercek: 1 kazandı, 0.5 berabere, 0 kaybetti) */
function sonucYaz(p, gercek, rakipPuan) {
  const eski = p.puan || 800;
  const beklenen = 1 / (1 + Math.pow(10, (rakipPuan - eski) / 400));
  const yeni = Math.max(100, eski + Math.round(24 * (gercek - beklenen)));
  const fark = yeni - eski;
  const h = haftaId(), alan = 'hp_' + h;
  const yaz = { puan: yeni, haftaId: h, haftaAlan: alan, [alan]: (p.haftaId === h ? (p[alan] || 0) : 0) + Math.max(0, fark),
    oyun: (p.oyun || 0) + 1 };
  if (gercek === 1) yaz.galibiyet = (p.galibiyet || 0) + 1;
  else if (gercek === 0) yaz.maglubiyet = (p.maglubiyet || 0) + 1;
  else yaz.beraberlik = (p.beraberlik || 0) + 1;
  return yaz;
}

exports.botSonucIsle = onDocumentCreated(
  { document: 'botSonuc/{oda}', region: 'europe-west1', maxInstances: 5 },
  async (olay) => {
    const oda = olay.params.oda;
    const o = await db.collection('oyunlar').doc(oda).get();
    if (!o.exists) return;
    const v = o.data() || {};
    if (v.durum !== 'bitti') return;
    const renk = botBul(v.beyaz) ? 'w' : (botBul(v.siyah) ? 'b' : null);
    if (!renk) return;
    const botUid = renk === 'w' ? v.beyaz : v.siyah;
    if ((v.hamleSayi || 0) < 2 && v.sonucTip !== 'berabere') return;   // iptal sayılan oyun
    const gercek = v.kazanan == null ? 0.5 : (v.kazanan === renk ? 1 : 0);
    const rakipPuan = (renk === 'w' ? v.siyahPuan : v.beyazPuan) || 800;
    const sayimRef = db.collection('oyunlar').doc(oda).collection('sayim').doc(botUid);
    const profRef = db.collection('oyuncular').doc(botUid);
    await db.runTransaction(async tx => {
      const s = await tx.get(sayimRef);
      if (s.exists) return;
      const p = (await tx.get(profRef)).data() || {};
      tx.set(sayimRef, { t: Date.now() });
      const y = Object.assign(sonucYaz(p, gercek, rakipPuan), seriYaz(p, gercek));
      y.sonOyunlar = gecmiseEkle(p, { sonuc: harf(gercek), renk, hamle: Math.ceil((v.hamleSayi || 0) / 2), tarih: Date.now(),
        rk: 'o', rAd: String((renk === 'w' ? v.siyahAd : v.beyazAd) || 'Oyuncu').slice(0, 30), rUid: (renk === 'w' ? v.siyah : v.beyaz) || '' });
      tx.set(profRef, y, { merge: true });
    });
    logger.info('bot sonucu işlendi', { oda, bot: botUid, gercek });
  });

exports.botNabiz = onSchedule({ schedule: 'every 120 minutes', region: 'europe-west1', timeZone: 'Europe/Istanbul' }, async () => {
  for (const b of BOTLAR) {
    const ref = db.collection('oyuncular').doc(b.uid);
    /* 14 Aralık 2026 (sahibin isteği): botlar arkadaşlık isteğini reddeder; 20 dk–2 sa arası rastgele bekleyip siler.
       Silinince arkadasIstegiSilindi gönderene "reddetti" bildirimi yollar. */
    try {
      const ist = await ref.collection('istekler').limit(50).get();
      for (const d of ist.docs) {
        const ts = Number(d.get('ts')) || 0;
        if (Date.now() - ts > (20 + Math.random() * 100) * 60000) await d.ref.delete();
      }
    } catch (e) { logger.warn('bot istek reddi', e.message); }
    const snap = await ref.get();
    let p;
    if (!snap.exists) {
      // Yeni bot: kaydı kur ve aynı turda başlangıç geçmişine geç (lobide 0 maçla görünmesin)
      p = { kullaniciAdi: b.ad, ulke: b.ulke, avatar: b.avatar, puan: 800, oyun: 0, galibiyet: 0, beraberlik: 0,
        maglubiyet: 0, lobiGizli: false, bot: true, olusturma: Date.now(), avatarFoto: BOT_FOTO[b.uid] || null };
      await ref.set(p);
    } else p = snap.data() || {};
    if (!p.avatarFoto && BOT_FOTO[b.uid]) await ref.set({ avatarFoto: BOT_FOTO[b.uid] }, { merge: true });
    // Geçmişi hiç olmayan bota bir kez geçmiş: son birkaç güne yayılmış, puanı değiştirmeyen dengeli maçlar
    if (!Array.isArray(p.sonOyunlar) || p.sonOyunlar.length < 3) {
      const n = 8 + Math.floor(Math.random() * 8);
      const l = Array.isArray(p.sonOyunlar) ? p.sonOyunlar.slice() : [];
      let g = 0, m = 0, bb = 0;
      for (let i = 0; i < n; i++) {
        const r = Math.random(), sn = r < 0.46 ? 'G' : (r < 0.54 ? 'B' : 'M');
        if (sn === 'G') g++; else if (sn === 'B') bb++; else m++;
        l.push({ sonuc: sn, renk: Math.random() < 0.5 ? 'w' : 'b', hamle: 18 + Math.floor(Math.random() * 45),
          tarih: Date.now() - (i + 1) * (3 + Math.random() * 7) * 3600000, rk: 'o', rAd: rastgeleRakip(), rUid: '' });
      }
      l.sort((a, b) => b.tarih - a.tarih);
      await ref.set({ sonOyunlar: l.slice(0, 20), oyun: (p.oyun || 0) + n, galibiyet: (p.galibiyet || 0) + g,
        beraberlik: (p.beraberlik || 0) + bb, maglubiyet: (p.maglubiyet || 0) + m,
        enIyiSeri: Math.max(p.enIyiSeri || 0, 2 + Math.floor(Math.random() * 4)) }, { merge: true });
      continue;
    }
    // Her turda yaklaşık yarı olasılıkla 1–2 "başka oyuncuyla" maç: hedef gücüne doğru eğilimli sonuç
    if (Math.random() < 0.5) continue;
    let yaz = {}, q = Object.assign({}, p);
    const mac = 1 + (Math.random() < 0.35 ? 1 : 0);
    for (let i = 0; i < mac; i++) {
      const rakip = Math.round((q.puan || 800) + (Math.random() - 0.5) * 260);
      const kazanmaOlas = 1 / (1 + Math.pow(10, (rakip - b.guc) / 400));
      const r = Math.random();
      const gercek = r < kazanmaOlas * 0.9 ? 1 : (r < kazanmaOlas * 0.9 + 0.1 ? 0.5 : 0);
      const y = Object.assign(sonucYaz(q, gercek, rakip), seriYaz(q, gercek));
      y.sonOyunlar = gecmiseEkle(q, { sonuc: harf(gercek), renk: Math.random() < 0.5 ? 'w' : 'b', hamle: 18 + Math.floor(Math.random() * 45),
        tarih: Date.now() - Math.floor(Math.random() * 100) * 60000, rk: 'o', rAd: rastgeleRakip(), rUid: '' });
      q = Object.assign(q, y); yaz = Object.assign(yaz, y);
    }
    await ref.set(yaz, { merge: true });
  }
});

/* ---- ARKADAŞLIK İSTEĞİ ve RET BİLDİRİMLERİ (14 Aralık 2026, sahibin isteği) ----
   arkadasIstegiBildir: oyuncular/{uid}/istekler/{gonderen} oluşunca alıcıya "X sana arkadaşlık isteği gönderdi".
   arkadasIstegiSilindi: istek silinince, kabul edilmediyse (arkadaşlar listesinde yok), engellenmediyse ve hesap
     silinmediyse gönderene "X arkadaşlık isteğini reddetti". Botların reddi de buradan geçer (botNabiz isteği siler).
   oyunIstegiSilindi: davet silindiğinde oda hâlâ "bekliyor" ve boşsa (kimse katılmadı, gönderen iptal etmedi)
     gönderene "X oyun isteğini reddetti".
   Uygulama açıkken bu bildirimler gösterilmez (Android onMessageReceived boş, iOS willPresent []): oyun içi pencere yeter.
   Alıcının bildirim saatlerine (saatUygun) uyulur. Android kanalı: istek → davet_ses, ret → cevrimici (yeni kanal yok). */
const { onDocumentDeleted } = require('firebase-functions/v2/firestore');
const ARK_METIN = {
  tr: { b: 'Arkadaşlık isteği', g: ad => `${ad} sana arkadaşlık isteği gönderdi` },
  en: { b: 'Friend request', g: ad => `${ad} sent you a friend request` },
  ru: { b: 'Запрос в друзья', g: ad => `${ad} хочет добавить вас в друзья` },
  ar: { b: 'طلب صداقة', g: ad => `أرسل إليك ${ad} طلب صداقة` },
  fr: { b: 'Demande d\'ami', g: ad => `${ad} vous a envoyé une demande d'ami` },
  de: { b: 'Freundschaftsanfrage', g: ad => `${ad} hat dir eine Freundschaftsanfrage gesendet` },
  it: { b: 'Richiesta di amicizia', g: ad => `${ad} ti ha inviato una richiesta di amicizia` },
  zh: { b: '好友请求', g: ad => `${ad} 向你发送了好友请求` },
};
const ARK_RET_METIN = {
  tr: { b: 'Arkadaşlık isteği', g: ad => `${ad} arkadaşlık isteğini reddetti` },
  en: { b: 'Friend request', g: ad => `${ad} declined your friend request` },
  ru: { b: 'Запрос в друзья', g: ad => `${ad} отклонил(а) ваш запрос в друзья` },
  ar: { b: 'طلب صداقة', g: ad => `رفض ${ad} طلب صداقتك` },
  fr: { b: 'Demande d\'ami', g: ad => `${ad} a refusé votre demande d'ami` },
  de: { b: 'Freundschaftsanfrage', g: ad => `${ad} hat deine Freundschaftsanfrage abgelehnt` },
  it: { b: 'Richiesta di amicizia', g: ad => `${ad} ha rifiutato la tua richiesta di amicizia` },
  zh: { b: '好友请求', g: ad => `${ad} 拒绝了你的好友请求` },
};
const OYUN_RET_METIN = {
  tr: { b: 'Oyun isteği reddedildi', g: ad => `${ad} oyun isteğini reddetti` },
  en: { b: 'Game request declined', g: ad => `${ad} declined your game request` },
  ru: { b: 'Приглашение отклонено', g: ad => `${ad} отклонил(а) приглашение в игру` },
  ar: { b: 'تم رفض طلب اللعب', g: ad => `رفض ${ad} طلب اللعب` },
  fr: { b: 'Demande de partie refusée', g: ad => `${ad} a refusé votre demande de partie` },
  de: { b: 'Spielanfrage abgelehnt', g: ad => `${ad} hat deine Spielanfrage abgelehnt` },
  it: { b: 'Richiesta di partita rifiutata', g: ad => `${ad} ha rifiutato la tua richiesta di partita` },
  zh: { b: '对局邀请被拒绝', g: ad => `${ad} 拒绝了你的对局邀请` },
};
const uyu = ms => new Promise(r => setTimeout(r, ms));

/* Tek alıcıya bildirim: adres/saat kontrolü, Android + iOS gönderimi, ölü adres temizliği. Gönderildiyse true. */
async function tekBildirim(alici, metin, ad, o) {
  const kayit = await db.doc(`oyuncular/${alici}/ozel/bildirim`).get();
  if (!kayit.exists) return false;
  const k = kayit.data() || {};
  if (!(k.android || []).length && !(k.ios || []).length) return false;
  if (!saatUygun(k)) { logger.info('alıcının bildirim saatleri dışında', { alici, tur: o.tur }); return false; }
  const m = metin[k.dil] || metin.en;
  const baslik = m.b, govde = m.g(String(ad || 'Chess64').slice(0, 30));
  const silinecek = { android: [], ios: [] };
  const android = (k.android || []).filter(Boolean);
  if (android.length) {
    const sonuc = await admin.messaging().sendEachForMulticast({
      tokens: android, notification: { title: baslik, body: govde }, data: Object.assign({ tur: o.tur }, o.veri || {}),
      android: { priority: 'high', ttl: 6 * 3600 * 1000, notification: { channelId: o.kanal, tag: o.etiket } },
    });
    sonuc.responses.forEach((r, i) => {
      const kod = r.error && r.error.code;
      if (kod === 'messaging/registration-token-not-registered' || kod === 'messaging/invalid-registration-token') silinecek.android.push(android[i]);
    });
  }
  const ios = (k.ios || []).filter(Boolean);
  if (ios.length && APNS_ANAHTAR.value()) {
    const istemci = http2.connect('https://api.push.apple.com');
    try {
      const jwt = apnsJetonu(APNS_ANAHTAR.value(), APNS_ANAHTAR_ID);
      const yuk = Object.assign({ aps: { alert: { title: baslik, body: govde }, sound: o.ses, 'thread-id': o.tur }, tur: o.tur }, o.veri || {});
      for (const cihaz of ios) {
        const r = await apnsGonder(istemci, jwt, cihaz, yuk);
        if (r.durum === 410 || (r.durum === 400 && /BadDeviceToken/.test(r.cevap))) silinecek.ios.push(cihaz);
        else if (r.durum !== 200) logger.warn('APNs', r.durum, r.cevap);
      }
    } finally { istemci.close(); }
  }
  if (silinecek.android.length || silinecek.ios.length) {
    const g = {};
    if (silinecek.android.length) g.android = admin.firestore.FieldValue.arrayRemove(...silinecek.android);
    if (silinecek.ios.length) g.ios = admin.firestore.FieldValue.arrayRemove(...silinecek.ios);
    await kayit.ref.update(g).catch(() => {});
  }
  logger.info('bildirim gönderildi', { alici, tur: o.tur });
  return true;
}
async function engelliMi(sahip, kim) {
  const e = await db.doc(`oyuncular/${sahip}/ozel/engel`).get();
  return e.exists && Array.isArray(e.get('liste')) && e.get('liste').includes(kim);
}

exports.arkadasIstegiBildir = onDocumentCreated(
  { document: 'oyuncular/{uid}/istekler/{gonderen}', region: 'europe-west1', secrets: [APNS_ANAHTAR], maxInstances: 10 },
  async (olay) => {
    const { uid, gonderen } = olay.params;
    if (uid === gonderen || botBul(uid)) return;            // bota giden istek: bot cevap vermez, botNabiz reddeder
    if (await engelliMi(uid, gonderen)) return;
    const d = (olay.data && olay.data.data()) || {};
    // Çift basma koruması: aynı kişiden 10 dk'da bir
    const sinirRef = db.collection('bildirimSinir').doc('ark_' + uid + '_' + gonderen);
    const gec = await db.runTransaction(async tx => {
      const s = await tx.get(sinirRef);
      if (s.exists && Date.now() - (s.get('ts') || 0) < 10 * 60 * 1000) return false;
      tx.set(sinirRef, { ts: Date.now() });
      return true;
    });
    if (!gec) return;
    await tekBildirim(uid, ARK_METIN, d.ad, { tur: 'arkadas', veri: { uid: gonderen }, kanal: 'davet_ses', etiket: 'ark_' + gonderen, ses: 'ses_davet.wav' });
  });

exports.arkadasIstegiSilindi = onDocumentDeleted(
  { document: 'oyuncular/{uid}/istekler/{gonderen}', region: 'europe-west1', secrets: [APNS_ANAHTAR], maxInstances: 10 },
  async (olay) => {
    const { uid, gonderen } = olay.params;
    if (uid === gonderen || botBul(gonderen)) return;
    await uyu(8000);   // hesap silme / kabul yazımları bitsin
    const [prof, ark] = await db.getAll(db.doc(`oyuncular/${uid}`), db.doc(`oyuncular/${uid}/arkadaslar/${gonderen}`));
    if (!prof.exists || ark.exists) return;                 // hesap silindi ya da kabul edildi
    if (await engelliMi(uid, gonderen)) return;              // engelleme: sessiz
    const ad = String(prof.get('kullaniciAdi') || '').slice(0, 30); if (!ad) return;
    // Uygulama açıksa oyun içi uyarı için (uygulama okuyup siler)
    await db.doc(`oyuncular/${gonderen}/ozel/retler`).set({ liste: admin.firestore.FieldValue.arrayUnion({ uid, ad, ts: Date.now() }) }, { merge: true }).catch(() => {});
    await tekBildirim(gonderen, ARK_RET_METIN, ad, { tur: 'arkadasRet', veri: { uid }, kanal: 'cevrimici', etiket: 'arkRet_' + uid, ses: 'ses_genel.wav' });
  });

exports.oyunIstegiSilindi = onDocumentDeleted(
  { document: 'davetler/{davetId}', region: 'europe-west1', secrets: [APNS_ANAHTAR], maxInstances: 10 },
  async (olay) => {
    const d = olay.data && olay.data.data();
    if (!d || !d.hedef || !d.gonderen || !d.oda || d.hedef === d.gonderen || botBul(d.hedef)) return;
    if (Date.now() - (Number(d.ts) || 0) > SINIR_MS) return;   // süresi dolmuş davet
    // Hemen bak: gönderen ret görünce ~5 sn sonra odayı siler. Kabulde oda önce dolar, iptalde önce oda silinir.
    const o = await db.doc(`oyunlar/${d.oda}`).get();
    if (!o.exists) return;
    const v = o.data() || {};
    if (v.durum !== 'bekliyor' || v.siyah) return;
    if (await engelliMi(d.hedef, d.gonderen)) return;
    const prof = await db.doc(`oyuncular/${d.hedef}`).get();
    if (!prof.exists) return;
    const ad = String(prof.get('kullaniciAdi') || '').slice(0, 30); if (!ad) return;
    await tekBildirim(d.gonderen, OYUN_RET_METIN, ad, { tur: 'davetRet', veri: { uid: d.hedef }, kanal: 'davet_ses', etiket: 'davetRet_' + d.hedef, ses: 'ses_genel.wav' });
  });

/* ===== SÜRESİ DOLAN ÇEVRİMİÇİ OYUNLAR (14 Aralık 2026, sahibin isteği) =====
   İki oyuncu da uygulamadan çıkmışsa oyun açık kalıyordu. Her 3 dakikada süreli açık oyunlara bakılır:
   sırası gelenin saati (son hamle anındaki kalan süre) dolduysa oyun "süreden" biter, iki tarafa bildirim gider.
   Puan/istatistik, uygulamanın mevcut "kaçan sonuç" düzeneğiyle açılışta işlenir (iki kez sayılmaz). */
const SURE_KAZAN_METIN = {
  tr: { b: 'Süreden kazandın', g: ad => `${ad} adlı rakibinin süresi bitti. Puanın uygulamayı açınca eklenir.` },
  en: { b: 'You won on time', g: ad => `${ad} ran out of time. Your rating updates when you open the app.` },
  ru: { b: 'Победа по времени', g: ad => `У ${ad} закончилось время. Рейтинг обновится при открытии приложения.` },
  ar: { b: 'فزت بالوقت', g: ad => `انتهى وقت ${ad}. يتم تحديث تصنيفك عند فتح التطبيق.` },
  fr: { b: 'Victoire au temps', g: ad => `${ad} n'a plus de temps. Votre classement sera mis à jour à l'ouverture de l'app.` },
  de: { b: 'Auf Zeit gewonnen', g: ad => `${ad} hat die Zeit überschritten. Deine Wertung wird beim Öffnen der App aktualisiert.` },
  it: { b: 'Vittoria a tempo', g: ad => `${ad} ha esaurito il tempo. Il punteggio si aggiorna all'apertura dell'app.` },
  zh: { b: '超时获胜', g: ad => `${ad} 超时。打开应用后更新积分。` },
};
const SURE_KAYIP_METIN = {
  tr: { b: 'Süren bitti', g: ad => `${ad} ile oyununda süren doldu.` },
  en: { b: 'You ran out of time', g: ad => `Your time ran out in the game against ${ad}.` },
  ru: { b: 'Время вышло', g: ad => `В партии с ${ad} у вас закончилось время.` },
  ar: { b: 'انتهى وقتك', g: ad => `انتهى وقتك في المباراة ضد ${ad}.` },
  fr: { b: 'Temps écoulé', g: ad => `Votre temps est écoulé dans la partie contre ${ad}.` },
  de: { b: 'Zeit abgelaufen', g: ad => `Deine Zeit ist in der Partie gegen ${ad} abgelaufen.` },
  it: { b: 'Tempo scaduto', g: ad => `Il tuo tempo è scaduto nella partita contro ${ad}.` },
  zh: { b: '你已超时', g: ad => `与 ${ad} 的对局中你已超时。` },
};
const SURE_PAYI_MS = 20000;           // telefonlar önce sonuçlandırsın
const SURE_BILDIRIM_SINIR = 30 * 60000; // çok eski oyunlar bildirimsiz kapanır

exports.sureDolanOyunlar = onSchedule({ schedule: 'every 3 minutes', region: 'europe-west1', timeZone: 'Europe/Istanbul', secrets: [APNS_ANAHTAR], maxInstances: 1 }, async () => {
  const simdi = Date.now();
  const snap = await db.collection('oyunlar').where('durum', '==', 'oynaniyor').limit(400).get();
  let kapanan = 0;
  for (const d of snap.docs) {
    const v = d.data() || {};
    const sh = v.sonHamle;
    if (!(Number(v.sureDk) > 0) || (Number(v.hamleSayi) || 0) < 2 || !sh || !sh.sayac || !v.saatler) continue;
    if (sh.oynayan !== 'w' && sh.oynayan !== 'b') continue;
    const sirada = sh.oynayan === 'w' ? 'b' : 'w';
    const bitis = Number(sh.sayac) + Math.max(0, Number(v.saatler[sirada]) || 0) * 1000;
    if (!(simdi > bitis + SURE_PAYI_MS)) continue;
    const kazanan = sh.oynayan;
    const yazildi = await db.runTransaction(async (t) => {
      const g = await t.get(d.ref);
      const gv = g.data() || {};
      if (gv.durum !== 'oynaniyor' || (gv.sonHamle && gv.sonHamle.sayac) !== sh.sayac) return false;   // bu arada hamle/sonuç geldi
      t.update(d.ref, { durum: 'bitti', sonucTip: 'sure', kazanan, bitisZamani: bitis, teslim: false, sunucuSonuc: true });
      return true;
    }).catch(e => { logger.warn('süre sonucu yazılamadı', d.id, e.message); return false; });
    if (!yazildi) continue;
    kapanan++;
    if (simdi - bitis > SURE_BILDIRIM_SINIR) continue;
    const kazUid = kazanan === 'w' ? v.beyaz : v.siyah, kayUid = kazanan === 'w' ? v.siyah : v.beyaz;
    const kazAd = kazanan === 'w' ? v.beyazAd : v.siyahAd, kayAd = kazanan === 'w' ? v.siyahAd : v.beyazAd;
    if (kazUid && !botBul(kazUid)) await tekBildirim(kazUid, SURE_KAZAN_METIN, kayAd || 'Rakip', { tur: 'sureSonuc', veri: { oda: d.id }, kanal: 'cevrimici', etiket: 'sure_' + d.id, ses: 'ses_genel.wav' }).catch(() => {});
    if (kayUid && !botBul(kayUid)) await tekBildirim(kayUid, SURE_KAYIP_METIN, kazAd || 'Rakip', { tur: 'sureSonuc', veri: { oda: d.id }, kanal: 'cevrimici', etiket: 'sure_' + d.id, ses: 'ses_genel.wav' }).catch(() => {});
  }
  if (kapanan) logger.info('süresi dolan oyunlar kapatıldı', { kapanan, bakilan: snap.size });
});

/* ÖNERİ & ŞİKAYET PANOSU (14 Aralık 2026): yeni yazı → sahibe bildirim; sahip cevap yazınca → yazana bildirim. */
const PANO_SAHIP = 'KmkHfNAfWWRhR7xW85RW9MA3dIe2';
const PANO_TUR = { oneri: 'Öneri', sikayet: 'Şikayet', hata: 'Hata' };
const PANO_CEVAP_METIN = {
  tr: { b: 'Yazına cevap geldi', g: () => 'Geliştirici öneri/şikayet yazına cevap verdi' },
  en: { b: 'You got a reply', g: () => 'The developer replied to your feedback' },
  ru: { b: 'Вам ответили', g: () => 'Разработчик ответил на ваш отзыв' },
  ar: { b: 'وصلك رد', g: () => 'ردّ المطوّر على منشورك' },
  fr: { b: 'Vous avez une réponse', g: () => 'Le développeur a répondu à votre message' },
  de: { b: 'Neue Antwort', g: () => 'Der Entwickler hat auf deinen Beitrag geantwortet' },
  it: { b: 'Hai una risposta', g: () => 'Lo sviluppatore ha risposto al tuo messaggio' },
  zh: { b: '收到回复', g: () => '开发者回复了你的反馈' },
};
exports.panoBildir = onDocumentCreated(
  { document: 'pano/{yaziId}', region: 'europe-west1', secrets: [APNS_ANAHTAR], maxInstances: 5 },
  async (olay) => {
    const d = (olay.data && olay.data.data()) || {};
    if (!d.uid || d.uid === PANO_SAHIP) return;
    const govde = String(d.metin || '').replace(/\s+/g, ' ').slice(0, 140);
    const m = { b: 'Pano · ' + (PANO_TUR[d.tur] || 'Öneri'), g: ad => `${ad}: ${govde}` };
    await tekBildirim(PANO_SAHIP, { tr: m, en: m }, d.ad || 'Oyuncu',
      { tur: 'pano', veri: { yazi: olay.params.yaziId }, kanal: 'cevrimici', etiket: 'pano_' + olay.params.yaziId, ses: 'ses_genel.wav' });
  });
const { onDocumentUpdated } = require('firebase-functions/v2/firestore');
exports.panoCevapBildir = onDocumentUpdated(
  { document: 'pano/{yaziId}', region: 'europe-west1', secrets: [APNS_ANAHTAR], maxInstances: 5 },
  async (olay) => {
    const once = olay.data.before.data() || {}, sonra = olay.data.after.data() || {};
    if (!sonra.cevap || once.cevap || !sonra.uid || sonra.uid === PANO_SAHIP) return;   // yalnız ilk cevapta
    await tekBildirim(sonra.uid, PANO_CEVAP_METIN, 'Chess64',
      { tur: 'panoCevap', veri: { yazi: olay.params.yaziId }, kanal: 'cevrimici', etiket: 'panoCevap_' + olay.params.yaziId, ses: 'ses_genel.wav' });
  });
