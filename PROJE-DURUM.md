# ŞAH DÜŞTÜ — Proje Durum Dosyası

> **Bu dosya ne işe yarar:** Yeni bir sohbete başlarken bunu proje bilgi tabanına
> (Project knowledge) yükle. Kod "ne olduğunu" anlatır; bu dosya **neden öyle
> olduğunu, neyin denenip elendiğini ve neyin açık kaldığını** anlatır. Bu bilgi
> hiçbir kaynak dosyada yazmıyor ve her yeni sohbette sıfırdan keşfedilmesi
> gerekiyor — ya da bu dosya okunur.
>
> Son güncelleme: 3 Ekim 2026 · Doğrulama: aşağıdaki tüm sürüm/ayar değerleri
> `C:\Users\Emre\Desktop\SahDustu` içindeki gerçek dosyalardan okunarak yazıldı.

---

## 1. Proje nedir

Android için 3B satranç oyunu. Mimari alışılmadık: oyunun **tamamı tek bir dev
`index.html`** içinde (Three.js + saf JS satranç motoru), Kotlin tarafı yalnızca
bir WebView kabuğu ve yerli Android yeteneklerine köprü.

| | |
|---|---|
| Paket adı | `com.emre.sahdustu` |
| Depo (GPL yükümlülüğü) | https://github.com/mrbrdkc28-bit/Sah-Dustu |
| Ana dosya | `app/src/main/assets/index.html` — **~1.25 MB, ~11.300 satır** |
| Kabuk | `app/src/main/java/com/emre/sahdustu/MainActivity.kt` — ~56 KB |
| Yayın durumu | **Henüz yayında değil.** Bölüm 9'daki engeller açık. |

### Klasör haritası
```
SahDustu/
├─ app/src/main/
│  ├─ AndroidManifest.xml
│  ├─ java/com/emre/sahdustu/MainActivity.kt
│  └─ assets/
│     ├─ index.html          ← oyunun tamamı
│     ├─ KREDILER.txt        ← lisans/atıf metni (uygulama içinde gösterilir)
│     ├─ engine/             ← Stockfish wasm
│     ├─ models/             ← GLB taş setleri
│     ├─ dokular/  onizleme/  sfx/
├─ privacy.html              ← GİZLİLİK POLİTİKASI (GitHub Pages'te yayında)
├─ VARLIK-REHBERI.md         ← ⚠ BAYAT, bkz. Bölüm 8
├─ README.md · FIRESTORE-GUVENLIK-KURALLARI.txt · GOOGLE-GIRISI-DUZELTME.txt
└─ keystore.properties.ORNEK ← gerçeği yok, oluşturulacak (Bölüm 9)
```

---

## 2. Derleme yapılandırması — ve neden bu sürümler

**Bu zincire dokunmadan önce Bölüm 7'yi oku.** Sürümler keyfî değil, ölçülerek seçildi.

| Bileşen | Sürüm |
|---|---|
| compileSdk / targetSdk | 36 |
| minSdk | 26 |
| versionCode / versionName | 2 / "1.3" |
| Java / Kotlin jvmTarget | 17 |
| AGP | 8.5.2 |
| Gradle | 8.7 |
| Kotlin (KGP) | **2.1.21 — zorunlu, tercih değil** |
| google-services | 4.4.2 |
| play-services-ads | **24.0.0** |
| firebase-bom | 33.1.2 (auth + firestore) |
| androidx | core-ktx 1.13.1 · appcompat 1.7.0 · webkit 1.11.0 |

### Sürüm zincirinin gerekçesi (ölçüldü)

Reklam SDK'sı sürümleri şu Kotlin metadata'sını dayatıyor:

```
play-services-ads 23.6.0  →  Kotlin 1.9 metadata
play-services-ads 24.0.0  →  Kotlin 2.1 metadata
play-services-ads 25.4.0  →  Kotlin 2.3 metadata
```

- **23.6.0'da kalınamaz:** cihazda `Unable to obtain a JavascriptEngine` (kod 0)
  hatası test reklamlarında bile geliyordu.
- **25.4.0'a çıkılamaz:** Kotlin 2.3 gerekir, o da büyük olasılıkla Gradle ve
  AGP'yi de oynatmayı gerektirir.
- **Sonuç: Kotlin 2.1.21 + ads 24.0.0.** KGP 2.1.21 uyumluluk aralığı
  Gradle 7.6.3–8.12.1 ve AGP 7.3.1–8.7.2; projenin Gradle 8.7 / AGP 8.5.2
  ikilisi aralık içinde, bu yüzden **Gradle ve AGP'ye dokunulmadı**.

`gradle.properties` içinde `android.suppressUnsupportedCompileSdk=36` var:
AGP 8.5.2 resmen compileSdk 34'e kadar test edilmiş, 36 ile derliyor ama uyarıyor.
**Yapılacak (ertelendi):** AGP 8.9+ — ayrı iş.

### Reklam bayrağı
`MainActivity.kt` içinde `private val REKLAM_TEST = BuildConfig.DEBUG`.
Elle değiştirilen bayrak kaldırıldı; debug → test reklamı, release → gerçek reklam.
`buildFeatures { buildConfig = true }` bu yüzden açık.
**Güvenlik notu:** release derlemesinde kendi cihazında reklama tıklama —
AdMob geçersiz trafik nedeniyle hesabı kapatabilir.

---

## 3. Mimari

### 3.1 `index.html` — başlıca modüller

| Modül / fonksiyon | İş |
|---|---|
| `Motor` (IIFE, ~1727. satır) | Satranç kuralları. `legal()`, `yap()`, `gerial()`, `notasyon()`, `durum()`, `fenYukle()`, `tasAl()` |
| `Konus` | TTS sarmalayıcı — **nesil sayacı** ile zincir güvenliği (bkz. 7.2/7.3) |
| `SesKomut` | Sesli komut ayrıştırıcı (yeni) |
| `SesOyun` | Sesli oynama çalışma zamanı (yeni) |
| `dokun(cx,cy)` | Tahtaya dokunma — tek giriş noktası |
| `hamleBaslat(h)` → `hamleOnayAsamasi(h)` → `hamleOyna(h)` | Hamle uygulama zinciri (terfi + onay ayarı burada) |
| `vurguGoster(kareler, seciliKare)` / `vurguTemizle()` | Kare vurgulama |
| `hudGuncelle()` | Üst bar; her hamleden sonra çağrılır (sesli oynama kancası burada) |
| `tasRenkleri()` / `malzeme(c)` | Taş rengi koşullandırma (bkz. 5.5) |
| `winYuzde` / `hamleDogruluk` | Lichess doğruluk modeli (bkz. 5.1) |
| `ACILISLAR` | ~306 giriş açılış kitabı |
| `nesneyiSerbestBirak(kok, dokuDa)` | Three.js bellek boşaltma, paylaşılan geometriyi atlar |
| `agacTara` / `dilGozcu` (MutationObserver) | Otomatik çeviri: TR metin düğümlerini sözlükten çevirir |

**Global durum değişkenleri** (script kapsamında `let`):
`mod` ('2p'/'ai'), `oyunBitti`, `kilit`, `secili`, `legalSet`, `gozdenGecir`,
`aktifInsanRenk`, `cevrimiciAktif`, `bulmacaModu`, `yorumDil` ('tr'/'en'),
`sesProfili` (`{dil, cinsiyet}`), `uygDil` ('tr'/'en'/'ru'/'ar').

### 3.2 Kotlin köprüleri (`addJavascriptInterface`)

| Köprü adı | İş |
|---|---|
| `AndroidKopru` | Ödüllü reklam, premium kontrolü, satın alma iskeleti |
| `AndroidTTS` | Konuşma: `konus()`, `sustur()`, `hazirMi()`, ses listesi/seçimi |
| `AndroidTani` | Tanılama: SDK durumu, adaptör raporu, reklamı yeniden dene |
| `AndroidGuvenlik` | `FLAG_SECURE` — oyun ekranında ekran görüntüsü engelleme |
| `AndroidBildirim` | "Sıra sende" bildirimi |
| `AndroidSes` | **Konuşma tanıma** (yeni) — `dinle()`, `dur()`, `iptal()`, `izinIste()`, `rapor()` |

JS'e geri çağrı: `window.ttsBitti`, `window.sesDurum`, `window.sesSonuc`,
`window.sesOnSonuc`, `window.sesHata`, `window.sesSeviye`, `window.sesIzin`.

### 3.3 Çalışma zamanı ayrıntıları

- Asset'ler `WebViewAssetLoader` ile `https://appassets.androidplatform.net/assets/`
  üzerinden sunulur. **Bu şart:** Stockfish Web Worker `file://` üzerinde çalışmaz.
- Reklam SDK'sı `onPageFinished` + 2 sn sonra başlatılır (`reklamSdkBaslat()`),
  WebView yükleme anında sıkışmasın diye.
- Android 16 zorunlu edge-to-edge:
  `WindowCompat.setDecorFitsSystemWindows(window,false)` +
  `WindowInsetsControllerCompat(...).hide(systemBars())`.

---

## 4. Özellikler (mevcut durum)

Tek/iki kişilik oyun · yapay zekâ rakip · çevrimiçi oyun (Firebase Firestore) ·
arkadaş sistemi · sohbet · bulmacalar · başarımlar · liderlik tablosu ·
oyun sonu analizi (Stockfish) · hamle hamle sesli anlatım · tahtada inceleme ·
2B/3B görünüm · arenalar ve ordular (taş setleri) · 4 dil (tr/en/ru/ar) ·
**sesle oynama (yeni)**.

---

## 5. Büyük çalışmalar ve alınan kararlar

### 5.1 Doğruluk hesaplaması — Lichess modeli

**Sorun:** çoban matını yiyen oyuncu %70+ doğruluk alıyordu.
**Kök sebep:** kod önce hamle kayıplarını ortalayıp sonra eğriye sokuyordu
(Jensen eşitsizliği — tek bir vahim hata ortalamada eriyordu).
**Çözüm:** Lichess modeli. Önce **her hamle** ayrı puanlanır, sonra toplanır.

```js
function winYuzde(cp){ cp=Math.max(-1000,Math.min(1000,cp||0));
  return 50 + 50*(2/(1+Math.exp(-0.00368208*cp))-1); }

function hamleDogruluk(wpOnce,wpSonra){ if(wpSonra>=wpOnce) return 100;
  const d=wpOnce-wpSonra;
  return Math.max(0,Math.min(100,103.1668*Math.exp(-0.04354*d)-3.1669)); }
```

Toplama = (oynaklık ağırlıklı ortalama + harmonik ortalama) / 2.
Eski `dogrulukEgri` tamamen kaldırıldı.
**Doğrulama:** çoban matı kaybedeni %46 → **%23**.

Analiz panelinde 3 kutu: **sen · rakip · hamle** (kullanıcı isteği).

### 5.2 Açılış tanıma
`ACILISLAR` 45 → **~306 giriş**. Hepsi oyunun kendi `Motor.notasyon()`
çıktısıyla makine doğrulamalı üretildi (elle yazılmadı). Tarama derinliği
6 → 12 yarım hamle.
Ayrıca `sinifBelirle` içinde kitap hamlesi tuzağı düzeltildi:
`if(o.kitapMi && o.kayipPuan<=0.05) return 'kitap';`

### 5.3 TTS / seslendirme
- **Nesil sayacı:** her konuşma isteği bir numara alır; yalnızca güncel neslin
  callback'i çalışır. Zaman aşımı ağı var (motor hiç haber vermezse zincir devam eder).
- `_bitti(id)`: **bayat kimlik gelirse `true` döner** — bu kritik, bkz. 7.3.
- Türkçe notasyon okuma (`notasyonuSesleKurala`): `Nbd7` → "b sütunundaki At d yedi",
  `Qxf7#` → "Vezir f yediyi aldı, şah mat". Belirsizlik çözümü + Türkçe ek tabloları
  (`ACC_TR`, `LOC_TR`, `ORD_TR`).
- **Ses cinsiyeti:** Android ses kodlarında cinsiyet **ORTA harfte**, son harfte değil.
  `TR_ERKEK = setOf("ama","tmc")`, `TR_KADIN = setOf("cfs","efu","mfm")`.
  Ayrıca elle ses seçme ekranı var (`sesListesi/sesDene/sesSabitle`).
- `sesleriTara()` boş tarama sonucunu **önbelleğe almaz** (`if (hepsi.isEmpty()) return`).

### 5.4 Motor doğruluğu
Eklenenler: `yetersizMateryal()`, `ucTekrar()`, `konumAnahtari()`, `tekrarKaydet()`.
`durum()` artık `'yetersiz' | '3tekrar' | '50hamle'` da döndürür.
`fenYukle` en-passant ve yarım hamle sayacını ayrıştırır.
Rok hamlelerine `+`/`#` eki eklenir. Belirsizlik çözümü iki aşamalı
(önce ucuz sözde-legal tarama, aday varsa legallik kontrolü).

**Terfi hatası (perft ile bulundu):** pozisyon 4'te 228 yerine 264 bekleniyordu.
Terfi yalnızca vezir üretiyordu; 4 varyantın hepsi üretilecek şekilde düzeltildi
(vezir ilk sırada kaldı ki insan davranışı bozulmasın). **perft 5/5 geçiyor.**

### 5.5 Taş ayırt edilebilirliği (renk koşullandırma)

**Kök sebep:** `malzeme()` yalnızca arena renklerini kullanıyor, `ORDULAR[].w/.b`
değerlerini **tamamen yok sayıyordu**. Sonuç: Klasik, Mısır, Pers, Osmanlı, Sparta
ve Napolyon herhangi bir arenada **birebir aynı** görünüyordu.

`tasRenkleri()` eklendi. Ordunun renk kimliğini (ton/doygunluk) korur, yalnızca
açıklığı kaydırır ve şunları garanti eder:

- koyu taş ↔ koyu kare kontrastı **≥ 1.90**
- ordu-ordu ayrımı **≥ 3.50**
- **beyaz taş yalnızca açılır, asla koyulaşmaz** (bkz. 7.6)

WCAG bağıl parlaklık / kontrast oranı kullanılır (`_lin`, `_isik`, `_oran`).
Sonuç önbelleğe alınır (`_tasRenkOnbellek`, anahtar `ordu.id|arena.id`).

Dokulu/GLB tahtalar için **ölçülmüş gerçek kare renkleri** `ARENALAR`'a
`kareAcik`/`kareKoyu` olarak eklendi:
`gercekci 0x8D2402/0x2A1508` · `ahsapmasa 0x683917/0x000000` ·
`mermersalon 0xDBDEE5/0x14181B` · `oymamasa 0x74350C/0x0D0002` ·
`ustamasa 0xCCCCCC/0x020202`.

Taş altındaki temas halkası da tahta parlaklığına göre uyarlanır.

**Doğrulama:** 72/72 ordu-arena kombinasyonu geçti; ilk 6 ordunun koyu rengi
birbirinden ayrı (`Klasik 0x495062 · Mısır 0x5F4D3A · Pers 0x415075 ·
Osmanlı 0x5E486A · Sparta 0x604E31 · Napolyon 0x425071`).

### 5.6 Bellek ve sızıntılar
`nesneyiSerbestBirak(kok, dokuDa)` — `userData.paylasilanGeo` ve
`userData.paylasilanDoku` işaretli nesneleri **atlar** (GLB `model.clone()`
geometriyi paylaşır; körlemesine dispose çökme üretir). Dispose çağrısı 11 → 15.
Beraberlikte sonsuz `setInterval` ve çıkışta Firestore dinleyici sızıntısı kapatıldı.

### 5.7 Sesle oynama (en yeni iş)

**Mimari zorunluluk:** WebView'de `webkitSpeechRecognition` **yok**
(Chromium bug 487255, hâlâ açık). Tanıma Kotlin'de `SpeechRecognizer` ile yapılır.

**Ayrıştırma yaklaşımı — serbest metin ÇÖZÜLMEZ.** Türkçede b/c/d/e/g harfleri
sürekli karışır. Bunun yerine her token için olasılık dağılımı çıkarılır ve
**o anki yasal hamle listesine** karşı puanlanır. 30-40 yasal hamle varken
bulanık duyum bile doğru hamleye oturur.

Ayarlanabilir 3 onay modu (kareyi işaretle / sesli sor / direkt oyna) ve
3 mikrofon modu (bas-konuş / sıra bendeyken / uyandırma kelimesi).
Özellik ilk açılışta sihirbaz sorar. Fonetik alfabe ("fatsa dört") ve
çevrimdışı tanıma anahtarları var.

**Ayarlanmış sabitler** (hepsi ölçülerek seçildi):
```
ESIK        0.34   token eşleşme alt sınırı
ESIK_MARJ   0.055  altındaki göreli marj → "hangisi?" diye sor
ADAY_SONUM  0.45   n-best alt adaylarının oy ağırlığı (üstel)
TAVAN       0.38   birebir harf eşleşmesi varken rakip harflerin tavanı
GUVEN_OYNA  0.85   üstünde kullanıcının seçtiği moda göre davran
GUVEN_SOR   0.60   altında hiç tahmin etme, tekrar iste
puanlama    0.44*taş + 0.31*harf + 0.25*rakam + konum bonusu
konum bonusu +0.085 bitişik-doğru sıra · +0.040 doğru sıra · −0.060 ters sıra
```

**Ölçülen sonuç** (gerçek yasal hamleler + Türkçe karışma örüntüsü, 900 deneme):

| Gürültü | Doğru oynadı | **Yanlış oynadı** | Sordu | Reddetti |
|---|---|---|---|---|
| %20 | 45.3% | **2.0%** | 43.7% | 9.0% |
| %40 | 44.7% | **2.9%** | 32.4% | 20.0% |

Kazanım doğruluğun artmasından çok **emin olmadığında oynamamasından** geliyor.
Güven ayrımı: doğru eşleşmelerin medyanı 0.94, yanlışların 0.63.

**Manifest eklentileri:** `RECORD_AUDIO`, `uses-feature microphone required=false`,
ve API 30+ paket görünürlüğü için
`<queries><intent><action android:name="android.speech.RecognitionService"/></intent></queries>`
— bu sonuncusu olmadan `isRecognitionAvailable()` her zaman `false` döner.

### 5.8 Üst bar (HUD) yeniden düzeni
Dikey modda 10 simge butonu tek satıra sığmıyordu. İkincil butonlar
(2B, taş adı, sahne, yardım, yeni oyun) **Ayarlar modalındaki ızgaraya** taşındı
(orijinal butonlara `.click()` ile vekâlet eder — mevcut mantık bozulmadı).
Kalan 4 buton (Sesli · Ses · Ayarlar · Menü) metin etiketiyle gösteriliyor.
Notasyon şeridi `top: 60px → 84px`.

**Dikkat:** yeni arayüz metinleri `SOZLUK`'e eklenmezse TR kalır. Sayfa geneli
`MutationObserver` + `TreeWalker` ile birebir metin eşleşmesinden çeviriyor.

---

## 6. Ölçüm ve doğrulama alışkanlığı

Bu projede iddialar ölçülerek doğrulandı, göz kararı kabul edilmedi:

- Doğruluk formülü: bağımsız Node testi, çoban matı senaryosu
- Hamle üretimi: **perft 5/5**
- Renk kontrastı: 72 kombinasyonun WCAG oranı hesaplandı
- Sesli komut: 44/44 birim testi + 900'er denemelik simülasyon
- Arayüz: headless Chromium'da **gerçek `index.html`** ile uçtan uca test
  (hamle gerçekten oynandı mı, bar kapandı mı, 0 sayfa hatası)

Yeni sohbette aynı yolu izlemek istersen: Three.js r128'i npm'den
(`three@0.128.0`) indirip `cdnjs` yolunu yerel `/vendor/`'a çevirerek sayfa
headless tarayıcıda tam çalışıyor.

---

## 7. DENENİP ELENEN YOLLAR (bunları tekrar deneme)

> Bu bölüm en değerli kısım. Her biri zaman kaybı olarak öğrenildi.

**7.1 — Doğrulukta "önce ortala, sonra eğri".** Jensen eşitsizliği yüzünden tek
vahim hata eriyor. Her hamleyi ayrı puanla, sonra topla.

**7.2 — Kotlin TTS'te sessiz `return`.** `if (!ttsHazir) return` yazıldığında
JS'e hiç haber gitmiyor ve otomatik anlatım **sonsuza kadar** bekliyordu.
Kotlin tarafı **her koşulda** `konusmaBitti()` çağırmalı.

**7.3 — `onStop` override'ı hamleleri hızlı oynattı (benim regresyonum).**
Bayat "bitti" bildirimleri `_bitti()`'den `false` dönünce eski otomatik-adım
yoluna düşüyordu. Çözüm: **bayat kimlik için `true` dön.** Kullanıcı bunu
"ses cinsiyetini değiştirince hamleleri hızlı hızlı oynatıyor" diye bildirdi.

**7.4 — Ses cinsiyetini kodun SON harfinden okumak.** `mfm` "erkek" sanılıyordu.
Doğru örüntü **orta harf**. Tahmin yerine açık tablo kullan.

**7.5 — "ads 24.0.0 Kotlin içermiyor" iddiası.** Bağımlılık listesinde
`kotlin-stdlib` görünmediği için böyle denildi — **yanlıştı**, protobuf-kotlin
modülleri paketliyor. Ardından "Kotlin'i geri al, 24.0.0'da kal" planı denendi,
**başarısız oldu**. Doğru çözüm Bölüm 2'deki ölçülmüş merdiven.

**7.6 — Renk koşullandırmanın ilk hali beyazları koyulaştırdı.** Klasik fildişi
`0xF0E6CC` → hardal `0xC29C39` oldu. Kimlik bozucu olduğu için reddedildi.
Kural: **beyaz yalnızca açılır.**

**7.7 — Bayat TODO'ya güvenmek.** `VARLIK-REHBERI.md` içindeki "EKLENECEK"
notuna bakılıp lisansların eksik olduğu söylendi. Gerçekte 13 set CC-BY-4.0
ile tam atıflıydı ve zaten uygulama içi kredilerde listeliydi (kanıt: gömülü
GLB metadata'sı). **Bu dosya bayat, kanıt olarak kullanma.**

**7.8 — Denetim alt-ajanının perft sonucunu doğrulamadan kabul etmek.**
Ajan testlerin geçtiğini bildirdi; gerçekte terfi hatası vardı ve bu hata
**benim değişikliklerimden önce de mevcuttu** (pristine zip ile doğrulandı).

**7.9 — n-best adaylarında "en iyi adayı seç".** Her adayı ayrı puanlayıp
en yükseği almak yanlış: bozuk bir aday yanlış bir hamlede tesadüfen yüksek
puan alıp doğruyu geçiyor. **Ölçüldü: %70 → %46 doğruluk.** Doğrusu
**oy biriktirme** — her aday oy verir, oylar hamle başına toplanır.

**7.10 — Tek `SpeechRecognizer` örneğini yeniden kullanmak.** Birkaç oturum
sonra `ERROR_CLIENT` (kod 5) gelir ve bir daha düzelmez. Kullanıcının
"birkaç hamle sonra istemci hatası" şikâyeti buydu. Çözüm: **her oturumda
tanıyıcıyı sıfırdan kur, oturum bitince yok et** (~50 ms maliyet).

**7.11 — Birebir harf eşleşmesinde diğer harfleri tamamen elemek.** Net komutun
güvenini yükseltiyor ama tanıyıcı "be" yerine "de" ürettiğinde doğru hamle hiç
aday olamıyor. **Ölçüldü: duymama oranı %3.8 → %16.3.** Çözüm: elemek değil,
**tavanlamak** (`TAVAN = 0.38`).

**7.12 — Güveni "toplam oy içindeki pay" ile hesaplamak.** Yakın puanlı aday
sayısı arttıkça net komutlar da düşük güven alıyordu ("e dört" → 0.68).
Doğru sinyal **ikinciye göre göreli marj**.

**7.13 — Renk kontrastını malzeme renginden hesaplamak (5.5).** `tasRenkleri()`
koyu taşı koyu kareye karşı 1.9 olsun diye AÇIYORDU (Klasik 0x14161B → 0x495062).
Malzeme renginde doğru görünen kontrast, ekranda yok oldu: 6 ışık × pozlama 2.6 ×
Reinhard sahneyi doyurup her şeyi 150-220 arasına sıkıştırıyordu. Telefonda
ölçüldü: Klasik beyaz/siyah ayrımı **1.25** (siyah taş açık gri). Ders: kontrastı
**çizilmiş pikselde** ölç, malzemede değil. Işık tek tek kısılınca neredeyse hiçbir
şey değişmemesi de doygunluğun işaretiydi (diğer ışıklar yine doyuruyor).

**7.14 — Dikeyde kararmayı ışık artırarak çözmek.** `isikDikeyAyar` ortamı ×1.7,
tepeyi ×1.5, ön dolguyu ×4.5 yapıyordu; sahneyi daha da doyurdu. Pozlama ya da ışık
yükseltmek yerine `ISIK_OLCEK` ile ayarla.

---

## 8. Bilinen açık sorunlar ve riskler

**8.1 — Reklamlar Xiaomi 21081111RG'de yüklenmiyor.** Adaptör durumu
`NOT_READY: timeout`. **Aynı APK başka telefonda çalışıyor.** Sorun koddaki
değil, o cihazın Play Services reklam dinamit modülünde. Kod tarafında
yapılacak bir şey kalmadı; 6 denemeli üstel geri çekilme + `onResume` sıfırlama
+ tanılama ekranı zaten eklendi.

**8.2 — ✅ Three.js ve Firebase artık uygulamanın içinden yükleniyor** (`assets/lib/three`, `assets/lib/firebase`;
4 Ekim 2026 kontrolü: kodda hiçbir CDN bağlantısı yok). İnternetsiz açılışta tahta çizilir.

**8.3 — `VARLIK-REHBERI.md` bayat.** İçindeki "EKLENECEK" notları gerçeği
yansıtmıyor (bkz. 7.7). Güncellenmeli ya da silinmeli.

**8.4 — AGP 8.5.2 / compileSdk 36 uyumsuzluk uyarısı** susturuldu, kalıcı
çözüm AGP 8.9+ (ertelendi).

**8.5 — Ölü dosyalar:** ✅ 3 Ekim 2026: `klasik_*.glb` (12 dosya, 2.3 MB) APK'dan
çıkarıldı, `_yedek_2026-09-29/kullanilmayan_klasik_glb/` içinde duruyor.
(`klasikModelleriYukle()` hiç çağrılmıyor; Klasik ordu bilerek geometrik taş kullanır.)

**8.7 — Çevrimiçi puan koruması (3 Ekim 2026).** Eskiden bilgisayara (her zorlukta
1000 sayılırdı) ve yerel 2 kişilik oyuna (oyuncu hep kazanan sayılırdı) karşı da puan
değişiyordu; puanı istemci yazıyordu. Şimdi: yerel oyunlar puanı değiştirmez;
çevrimiçi puanı yalnızca `puanIsle()` yazar, oda kaydındaki sonuca göre.
Kurallar (`firestore.rules`): oda `bitti`, iki tarafın `katilim` kaydı var, oyun başına
bir `sayim` (aynı batch), |değişim| ≤ 24 (beraberlik ≤ 12) ve sonuçla aynı yön,
haftalık `hp_` artışı ≤ puan artışı, profil alan beyaz listesi, bitmiş oda sonucu kilitli.
Oyun ortasında kapatılan uygulama: `acikOda` → sonraki açılışta sayılır.
Emülatörde 34/34 senaryo + gerçek `puanIsle` uçtan uca doğrulandı.
**Kalan risk:** iki hesapla kendine karşı oynamak (~+12/oyun) ve değiştirilmiş istemcinin
gerçek rakibe karşı kendini kazanan yazması. Tam çözüm: Cloud Functions (Blaze).
Test: `firebase emulators:exec --only firestore` (Java: Android Studio `jbr`).
Kural dili notları: `math.max` yok; yol için `path('/databases/'+database+'/documents/'+p)`
kullan — `$(p)` içine `a/b` verilirse tek parça sayılır.

**8.8 — Taş okunurluğu / aydınlatma (3 Ekim 2026).** 17 ordu × 12 arena, telefonda
dikey + yatay ölçüldü (WebView'e CDP ile bağlanıp: normal kare, taşsız kare ve
taş-kimlik maskesi aynı karede çizilip her taşın ekrandaki rengi arkasındaki zeminle
karşılaştırıldı; ekran görüntüsüyle birkaç birim farkla doğrulandı). Değişiklik:
ACES + pozlama 1.0 + `ISIK_OLCEK=0.35`, koyu taş ordu rengi olduğu gibi,
`GLB_BEYAZ_TAVAN` 0.45 → 0.80 (0.45/0.65/0.80 denendi), metal yüzeylere PMREM ile
basit stüdyo yansıması (`ortamHaritasi`), Altın & Gümüş'ün ana metal rengi parlatıldı.
Sonuç (telefon, 2×204): beyaz/siyah ayrımı zayıf (<1.6) kombinasyon dikeyde 92 → 5,
yatayda 79 → 0. Klasik 1.25 → 4.55 (dikey), 1.35 → 5.94 (yatay). Kalan 5'in hepsi
Altın & Gümüş (karşı taraf gövdesi siyah lake; gözle gümüş/siyah-altın net).
Kalan: Mermer Salon / Usta Masası'nda açık taş açık karede, koyu taş koyu karede az
ayrışır (gerçek takımlarda da böyle; taban halkası taşıyor).
Aynı çalışmada: Oyma/Usta/Retro GLB tahtaları 90° dönüktü (h1 koyuydu, `tahtaDon`);
Oyun Kur ekranı Hızlı Oyna sonrası eski seçimi gösteriyordu (`kurulumSecimEsitle`);
Hızlı Oyna kilitli ordu/arenayı açıyordu.
Test araçları depoda değil: debug derlemede `setWebContentsDebuggingEnabled(true)`,
`adb forward tcp:9222 localabstract:webview_devtools_remote_<pid>`.

**8.9 — Eller serbest sesli oynama (3 Ekim 2026, ÇALIŞIYOR — sahibi canlı denedi).**
Ölçülen sorunlar (telefonda, CDP + logcat) ve çözümler:
- Eski döngü her ~5 sn oturumu kapatıp JS üzerinden ~0.7 sn'de yeniden açıyordu.
  → Döngü Android tarafında (`dinleSurekli`, `surekliAktif`, `surekliYenidenAc`), cihaz
  üstü tanıyıcı (`createOnDeviceSpeechRecognizer`; dil hatasında çevrimiçiye döner).
  Segmented session (API 33) bu cihazda çalışmadı; oturum yine 5-10 sn'de biter.
- Google tanıma servisi her oturumda "open"/"failure" bipi çalıyor
  (USAGE_NOTIFICATION_EVENT). → Döngü açıkken bildirim kanalı susturulur; kapanınca /
  onPause / onCreate'te açılır (kullanıcı zaten kapattıysa dokunulmaz).
- ERROR_CLIENT tekrarı düz oturum açıp döngüyü koparıyordu → eller serbest modu korur;
  JS güvenlik ağı sıra sendeyken kapalı mikrofonu 2.5 sn'de açar.
- **Cihaz üstü tanıyıcı skor vermiyor (hep 0)**; 0 "hiç emin değil" sayıldığı için net
  komutlar güven 0.65 alıp hep onay istiyor, e kareleri 0.59 ile reddediliyordu.
  → skor 0 = bilinmiyor; güven 0.93-1.00.
- "piyon e3"te a3/b3 ikinci aday (oran 0.82, harf tavanı 0.38) → tanıyıcının hiçbir
  adayında o sütun harfi yoksa rakip sayılmaz.
- Eller serbestte onay beklerken mikrofon kapanıyordu (tek yol tahtaya dokunmak) →
  açık kalır; "evet" ya da aynı hamleyi tekrar söylemek oynatır.
Test için: `adb shell pm grant com.emre.sahdustu android.permission.RECORD_AUDIO`,
olay kaydı: window.sesDurum/sesHata/sesSonuc/sesBolum sarmalanıp zaman damgalı tutulur.
Yasal olmayan taş+kare duyulunca sesli ve yazılı uyarı ("Fil f2'ye gidemez", ek rakamın
okunuşuna göre: `YONELME`); eller serbestte "geri bildirim" kapalı olsa da söylenir.

**8.10 — Ekran yönü (3 Ekim 2026).** Manifest `portrait`; menüler hep dikey. Oyun ekranı
(`#hud.acik`, MutationObserver) açılınca kayıtlı yön (`localStorage.oyunYonu`, ilk sefer
yatay) `AndroidEkran.yon()` ile kilitlenir (yatay = SENSOR_LANDSCAPE, 180° çevirmeye izin;
dikey = PORTRAIT); telefonun kendi döndürmesi yok sayılır. Oyun ekranında sol üstte
`#yonBtn` (dikeyde süre çubuğunun altında). Telefonda test edildi: menü 392×842, oyun
842×392, düğme ↔, menüye dönüş dikey, yeni oyun son seçimle.
Yatayda telefonda kontrol edildi (3 Ekim): Seçenekler (kayar, uygun), kill-cam (yan paneller ve
yön düğmesi `body.sinema` iken gizlenir), şah uyarısı (okunur, biraz daha belirgin olabilir),
oyun sonu kartı (sığar, içerik kayar), premium kilit penceresi (uygun), bulmaca (kart tahtayı
kapatıyordu → yatayda sağda dar kart), analiz (özet 272/392 px alıyordu → sıkıştırıldı,
liste 55 → 166 px). Kontrol edilmedi: sohbet ve çevrimiçi ekranlar (iki cihaz gerekir).
Açık gözlemler: yatayda solda kamera çentiği bölgesi siyah şerit (cutout modu); notasyon
Cinzel yazı tipiyle "f3" → "F3" görünüyor (Cinzel'de küçük harf yok; piyon hamlesi taş
hamlesi gibi okunabilir).

**8.11 — Diller (3 Ekim 2026): tr, en, ru, ar + fr, de, it, zh.** Eklemeler `DIL_EK` bloğunda
(HAMLE_SAYI'nın hemen arkasında), açılışta SOZLUK/CEVM/CEVR'e birleştirilir:
fr/de/it/zh tüm mevcut metinlere; en/ru/ar'da hiç çevrilmeyen ~150 arayüz metni (arena/ordu
ad+açıklama, arkadaşlar, giriş/kayıt hataları, hesap silme, şikâyet, analiz yorumları,
lisans metni); 291 açılış adı 7 dilde; kodda `tr()?…:…` ile İngilizce üretilen mesajlar
İngilizce anahtarla. Ülke adları `Intl.DisplayNames` ile otomatik. `cev()` artık eksikte
Türkçeye değil İngilizceye düşer. Boşluk/satır sonu farkı olan metinler de eşleşir.
Arapça'da `dir=rtl` (menü, giriş, yardım, oyun ekranı tarayıcıda kontrol edildi; tahta
olduğu gibi kalır). Dil düğmeleri: TR EN RU AR FR DE IT 中文; telefon dili otomatik.
Android `res/values*`: bildirim kanalı adı/açıklaması ve satın alma mesajı 8 dilde.
SINIRLAR: sesli oynama ve sesli anlatım yalnız tr/en (diğer dillerde İngilizce);
anlatım yorumları (yorumDil) tr/en. Çeviriler Claude'un — yayından önce her dilin ana
dili konuşanlarca gözden geçirilmeli (özellikle ar, zh). Gizlilik politikası yalnız TR+EN.

**8.12 — Isınma / şarj (3 Ekim 2026).** Telefonda ölçüldü (CDP + `top`): tahta dururken
saniyede ~116 çizim (ekran 120 Hz), uygulama %146 + WebView çizim süreci %141 + surfaceflinger
%55 işlemci. Sebepler: `kameraGuncelle()` koşulsuz `true` dönüyordu ("hareketsizken 2 kare"
tasarrufu hiç çalışmıyordu) + parçacıklar her karede çizim istiyordu. Düzeltme: kamera yalnız
matris değişince true; parçacıklar ~30 güncelleme/sn (dt biriktirilir); çizim en çok ~60 Hz;
dokunuşta çizim isteği (güvenlik ağı); ekran yalnız oyun ekranında açık
(`AndroidEkran.acikTut`, eskiden tüm uygulamada). Sonuç: boşta 27 çizim/sn, %74 + %73 + %28;
hamle animasyonu 56, kill-cam 57 kare/sn. Denenip etkisiz bulunan: gölgeyi her karede
hesaplamamak, CSS sonsuz animasyonlarını durdurmak. Kalan yük parçacıklı 3B çizimin kendisi;
daha fazlası için seçenek: parçacıkları 20/sn, pixelRatio 2 → 1.5 (görsel kalite, onay gerek).

**8.6 — Dil kapsamı:** (8.11 ile büyük ölçüde kapandı) sözlükte karşılığı olmayan yeni metin
Türkçe kalır — yeni arayüz metni eklerken DIL_EK'e de ekle.

**8.13 — 3 Ekim 2026 düzeltmeleri:** Oyun Kur düğmeleri gerçek seçimi gösterir
(`kurulumSecimEsitle`; Hızlı Oyna sonrası "İki Oyuncu" görünürken AI açılıyordu). İncelemede
oynatırken ses/dil değişince oynatma takılmaz (`inceleOtoNesil`, `otoDevam`, `inceleSesDegisti`).
Sınıf adları ekranda ARAYÜZ dilinde (`sinifAd(s)`; yorum kutusu `sinifAd(s, yorumDil)`), eksik
çeviriler eklendi. İki kişilikte "Beyaz/Siyah doğruluğu". Hamle yazısı Manrope (Cinzel'de küçük
harf yok). Kamera deliği: `LAYOUT_IN_DISPLAY_CUTOUT_MODE_SHORT_EDGES` + CSS "KAMERA DELİĞİ"
bloğu (tam ekran katmanlara env(safe-area-inset-*) kadar saydam kenarlık, background-origin
border-box). YENİ TAM EKRAN KATMAN EKLERSEN o listeye ekle. Yatay oyun sonu iki sütun.

**8.14 — Temalar (3 Ekim 2026):** 7 tema, varsayılan Fildişi (açık); diğerleri Gece Altını,
Obsidyen, Zümrüt Kulüp, Bordo Kadife, Buzlu Cam, Klasik (eski görünüm). `html[data-tema]`
(localStorage `c64_tema`, head'deki erken script; klasik = öznitelik yok). CSS bloğu "TEMALAR".
Kapsam: menü + menüden açılan ekranlar (SC listesi: kurulum, ist, arkadas, cevrimici, giris,
lisans, lider, bulmacaZorluk); oyun içi bilinçli koyu. Açık temada satır içi sabit açık renkler
öznitelik seçicileriyle koyulaştırılır — YENİ satır içi renk yazma, değişken kullan.
Menü altında dil + tema düğmeleri, alttan açılan `#secimSayfa` (eski 8'li dil sırası gizli).

**8.15 — Oyun Kur + önizlemeler (3 Ekim 2026):** Oyun Kur: dolu seçili durum, renk simgeleri,
süre 3x2 + Bullet/Blitz/Rapid, `#digerAyarlar` (Savaş Sahnesi + Grafik) katlanır. Arena/ordu
önizlemeleri oyunun 3B motoruyla çekildi: `onizleme/arena_<id>.webp`, `ordu_<id>.webp` (416x256,
toplam ~352 KB; eski PNG'ler silindi). YENİ arena/ordu eklenince önizlemesini aynı yolla çek:
telefonda CDP ile renderer'ı 416x256'ya al, arena açısı pitch .40 yaw .75 uzak 11; ordu açısı
pitch .26 yaw .38 uzak 4.3 hedef (0.2,.75,3.1), arena 'harp'; `toDataURL('image/webp',.82)`.
Buzlu Cam teması: menü zemini boş, arkada canlı 3B sahne (ek çizim yükü yok, sahne zaten çiziliyor).

**8.16 — Tasarım birliği (3 Ekim 2026, devam):** Tüm ekranlar aynı dil: seçili = dolu (Fildişi lacivert+altın,
koyu temalarda altın), radius 12-16, ince çizgi SVG ikonlar (`window.IKON`, head'deki erken script; emoji
YOK — yeni simge gerekirse oraya ekle). Çevrimiçi, Profil, Liderlik (sınıf tabanlı satırlar `.liderSatir`,
`.ben`), Arkadaşlar, kilitli kartlar (`.kilitKart` + "Premium" rozeti), oyun içi HUD (cam düğmeler),
seçenekler, yardım, inceleme. Hamle yazıları/listeleri Manrope (Cinzel'de küçük harf yok).
Menü sloganı "Satranç her şeydir." (`.menuSlogan`): 10 sn'de bir silinip yeniden yazılır, renk döner;
yazı tipi `SloganYazi` = Great Vibes/Aref Ruqaa/Ma Shan Zheng ALT KÜMELERİ (yalnız slogan harfleri) —
slogan metni değişirse alt küme yeniden üretilmeli (fontTools pyftsubset). Grafik (oyun sonu): Stockfish
`_cpBeyaz` ile avantaj grafiği. Menüye dönüşte `menuSahnesiniSifirla()` sahneyi başlangıca alır.
Parçacıklar grafik kalitesine bağlı (`KADEME.*.parcacikMs`: 33/66/0). Lisanslar ekranında Yazı Tipleri bölümü.
Açılış: taşlar indikten sonra her birine kendi renginde boya damlası düşer, boya tepeden akar
(`@property --boya` + background-clip:text; text-shadow KAPALI olmalı, yoksa taş griye boğulur).
Perde 4.8 sn'de kalkar (eskiden 4.2; bağlı zamanlayıcılar 5800). Açılışta basla.mp3 ÇALMAZ (sahibi
istemedi: oyun başlama sesiyle aynı). Onun yerine `acilisNotalari()`: her taş oturuşunda yükselen
pentatonik nota (D4..E5), her boya damlasında küçük "damla", logoda akor; WebAudio ile anlık üretilir,
zamanı CSS animasyonunun startTime'ına eşlenir, dokununca susar, ses kapalıysa çalmaz.

---

### 8.17 Gezinme çubuğu, giriş düğmesi, çevrimiçi eşleşme (4 Ekim 2026)
- **Gezinme çubuğu:** menülerde/analizde telefonun Geri/Ana ekran tuşları görünür, tahtada ve açılışta gizli
  (`AndroidEkran.gezinme(goster, renk, acik)`; WebView `kok` FrameLayout içinde, alt boşluk inset kadar).
  Android 14'te temadaki opak `navigationBarColor` çiziliyordu → `window.navigationBarColor` da ayarlanır.
  Şerit rengi temaya göre (telefonda ölçüldü); Buzlu Cam'de 3B sahnenin alt pikseli okunur.
- **Giriş yap:** çıkış sonrası profil alanı boş kalıyordu → "Giriş yap" düğmesi (`girisEkraniAc`).
- **Sahne düğmesi:** basınca `kisaBilgi()` balonu "Animasyon açık/kapalı".
- **Çevrimiçi:** "Süresiz" seçeneği eklendi (herkes eşleşir). Eşleşmede süre AYNI olmalı (eskiden bakılmıyordu).
  Süreli maçta yalnız aynı animasyon ayarındakiler eşleşir; maç boyunca ayar `cvSahneSabit` ile sabit
  (`sahneAcik()`). Oda/davet: kurucunun ayarı. Her hamle `kalan` süreyi taşır, karşı saat eşitlenir.
  **Oda kuralı:** odayı kuran süre + animasyonu belirler. Süreli odada katılanın animasyon ayarı farklıysa
  "ODA AYARI" kutusu nedenini söyler, "Animasyonu aç/kapat ve katıl" ya da Vazgeç (`odayaKatilAkis`,
  `odaAyarSor`). Süresizde şart yok. Davet penceresi ve oda bekleme ekranı ayarı gösterir ("3+2 · animasyonlu").
  Yerel emülatörde iki oyuncuyla 6 senaryo test edildi, hepsi geçti (`araclar/cevrimici-test/OKU.txt`).
  Gerçek sunucuda iki gerçek cihazla deneme kapalı testte yapılacak.

### 8.19 AKICILIK: asıl sebep bulundu (4 Ekim 2026, telefonda ölçüldü)
- 120 Hz ekranda oyun ~55-69 kare/sn'de kalıyordu. 3B sahne tek başına 5,5 ms (120'ye yeter); piksel oranı,
  gölge, yansıma değiştirmek kare hızını OYNATMIYORDU. Çizim yokken rAF 118, çizince tam yarısı.
- **Sebep 1 (ana):** tahtanın üstündeki 14 öğede `backdrop-filter` bulanıklığı (3 Ekim "cam düğmeler").
  Arkadaki sahne her karede değiştiği için tarayıcı bulanıklığı her karede yeniden hesaplıyor. Kaldırıldı,
  yerine daha koyu düz zemin (`.hbtn`, `#sira`, `.notSerit`, `#son`, `.karne`, `#kisaBilgi`…).
  **Oyun ekranına tekrar backdrop-filter KOYMA.**
- **Sebep 2:** `#menu.gizli` yalnız opacity:0 idi; görünmez menü (animasyonlu başlık/slogan, gölgeli kartlar)
  oyunun üstünde çizimde kalıyordu → artık visibility:hidden (geçişten sonra).
- Sonuç: Yüksek'te tahta dururken ve kamera dönerken 119-121 kare/sn, takılan kare 0-2.
- Yüksek = sürekli çizim yalnız oyun tahtasında (`tahtaGorunur()`); Buzlu Cam menüsünde bulanıklık tasarımın
  parçası olduğu için orada sürekli çizim yok, parçacıklar 30/sn.
- Ayrıca taş parçaları aynı malzemeye göre birleştiriliyor (`tasParcaBirlestir`, 421→337 çağrı; asıl sebep değildi).

### 8.21 Ayarlar: ses, titreşim; Oyun Kur ayar satırı (4 Ekim 2026)
- Oyun Ayarları penceresi: Savaş animasyonu, **Ses** (Ses.sesAcKapa; oyun içi ses düğmesiyle eşit, `sesAyarla`),
  **Titreşim** (genel; `navigator.vibrate` sarılır, tüm titreşimler `titresimAcik`'a uyar, `localStorage.titresim`),
  Grafik. Oyun Kur'da süre seçeneklerinin altında çevrimiçindeki gibi "Animasyon · Grafik (Hz)" satırı (`#kurAyarSatir`).

### 8.20 İlk girişte akıcılık seçimi + canlı arena/ordu önizlemesi (4 Ekim 2026)
- İlk girişte "Oyun ekranı akıcılığı" zorunlu seçilir (`ilkAkicilikSor`, `localStorage.grafikSecildi`);
  Yüksek'te ısınma/şarj uyarısı (ayar penceresi ve Oyun Kur'da da).
- Arena/ordu kartlarında göz düğmesi (Oyun Kur + çevrimiçi). Tam ekran canlı önizleme aynı 3B motorla:
  dönen kamera, dizilme, İspanyol değişim açılışı, iki alımda savaş sahnesi (sahne ayarı açıksa), döngü.
  Arena önizlenirken seçili ordu, ordu önizlenirken seçili arena. Alt şeritten diğerlerine geçiş.
  "Bunu seç" kartın kendi tıklamasını tetikler (premiumKapi aynen); kilitliyse "Kilidi aç" → Premium penceresi
  önizlemenin üstünde. Kilit önizlemedeyken açılırsa otomatik seçilip kapanır. Geri/Android geri: önceki seçim
  ve menü sahnesi geri yüklenir. Oyun sürerken önizleme kapalı. hamleOyna kullanılmaz (istatistik/kayıt yok).
  Güncelleme: önizlemede ARENA | ORDU sekmeleri; tüm arena ve ordular (kilitliler dahil) gezilir, tahta ve taşlar
  bağımsız değişir, üstte kombinasyon satırı ("Saray · Osmanlı", kilitli olanda kilit). "Bu kombinasyonu seç" ikisini
  birden seçer; biri kilitliyse "Kilidi aç" önce onun Premium penceresini açar. Kapanışta kartlar gerçek seçimle eşitlenir.

### 8.18 Yenileme hızı, ısınma koruması, Oyun Ayarları penceresi (4 Ekim 2026)
- 3 Ekim ısınma düzeltmesi çizimi her kademede ~60 Hz'e sabitlemişti → 120 Hz ekranda akıcılık düştü (sahibin
  denemesi). Artık `KADEME[..].hz`: **Yüksek = 0 (ekranın en yükseği; 120/90)**, Orta/Düşük = 60.
  Yüksek'te Kotlin `AndroidEkran.yenileme(true)` en hızlı ekran modunu ister (`preferredDisplayModeId`).
  Telefonda ölçüldü: Yüksek'te rAF 121/sn, ekran 120 Hz modu.
- **Isınma koruması:** `PowerManager` sıcaklık durumu ≥2 (orta) → parçacıklar kapalı, çizim 60, ekran modu
  sisteme; soğuyunca geri (`window.isiDurumu`, `isiKoruma`, `kareMs()`). Kullanıcıya kısa bilgi balonu.
- **Oyun Ayarları:** ana menüde dil/tema yanında dişli; çevrimiçi ekranda "Animasyon · Grafik (Hz)" satırı.
  İkisi de aynı pencereyi açar (savaş animasyonu + grafik). `grafikAyarla()` / `sahneAyarla()` her yeri eşitler,
  grafik seçimi `localStorage.grafikKademe`.

### 8.22 Google Play Faturalandırma (4 Ekim 2026)
- billing-ktx 7.1.1. Ürün: **`chess64_premium`** (uygulama içi, tek seferlik, tüketilmez) — Play Console'da AYNI
  kimlikle oluşturulmalı. Açılışta sahip olunanlar sorgulanır (silip kuran Premium'u geri alır, mesajsız:
  `premiumGeriYuklendi`); yeni alımda `satinAlmaSonucu('1')`. PURCHASED alımlar onaylanır (3 gün kuralı).
  Premium penceresinde Google'dan gelen yerel fiyat gösterilir (`premiumFiyat`). Ürün yokken "yakında" mesajı.
- versionCode 3 / versionName 1.4.
- Kalan: Console'da ödeme profili kontrolü, AAB'nin bir test kanalına yüklenmesi, ürünün oluşturulması ve fiyatı.
- 4 Ekim 2026 genel tur: 8 ana ekran + oyun içi (HUD, seçenekler, yardım, oyun sonu, lisanslar) telefonda
  kontrol edildi, sorun yok. İmzalı `bundleRelease` derleniyor (yükleme anahtarı CN=Emre, O=Sah Dustu).
  Mağaza görselleri 8'e çıktı (8. = canlı önizleme), menü görüntüleri dişli düğmeli hâliyle yenilendi.

### 8.23 Çevrimiçi sayacı + "Uygun rakip bulunamadı" (4 Ekim 2026)
- Giriş yapmış oyuncu uygulama açıkken 2 dk'da bir `cevrimici/{uid}` = {ts: sunucu saati} yazar (girişte ve
  çevrimiçi ekranı açılınca da). Bekleme ekranında "N oyuncu çevrimiçi" (son 5 dk, en çok 100+).
  Kural canlıda (yalnız kendi belgesi, yalnız `ts`, `ts == request.time`). Okuma maliyeti: sayım başına ≤100.
- Rastgele eşleşmede 60 sn rakip yoksa "Uygun rakip bulunamadı": puana uygun, açıkça **BOT** rozetli rakip
  (Çaylak Piyon ~800 kolay / Bilge At ~1200 orta / Usta Vezir ~1600 zor) ya da "Beklemeye devam et".
  Bot maçı yerel yapay zekâ oyunu (aynı süre), çevrimiçi puanı etkilemez. Gerçek oyuncu gibi gösterilen bot
  YOK — mağaza "aldatıcı davranış" riski ve liderlik tablosu yüzünden sahibiyle bilerek böyle kararlaştırıldı.
- Emülatörde: sayaç, kural, panel ve bot maçı (havuzdan çıkış, zorluk, süre) doğrulandı; canlıda sayaç 1.

### 8.24 Bulmacalar: 589 bulmaca + Günün Bulmacası; çevrimiçi düğmeler; web (4 Ekim 2026)
- Lichess açık bulmaca veritabanından (CC0) 550 mat bulmacası (200/200/150), ≥500 oynanma, ≥%85 beğeni,
  sapma ≤80; zorluğa eşit yayılım; her çözüm python-chess ile mat doğrulandı. `assets/bulmacalar.js`
  (eski 39 korunur, FEN ile birleşir). Seçim aracı `araclar/bulmaca-sec.py`. Lisanslar ekranında teşekkür.
- "Günün Bulmacası": herkese aynı, havuz p 900-1900, sabit tohumlu karıştırma + UTC gün; çözülünce
  `localStorage.gunlukCozulen`. Kategoride ilk çözülmemişten başlanır; çözülen listesi sınırı 2000.
- Mat getiren her hamle her adımda doğru sayılır (eskiden yalnız mat-1'de).
- Çevrimiçi: Rastgele Eşleş / Oda Oluştur / Katıl altta sabit (`#cvEylem`), içeriğin dibinde kalıyordu.
- GitHub Pages: `_config.yml` ile app/ vb. yayından çıkarıldı (tarayıcıda kilitler devre dışıydı, Premium
  bedavaydı); kökte tanıtım sayfası, gizlilik aynı adreste. Doğrulandı: oyun 404, privacy 200.

## 9. YAYIN ENGELLERİ (hepsi kullanıcı tarafında)

1. ✅ **GPL-3.0 kaynak yükümlülüğü** (3 Ekim 2026). Proje artık git deposu;
   tam kaynak `github.com/mrbrdkc28-bit/Sah-Dustu` `main` dalında (eski web
   yüklemelerinin geçmişi korunarak birleştirildi). Kök `index.html` GitHub Pages
   için `app/src/main/assets/index.html`'e yönlendirir.
   ⚠ `.gitignore` şunları dışlıyor, **asla commit etme**:
   `keystore.properties`, `*.jks`, `*.keystore`, `google-services.json`.
2. ✅ **Gizlilik politikası** `privacy.html` (3 Ekim 2026: 8 dil — tr, en, ru, ar, fr, de, it, zh;
   üstte dil seçici, uygulama bağlantısı `#<dil>` ile açar; AdMob ve mikrofon dahil) yayında: https://mrbrdkc28-bit.github.io/Sah-Dustu/privacy.html
   — Play Console'a bu adres girilecek.
3. ✅ **Keystore** (3 Ekim 2026): `C:/Users/Emre/sahdustu-keys/sahdustu-upload.jks`,
   şifre aynı klasörde `OKU-BENI.txt`. `keystore.properties` buna bakıyor.
   Klasör iki ayrı yere yedeklenmeli — HENÜZ YAPILMADI (otomatik kopyalama güvenlik denetimince
   engellendi; OneDrive eşitlenmiyor). Kullanıcı elle yedeklemeli. Play App Signing açılacak.
3b. ✅ **Firestore kuralları yayında** (3 Ekim 2026): `firebase deploy --only firestore:rules
   --project chess64-c6ff1` (kökteki firebase.json). Emülatörde 34/34 test + canlıda doğrulandı:
   normal kayıt geçiyor, sahte puan ve başkasının kaydına yazma reddediliyor.
4. ✅ **Play Console › Uygulama içeriği** (3 Ekim 2026) — uygulama "Chess64 – 3D Satranç" olarak açıldı,
   7 beyanın hepsi tamam: Veri güvenliği (`PLAY-VERI-GUVENLIGI.md`'deki cevaplar), gizlilik politikası,
   reklam var, reklam kimliği (Reklam + Analiz), **hedef kitle yalnız 18+** (13-17 seçilince Aile
   politikası şartları geliyordu; sohbet yüzünden bilerek dışarıda bırakıldı), oturum açma bilgileri
   (test hesabını kullanıcı girdi), resmi kurum/finans/sağlık hayır, IARC anketi → Tüm yaşlar / PEGI 3.
5. ✅ **Mağaza girişi** (3 Ekim 2026): kategori Oyun › Masa, iletişim emvmete1223@gmail.com; Türkçe
   ad/kısa/tam açıklama (`magaza/aciklama-tr.txt`), ikon `magaza/ikon-512.png`, öne çıkan görsel
   `magaza/one-cikan-1024x500.png`, 7 ekran görüntüsü `magaza/ekran-1..7.png` (1080×1920; şablon
   `magaza/sablon.html`, ham telefon görüntüleri `magaza/ham/`). Headless Chrome ile yeniden üretilebilir.
   Kalan: **kapalı test** (en az 12 test kullanıcısı, 14 gün) → AAB yükleme, test kullanıcı listesi.

---

## 10. Lisanslar

Uygulama **GPL-3.0**'a tabidir (Stockfish nedeniyle). `KREDILER.txt` uygulama
içinde gösterilir ve şunları kapsar:

- **Stockfish** (stockfish.js, Nathan Rugg derlemesi) — GPL-3.0
- **Cburnett 2B taş seti** — GPLv2+ (Lichess varsayılanı, değiştirilmedi)
- **13 GLB taş seti** — CC-BY-4.0, tamamı atıflı (kanıt: gömülü GLB metadata'sı)
- Kalan 2 set — **KayKit**, CC0, atıf gerekmiyor

Bu konu bir kez yanlışlıkla "eksik" diye açıldı (7.7). **Lisanslar tamam.**

---

## 11. Çalışma biçimi / kod kuralları

- **Tanımlayıcılar ve yorumlar Türkçe.** (`hamleOyna`, `vurguTemizle`, `tasRenkleri`…)
- Yorumlar **ne yaptığını değil, neden öyle yapıldığını** anlatır; özellikle
  bir hatanın izini taşıyanlar korunmalı.
- Kotlin dosyasında Türkçe karakter kullanılmıyor (`baslatildi`, `tanici`…).
- `index.html` tek dosya; düzenleme betikle (Python `str.replace`) yapılıyor,
  her değişiklikten sonra tüm `<script>` blokları `node --check` ile doğrulanıyor.
- Değişiklik uygulamadan **önce sor** — kullanıcının açık talebi.
  Kullanıcı ayrıca doğrudan, övgüsüz ve iddiaların güven etiketli
  ([Kesin]/[Muhtemel]/[Tahmin]) olduğu yanıt istiyor.

---

## 12. Yeni sohbete başlarken

1. Bu dosyayı proje bilgi tabanına yükle.
2. Cowork kullanıyorsan zip yerine **klasörü bağla**:
   `C:\Users\Emre\Desktop\SahDustu` — zip bayatlar, klasör bayatlamaz.
3. Derleme, imzalama ve GitHub'a yükleme **sende**: asistan senin makinende
   Gradle/keytool/git çalıştıramıyor.
4. **GÜNCEL DURUM için dosyanın EN SONUNDAKİ "13. OTURUM DEVRİ" bölümünü oku** (en yeni bilgi orada;
   bu bölümdeki eski maddeler Ekim 2026'dan kalma).

### 8.25 Değerlendirme düzeltmesi (4 Ekim 2026)
- Doğruluk formülü Lichess ile aynı; dokunulmadı.
- "Parlak" artık yalnızca gerçek fedada verilir: `seeKare`/`fedaHesapla` (değiş-tokuş hesabı) net ≥2 puan kayıp arar. Geri almalar (5.Qxf3, Nxb8) artık parlak değil; Opera oyununda 13.Rxd7 ve 16.Qb8+ parlak.
- Stockfish MultiPV 2, derinlik 12, her konum bir kez. "Harika" = ikinci en iyi hamle ≥%15 beklenen puan kaybettiriyor; geri alma sayılmaz.
- `hamleAciklama` hamleye özel cümle ekler: kaçırılan mat, izin verilen mat, kaçırılan taş kazancı, asılı bırakılan taş (takaslar hariç), "tek yol" (üstünlük/denge/direnme).
- İnceleme ekranı (`inceleStockfishDoldur`) aynı ölçüte bağlandı. Oyun içi "göz alıcı" da gerçek fedaya bakıyor.
- Süre: 33 yarım hamle ≈14 sn (eskisi 2 sn, ama yanlış sonuçlu).

### 8.26 Tahtada inceleme paneli yenilendi (4 Ekim 2026)
- Alt sayfa (yuvarlak üst köşe, opak), yuvarlak kontroller, altın Oynat.
- "Gidişat" grafiği: beyazın kazanma olasılığı; parlak/harika/hata/vahim/kaçırılan noktaları; dokun/sürükle = o hamleye git.
- Yorum kartı sınıf rengine bürünür (rozet, çerçeve, hafif ışıma), hamle değişince kısa giriş animasyonu.
- Panel tahtayı örtmesin diye kamera `setViewOffset` ile yukarı kaydırılır (`inceleGorunumAyarla`, yalnızca artar); rakip şeridi gizlenir, çevirme düğmesi yukarı alınır.
- TR/EN değiştirince somut açıklama (`k._ekDil`) artık kaybolmuyor.

### 8.27 Oyun sonu karnesi + tahta simgeleri + analiz tutarlılığı (4 Ekim 2026)
- Oyun sonu: opak katmanlı arka plan (oyun arayüzü gizlenir), SEN/RAKİP doğruluk halkaları, "33 hamle · açılış" satırı,
  sınıf sayıları karo ızgara, koç/seviye/evre/kilit anlar aynı dilde (Manrope gövde, Cinzel rakam). Kilit anlarda notasyon artık büyük harfe dönmüyor.
- Tahta: kare vurgusu renkli kare boyaması; sınıf rozeti 256 px, sRGB, ton eşlemesiz, belirme animasyonu; "daha iyisi" düz kalın yeşil ok.
- Analiz: SF istekleri sıralı (kuyruk), her aramadan önce `ucinewgame` (aynı oyun = aynı karne).
  Motor Stockfish 18 *Lite*: 12 derinlikte bazı fedaları görmüyor (15.Fxd7+ sahte "vahim"). `skorTutarla`: hata/vahim adayında
  rakibin en iyi iki cevabı oynanıp torun konumlar aranır, hamlenin değeri bunların bize en kötüsü. Opera ≈ 22 sn.

### 8.28 Dikey oyun ekranı: araç rafı, mikrofon aç/kapa, oyun sonu hep dikey (4 Ekim 2026)
- Dikeyde gizli olan 2B / Taş adı / Sahne / Yardım + Döndür, tahta ile alt şerit arasında etiketli simge rafında (`#aracRafi`,
  asıl düğmelerin vekilleri; durum/görünürlük MutationObserver ile aynalanır). Yüzen yön düğmesi dikey oyunda gizli (incelemede görünür).
- Alt panel: boş liste kalktı, Geri/İleri/Son hap-yuvarlak. Şerit başlığı (RAKİP/SEN) kayan alanın dışında.
- Mikrofon (`#btnSesKomut`) cihaz destekliyorsa hep görünür; kapalıyken üstü çizili. Kapalı→dokun: açılır (daha önce kurulduysa
  sihirbazsız). Eller serbest/uyandırma: dokun = kapat. Bas-konuş: basılı tut = dinle, kısa dokunuş = "kapat" seçeneği.
  Kapatınca geç gelen "dinliyor" olayı mikrofonu yeniden kapatır.
- Oyun sonu ekranı (`#son`) da analiz gibi hep dikey; kapatınca oyunun yönüne dönülür (telefonda doğrulandı).

### 8.29 Eller serbest sesli oynamada taş sesleri (4 Ekim 2026)
- Sebep: efektler `new Audio().play()` (medya oynatıcı) ile çalıyordu; Android ses odağına tabi. Eller serbestte hamleden hemen sonra
  tanıyıcı odağı "özel" (TRANSIENT_EXCLUSIVE) alıyor, WebView kısa sesi duraklatıyordu.
- Çözüm: `Ses.cal` aynı `sfx/*.mp3` dosyalarını bir kez çözüp WebAudio tamponuyla çalar (`tamponYukle`/`tamponCal`); dosya yoksa eski
  zincir (gömülü veri → sentez). `sesAc` askıdaki ses bağlamını her seferinde uyandırır.
- Telefonda ölçüldü: dinleme sırasında uygulama artık ses odağı istemiyor, ses izi normal seviyede aktif.

### 8.30 Mikrofon bip döngüsü + raf üstte (4 Ekim 2026)
- HATA: mikrofon kapatılınca (oyundan çıkılsa bile) ~0.8 sn'de bir tanıyıcı açılış bipi. Sebep Kotlin'de: `iptal()` taniciyi kapatınca
  ERROR_CLIENT geliyor, onError bunu "bozuk örnek" sanıp 420 ms sonra yeniden açıyordu; onReadyForSpeech tekrar sayacını sıfırladığı için
  döngü bitmiyordu. Çözüm: `dinlemeIstegi` bayrağı (dinle/dinleSurekli açar, iptal/onPause kapatır); `dinlemeBaslat` ve onError ona bakar.
  Telefonda doğrulandı: kapatınca ve menüde tanıyıcı bir daha açılmıyor; bildirim/zil sesi kısık kalmıyor.
- Araç rafı dikeyde artık üst çubuğun altında ikinci sıra (hbtn-simge sınıfları, konum JS ile Menü düğmesinin altına; rakip şeridi de
  rafın altına iner).

### 8.31 Dikey üst çubuk tek sıra, Menü/Ayarlar altta (4 Ekim 2026, sahibin tarifi)
- Ayrı araç rafı kaldırıldı. Dikeyde #hud iki satır: üstte tam genişlik eşit paylı Sesli · Ses · Döndür · 2B · Taş adı · Sahne · Yardım
  (.ikincil'ler dikeyde de görünür; bulmacanın inline display:none'u korunur), altında sıra göstergesi (BEYAZ/SİYAH).
- Menü ve Ayarlar dikeyde alt gezinme sırasının uçlarında (#nMenu / #nAyar vekilleri); üst çubuktaki asıllar dikeyde gizli.
- Döndür (#btnYonDikey) her iki yönde üst çubukta; yüzen #yonBtn yalnız incelemede. Rakip şeridi sıra göstergesinin altına
  JS ile oturur (şeridin güvenli alan kenar boşluğu düşülür).

### 8.32 Gizle/Aç, karne B yerleşimi, analiz animasyonu (4 Ekim 2026)
- `#gizleBtn`: Sahne düğmesinin altında hap (iki yön). Basınca #hud, alt gezinme (#notKontrol) ve esir şeridi visibility ile gizlenir;
  notasyon (şeritler, yatay yan listeler) kalır. Gizliyken "Aç". `localStorage.araclarGizli`.
- Dikey üst çubukta Sesli/Ses/Döndür hizası düzeldi (flex). Sohbet/Berabere yalnız çevrimiçi (iki yön). Yeni Oyun üst çubuktan kalktı (iki yön).
- Karne (sahibin seçimi B): sınıf kutuları halkaların hemen altında; sonra not, koç, seviye, evreler, kilit anlar.
- Analiz sürerken halkaların yerinde 5×3 mini tahtada altın at/fil/kale kendi kurallarıyla kayar (`analizTahtasiBaslat`),
  "Stockfish inceliyor… %N" + ilerleme çubuğu (`otoAnalizNotYaz` yüzdeyi okur).
- Not: çevrimiçi dikeyde 9 düğme sığıyor ama "Berabere"/"Döndür" etiketleri kısalıyor (BERAB…).
- (8.32 ek) Dikeyde Sohbet ve Döndür ikinci satırın ortasında hap olarak (#hudOrta; JS ile taşınır, yatayda yerine döner).
  Üst sırada yazılar artık kesilmiyor (çevrimiçi 7 düğme).

### 8.33 Hamle sesi: ahşap taş (sentez) (4 Ekim 2026)
- Eski `sfx/hamle.mp3` çok tiz/metalikti (sıfır geçişi ~14.800/sn). Sahibin 3 aday arasından seçtiği "ahşap taş" (B) artık oyunun içinde
  sentezleniyor: `SENTEZ.hamle` → `ahsapTok` (tarif: scratchpad ses/uret.py). `tamponYukle` önce SENTEZ'e bakar; dosya kullanılmaz.
- Sıradaki: Ayarlar › Sesler — ses paketi (Klasik/Ahşap/Ordu) + taş başına seçim (seçme, hamle, yeme), ▶ dinle.

### 8.34 Taş sesleri: Klasik / Ahşap / Ordu paketleri + taş taş seçim (4 Ekim 2026)
- Yer: Oyun Ayarları › Ses grubunun altında "Taş sesleri ›" (ana menü dişlisi ve oyun içi Ayarlar'dan). Sahibin "sen karar ver" demesiyle seçildi.
- Sayfa: paket hapları (Klasik/Ahşap/Ordu; paket değişince özel seçimler sıfırlanır) + 6 taş × (Seçme, Hamle, Yeme) hücreleri;
  hücreye dokun = sıradaki pakete geç ve dinle; "Varsayılana dön". localStorage `tasSesleri` {paket, ozel}.
- Ses API: `Ses.sec(t)`, `Ses.hamle(t)`, `Ses.yeme(t,kurban)`, `Ses.dinle(t,an,paket)`. Klasik = eski mp3'ler (hamle ahşap sentez).
- Ahşap: `ah_<an>_<t>` sentez, taşa göre ton (AH_OLCEK). Ordu: `sfx/ordu/<t>_<an>.ogg` (Kenney RPG Audio + Impact Sounds, BigSoundBank;
  hepsi CC0, kaynak listesi sfx/ordu/KAYNAK.txt), oyunda kırpılır (`kirp`). Lisanslar ekranına teşekkür eklendi. Fildişi tema renkleri ayrı.
- Varsayılan paket Klasik.

### 8.35 Beş yeni 3B ordu (Sketchfab CC-BY 4.0) (5 Ekim 2026)
- Lewis (nebulousflynn), Samuray (3DWorkbench), Turnuva = gercektam (BenAissa_Karim), Zarif Klasik = klasikset (brendanwood872),
  Çizgi Film = cizgi (CYX1122). Premium (BEDAVA_ORDU'da değil). Atıflar Lisanslar ekranında + KREDILER.txt + GLB asset.extras.
- Hepsi başlangıç dizilişindeki tek sahneydi. Ayırma aracı: scratchpad `setler/bol.mjs` (gltf-transform): kare kümeleme, sıra/sütun
  ekseni, beyaz taraf (malzeme adı/parlaklık, gerekirse elle: samuray `-z`), d=vezir e=şah; taş xz merkez + taban y=0'a alınır;
  siyah taşlar kaynakta beyaza dönük olduğu için 180° çevrilip kaydedilir (yoksa at yönü kuralı bozuluyordu). Dokular 1024 (Lewis 512).
- Kaynakta şah/vezir yeri ters olanlar elle takaslandı: klasikset w+b, cizgi b. At yönü (A tablosu): lewis PI/2, samuray PI,
  gercektam PI/2, klasikset -PI/2, cizgi PI — telefonda gözle doğrulandı.
- Önizlemeler 8.15'teki tarifle çekildi (416x256 webp). Modeller toplam ~29 MB eklendi (APK ~60 MB). Kasarsa ağırlar (Lewis, Turnuva,
  Zarif) çıkarılabilir — sahibin kararı.
- Bekleyen: Cam taşlar (tek parça, geometri ayrıştırma gerek) ve Cam tahta (şah yerinden oynamış) indirildi, henüz eklenmedi.
- (8.35 ek) Kristal = camtas (Yanez-Designs "Glass Chess Pieces", CC-BY): kaynak 6 taş tek ağdı; `setler/camtas_bol.mjs` bağlı
  bileşenlere ayırıp z konumuna göre grupladı (p r n b k q), siyah = aynı şekil füme cam. ~650 KB. At yönü -PI/2.
- Altın & Cam (camtahta) denendi ve ÇIKARILDI: altın malzeme r128'de beyaz görünüyor, şah kaynakta yerinden oynamış; en ağır set.
  `bol.mjs`'e ELLE (elle eşleme) ve meshoptimizer sadeleştirme (UCGEN_MAKS, SADE_HATA) eklendi.
- (8.35 ek) İki yeni arena: Lewis Tahtası (lewismasa, tahta_lewis.glb) ve Zarif Masa (zarifmasa, tahta_klasikset.glb), premium.
  `bol.mjs` TAHTA modu: taş olmayan parçalar, kare=1 birim, merkez, üst yüzey y=0; tahtaDon PI/2 (a1 koyu). Samuray ve Turnuva
  tahtaları denendi, ÇIKARILDI: kendi basılı koordinatları kare renkleri doğru yönde hiç tutmuyor, uygulamanınkiyle çakışıyor.
  Arena önizlemeleri 8.15 tarifiyle (pitch .40 yaw .75 uzak 11).

### 8.36 Porselen + Mermer (ordu ve tahta) ve tahta yönü ölçümü (5 Ekim 2026)
- Sketchfab tahta taraması ("chessboard" vb., 124 aday). Taşlarıyla gelen iki tahta: Yanez-Designs "Chess Board" → ordu Porselen (yanez,
  beyaz taraf elle -x) + arena Siyah Mermer Masa (yanezmasa); foggy_123 "Marble Chess Board" → ordu Mermer (mermer, dokular 512) +
  arena Mermer Tahta (mermermasa). Hepsi CC-BY, atıflar eklendi.
- TAHTA YÖNÜ ARTIK ÖLÇÜLÜYOR: a1/h1 karelerinin köşesi kareKonum + camera.project ile ekrana düşürülüp ekran görüntüsünden parlaklık okunur.
  Gözle okuma iki kez yanılttı. Ölçülen doğru tahtaDon: lewismasa 0 (düzeltildi), zarifmasa PI/2, yanezmasa PI/2, mermermasa 0;
  kontrol olarak ustamasa PI/2 (mevcutla aynı → yöntem doğru).
- İndirilip KULLANILMAYAN tahtalar (scratchpad setler/tahta_ham): julia ve klasiktahta (taşlar türlerine göre birleşik), clarence/camay/starov
  (yalnız tahta, oyun alanı ölçeği elle bulunmalı).

### 8.37 Ses kütüphanesi: 59 Freesound CC0 kesiti + Gerçek / Savaş paketleri (5 Ekim 2026)
- sfx/kutu/<kat>_<nn>.ogg (481 KB): satranç taşı 19, nal 11, kılıç 8, zırh 9, taş sürtme 7, davul 5. Kaynaklar sfx/kutu/KAYNAK.txt.
  Kesitler scratchpad fs/kes.py + disa.py ile (baş sessizliği atılır, ≤1 sn, tepe .75); oyunda ek kırpma yok.
- Paketler artık 5: Klasik, Ahşap, Ordu, Gerçek (gerçek tahta kayıtları), Savaş (nal/kılıç/zırh/taş/davul). Gerçek ve Savaş,
  kütüphanenin tarifidir (PAKET_TARIF, "anahtar:gecikme:kazanç + …"; yemede iki vuruş). TS.ozel değeri 'kt_nal_03' de olabilir.
- Taş sesleri sayfasında hücreye dokununca seçim görünümü açılır: 5 paket + 59 numaralı düğme; dokun = seç ve dinle.

### 8.38 Kakma tahtalar: Gül Ağacı, Meşe ve Abanoz, Duman (5 Ekim 2026)
- Poly Haven CC0 ahşap kaplamaları (1k diffuse) kare kare dizildi: scratchpad ph/kakma.py (her kare dokunun rastgele yerinden,
  koyu karelerde damar 90°, ince birleşim çizgisi). dokular/tahta_{gul,abanoz,duman}.jpg + cerceve_*.jpg (çerçeve de ahşap).
- YENİ alanlar: cerceveDoku (çerçeve dokusu) ve dokuTon (dokuyu çarpan renk). Sahne ışığı açık ahşabı bembeyaz yapıyordu;
  gri kısma rengi soldurdu, sıcak ton krem tuttu (telefonda denendi). Yön ölçüldü: a1 koyu, h1 açık (üçü de doğru).

### 8.39 Eski orduların denetimi ve yeniden üretimi (5 Ekim 2026)
- 11 eski ordu stüdyoda (12 taş yan yana) çizilip kaynaklarla (İndirilenler/*.glb) karşılaştırıldı. Eski boru hattı:
  aşırı sadeleştirme (Criistinaa 878k → taş başına 4-17k; at kırıktı) ve uydurma "tepe_altin/tepe_vurgu" boyası (at/fil başında lekeler).
- YENİDEN ÜRETİLDİ (kaynaktan, taş başına ≤60k üçgen, orijinal malzeme): gercek3 (Criistinaa; kaynakta tek at/kale ve iki açık fil
  var → karşı renk malzemesiyle), gercek4 (cmzw), gercek6 (Verfassen), gercek7 (3DVISIONROSCA; renk elle: kaynak düz beyaz;
  şah 3 iç içe kabuktur, üçü birlikte), retropc (dark_igorek), sade (duck123acb), lowpoly (Bharad). gercek5: kaynak bulunamadı
  (yazar bilgisi yok — LİSANS AÇIĞI, kaynağı bulunmalı), yalnız sahte altın kaldırıldı. c2: kaynakta tek takım var, renkli
  taraflar eskiden üretilmişti; dokunulmadı.
- ARAÇ: scratchpad setler/sec.mjs (düğüm adıyla seçim, "m" malzeme, "renk", "don"), kucult.mjs + denet/gonder.sh + izgara.js
  (kaynağı telefonda parça parça numaralı çizdirme), denet/dizi_sablon.js (stüdyo dizisi; dokular yüklenmeden çizmesin diye 2.5 sn bekler —
  son yüklenen taş siyah görünüyordu, yanlış alarm verdi).
- glbCoz artık emissiveTexture + KHR_materials_emissive_strength okur: Retro Piksel taşları düz beyaz parlıyordu (siyah şah beyazdı).
- At yönü ölçüldü (yan yana görüntü): lowpoly 0, retropc PI, gercek5 -PI/2; gercek5_n_b ve sade_n_b dosyaları 180° çevrildi
  (siyah at beyazla aynı yöne bakıyordu). Ordu önizlemeleri yeniden çekildi. APK ~96 MB.

### 8.40 Eski tahtaların denetimi (5 Ekim 2026)
- Retro Salon: tahta_retro.glb eski araçla 2110 → 1152 üçgene sadeleştirilmişti; kenarda yeşil sivri parçalar oluşmuştu.
  Kaynaktan (retropc_chess.glb, bol.mjs TAHTA=1) yeniden çıkarıldı.
- Dokulu tahtalara dokuTon + ahşap çerçeve: Gerçek Masa [.42,.34,.28] + abanoz, Ahşap Turnuva [.7,.6,.5] + abanoz,
  Mermer Salon [.62,.62,.65] + füme (beyaz kareler bembeyazdı, damar görünmüyordu).
- Gerçek Masa (deri) 90° tersti (a1 açık): dokulu tahtalar da artık tahtaDon alır; deriye PI/2 verildi. Ölçüm: taşlar gizli,
  tepeden; deride parlaklık yakın olduğu için kırmızı-mavi farkıyla doğrulandı (a1 kahve, h1 turuncu).
- Ölçülen ve doğru: Ahşap Turnuva, Retro, Mermer Salon, Oyma, Usta, Gül Ağacı. Oyma Tahta: kaynak (Criistinaa) düz renkli bir küp;
  kenarlarına da kare basılı, "el oyması ahşap" açıklamasını karşılamıyor — sahibe soruldu.

### 8.41 Savaş sahneleri v2 + Oyma Tahta kaplaması (5 Ekim 2026)
- Savaş sahnesi baştan yazıldı (index.html "SAVAŞ SAHNESİ EFEKTLERİ v2"): kir() yenen taşı KENDİ üçgenlerinden 16 parçaya böler
  (malzeme/doku korunur, seker, söner); kivilcim() GPU nokta shader'ı (yumuşak, kare değil); duman() sprite bulutları; sokHalka,
  yanikIzi (yumuşak doku), efektIsik (arenada hep var, şiddet 0 → ışık sayısı değişmez, shader yeniden derlenmez). Hepsi tween
  ilerlemesinden dt alır (120 Hz'de hızlanmaz, ağır çekime uyar), grafik kademesine göre adet (EFK.k).
- Sahneler mesafeye duyarlı: kale (geri tepme, namlu alevi, duman izli gülle, yay = .45+d*.15), at (çömelme, sıçrayış, toz),
  fil (filden hedefe yay çizen büyü akımı → sarmal → taş ışıyıp süzülerek dağılır), vezir (güç toplama → çekirdek+parıltı ışın),
  şah (göğe güç, gök kararır, dallanan tüp şimşek ×3), piyon (hamle, kıvılcım, devrilme).
- killCam kadrajı: uzak alımda hedef ekran dışında kalıyordu (kayıtta görüldü). Kamera saldıranın arkasından/çaprazından bakar,
  uzaklık sayısal bulunur (iki taşın tabanı/tepesi, yay tepesi, patlama alanı güvenli bölgeye girene dek). Yaw en kısa yoldan.
- Telefonda (Yüksek): 6 sahne, kare medyan 13 ms, p95 29 ms. Flaş .32, vuruş ışığı ×.65 (ekran bembeyaz oluyordu).
- Oyma Tahta: tahta_oyma.glb tik (açık) + gül ağacı (koyu) Poly Haven kaplamasıyla kaplandı (setler/oyma_kapla.mjs: kare başına
  rastgele kesit, koyuda damar 90°, yanlarda ayrı izdüşüm, UV [0,1] içinde — ayrıştırıcı ClampToEdge kullanır). Yön ölçüldü (a1 koyu).

### 8.42 Menü sözleri (5 Ekim 2026)
- "Satranç her şeydir." yerine dönen sözler (index.html SOZLER/SOZ_YAZAR, 28 söz, 8 dil; 2. turda +11: Fischer, Steinitz, Tarrasch, Capablanca, Lasker, Tal, Alekhine, Tartakower, Franklin, Sun Tzu ×2 — Kasparov sahibin isteğiyle alınmadı; süre en az 15 sn, menüye her dönüşte yeni söz): Fischer, Philidor, Lasker, Tartakower ×2,
  Nimzowitsch, Chernev, Capablanca, Tarrasch, Tal, Goethe, Hint ve İtalyan atasözü, Sun Tzu ×2, Franklin. Kaynağı şüpheli sözler alınmadı.
- Aynı el yazısı/renk döngüsü; altında yazar (büyük harf dönüşümü YOK: Türkçe kural "FİSCHER" yapıyordu). Uzunluğa göre yazı
  24→~15 px, alan min-height 84px (kartlar oynamaz), süre max(10 sn, 4.5 sn + 85 ms/harf), karışık sıra. Dil değişince aynı söz yeni dilde.
  window.sozGoster(k) deneme içindir. Açılış ekranındaki "Satranç her şeydir." aynen kaldı.
- Söz yazı tipi (sahibin seçimi): Cormorant Garamond İtalik 500 ('SozYazi', lib/fonts, OFL) + Arapça Amiri; Çince sistem serif.
  Düz (eğiklik kaldırıldı), taban 24.5 px, text-wrap:balance, alan tam genişlik. 28 sözün hepsi telefonda en çok 2 satır.
  Not: eski 'SloganYazi' (Great Vibes) yalnız "Satranç her şeydir." harflerini içeren alt kümedir; açılış ekranında kalıyor.
- Menü ekrana sığmıyordu (sözler alanı + yeni font: içerik 117 px uzun, kullanıcı rozeti ve alt dil/tema satırı kesiliyordu).
  Arkadaşlar kartı ana menüden kalktı → Profil ekranında #istArkadas düğmesi (arkadaş ekranı profilin üstünde açılır, z 45,
  kapanınca profile dönülür). Boşluklar: anaBaslik 20, kartlar 8, altSecim 10, söz alanı min 70. 6 temada scrollH = clientH.
  DİKKAT: classList.remove yokken de "class" kaydı üretir; kendi sınıfını değiştiren MutationObserver'da contains kontrolü şart
  (yoksa sonsuz döngü, sayfa donar — bu oturumda yaşandı ve düzeltildi).

### 8.43 Sinematik açılış (5 Ekim 2026)
- Klasik açılış (taşlar + boya + logo) aynen oynar; ardından (index.html, #acilisPerde'nin hemen altındaki betik): taş sırası ve logo
  yukarı süzülür, tahtanın (dokular/tahta_abanoz.jpg) iki yarısı üstten/alttan gelip ortada çarpışır — tuvalde kızgın kırık dikiş,
  kıvılcım, kor, şok halkası, sarsıntı, flaş, gümbürtü (WebAudio). Siyah şah h8'e, sonra renkli taşlar sıradaki yerlerinden yay
  çizerek: piyon h6, at f5, fil f8, kale g1, şah e3, vezir g7 = MAT (vezir f8/h6/f5/g1'den korunur; ön pozisyon yasal). Şah kızarıp
  devrilir, "ŞAH MAT" (8 dil) belirir, perde kalkar. Toplam ~10.5 sn, dokununca atlanır.
- Ayarlar › "Açılış animasyonu": Sinematik (varsayılan) / Klasik (localStorage.acilisTur). Hareket azaltma açıksa klasik.
- window.ACILIS_MS / ACILIS_KURULUM_MS: 3B ağır kurulum mat sonrası durgun ana alındı (animasyon takılmasın).
  Giriş/menü açılışı artık perdeBittiginde(fn) ile perdenin kapanmasına bağlı (sabit 5.8 sn değil; dokununca hemen açılır).

### 8.44 Menü/başlık, açılış takılmaları, atlama, geri tuşu, sıralama (5 Ekim 2026)
- Menü başlığı: sola yaslıydı ve kullanıcı rozetiyle kesişiyordu → ortalı (harf aralığı dengeli), rozetin altında (anaBaslik 34 px);
  söz alanı sabit 82 px (1↔2 satır geçişinde başlık kıpırdıyordu). Kart iç boşluğu 10 px, #altSecim 10 px → 6 temada tam sığıyor.
- Açılış: 3B kurulum vezir inişine denk geliyordu (~0.7 sn donma) → ACILIS_KURULUM_MS = TMAT+1320 (şah devrildikten sonra).
  Çarpışma anı 93 ms → ≤35 ms: gürültü tamponları önceden, tahta ölçek darbesi kaldırıldı, tuval önceden ısıtılıyor.
  window.__acKare: açılışta 250 ms dilimlerinde en uzun kare (ölçüm için).
- Dokunarak atlama: aynı dokunuşun click'i alttaki menü kartını açıyordu → perdeye basıldıktan sonra 700 ms tıklamalar yutulur.
- Geri tuşu (geriTusu): önce açık olanı kapatır — secimSayfa (ses seçici → taş sesleri → ayarlar → kapat; zorunluda kapanmaz),
  cvAyarPop, davetPop, analiz ekranı, arkadaşlar, lisanslar. Oyun içinde ayarlar açıkken artık oyundan çıkmıyor.
- Ordular: Gerçekçi V (gercek5, kaynağı belirsizdi) kaldırıldı. Sıra: klasik (ücretsiz), Çizgi Film, Kristal, sonra diğerleri.
  Arenalar: harp ve retro (ücretsiz), Gül Ağacı, sonra diğerleri. Seçimler kimlikle saklandığı için sıra değişimi güvenli.

### 8.45 2B görünüm: inceleme ve hamle hissi (8 Ekim 2026, telefonda doğrulandı)
- **İncelemede 2B/3B geçişi tahtayı bozuyordu.** Üç sebep: (1) `duzKatmanKur` Motor'u okuyordu; incelemede Motor
  sıfırlanmış/canlı konumdaydı → plakalar yanlış konum (çoğu zaman başlangıç). Artık `duzGorunenKonum()` gösterilen
  konumu `konumGecmisi`'nden okur; `konumGoster` 2B'de katmanı da yeniler. (2) `kameraGuncelle` incelemede yalnız
  bakış hedefini kaydırıyordu; tam tepeden (pitch 1.55) bu kamerayı dikeyin ötesine eğip tahtayı 180° çeviriyordu →
  2B'de kamera hedefle birlikte kaydırılır. (3) Düz tahta panelin üstüne sığmıyordu → `inceleGorunumAyarla` 2B'de
  `window._duzIncKadraj` (uzaklık + kayma) ölçer, tahta üst çubuk ile panel arasına sığar.
- `dahaIyiOkGoster` Motor'u başlangıçta bırakıyordu (incelemeden çıkınca tahta başa dönüyordu) → canlı konuma geri getirir.
- **2B hamle hissi:** eskiden 2B'de animasyon yoktu, katman her hamlede baştan kuruluyordu (ışınlanma; animasyon
  kapalıyken yeme fark edilmiyordu). `duzKaydir`: plaka kayar ve hafif kabarır, yenen taş ezilip söner, karede kırmızı
  dalga (`duzYemeDalgasi`), rokta kale de kayar. Plaka geometri/malzemesi ortak (eskiden her hamlede 32 yeni geometri
  + malzeme sızıyordu). Bulmacada 2B katman yenilenmiyordu ve oyuncunun yediği 3B taş kalıyordu → düzeltildi.

### 8.46 Varsayılan Yüksek · 60 Hz, Yüksek'te yenileme hızı seçimi (8 Ekim 2026)
- Sahibin kararı: satrançta 120 Hz'in farkı az, tüketimi belirgin. Varsayılan kademe artık herkes için **Yüksek**
  (çekirdek sayısına göre seçim kaldırıldı); Yüksek'in yenileme hızı ayrı ayar `yuksekHz` ('60' varsayılan | 'maks'),
  `localStorage.yuksekHz`. `tamHizMi()` / `cizimHz()` / `yuksekHzAyarla()`; `kareMs` ve `yenilemeUygula` buna bakar.
  Yüksek'in diğer özellikleri (2× çözünürlük, 2048 gölge, bloom, yansıma, her karede parçacık, sürekli çizim) aynı.
- Ayarlar > Grafik altında "Yenileme hızı" (yalnız Yüksek seçiliyken ve ekran >60 Hz ise görünür).
  İlk açılış sorusunda Yüksek · 60 Hz önceden seçili; "Yüksek · <maks> Hz" ayrı seçenek (ısınma uyarısı onda).
- Ölçüm (telefon, oyun tahtası boşta): Yüksek 60 → ~56 çizim/sn, Orta → ~14. Bu cihazda sistem ayarı
  `peak_refresh_rate=60` olduğu için "maks" seçilse de ekran 60'ta kalıyor (Android izin vermiyor; kod değil).

### 8.47 Oyun içi Seçenekler: tekrarlar kalktı, Grafik eklendi (8 Ekim 2026)
- "Görünüm ve Araçlar" ızgarasında, üst barda o an GÖRÜNEN düğmenin karşılığı gizlenir (her açılışta ölçülür:
  `offsetParent`/genişlik; yön ve oyun türüne göre bar değişiyor). Sesli Oynama kısayolu `data-ust="btnSesKomut"`.
  Hepsi gizlenirse bölüm de gizlenir (`#secAraclar.bos`). Dikeyde şu an yalnız "Yeni Oyun" kalıyor.
- `#secGrafik`: Yüksek/Orta/Düşük + (Yüksek ve ekran >60 Hz ise) Yenileme hızı 60 / maks. Hamle canlandırılırken
  (`kilit`) grafik değişimi bekletilir — tahta yeniden kurulursa hareket eden taş kayboluyordu.
  `grafikYenidenKur` incelemede/geçmişte gösterilen konumu geri kurar (eskiden canlı konuma atlardı).

### 8.48 Çıkış penceresi, son hamle vurgusu, esir yığını (8 Ekim 2026, telefonda doğrulandı)
- **Sol alt düğme (`nMenu`)** artık doğrudan çıkmıyor: `#cikisPop` küçük penceresi — Yeni Oyun (`#btnYeni`'ye tıklar,
  çevrimiçide gizli) / Menüye Dön (`#btnMenu`). Geri tuşu önce bu pencereyi kapatır (`cikisPopKapat`). Seçenekler
  ızgarasındaki Yeni Oyun kaldırıldı (dikeyde ızgara boşaldığı için "Görünüm ve Araçlar" bölümü gizleniyor).
- **Notasyon:** tarafın son hamlesi `.son` (altın, kalın), oyunun en son hamlesi `.enSon` (altı çizili), eskiler soluk.
  Dikey şeritler ve yatay listeler.
- **Esir yığını (`esirGrup`, `esirYiginiKur`, `esireGonder`, `esirDogur`):** yenen taşlar tahta dışında, alan tarafın
  kenarında (z=±5.1, ölçek .6) birikir — dikeyde "senin aldıkların" altta, rakibinkiler üstte. Yığın her zaman
  `konumGecmisi`'nden türetilir (`esirListesi`, alınış sırasıyla; standart dizilişten başlamayan geçmişte sıfırdan sayar,
  bulmacada ve oyun dışında boş) → taslariDiz / konumGoster / 2B geçişinde yeniden kurulur. Canlı yemede: animasyon
  kapalı 3B'de taşın kendisi yay çizip dönerek uçar; savaş sahnesinde parçalanan taşın küçüğü kareden doğup uçar;
  2B'de plaka uçar (kabarıp küçülerek). DİKKAT: sayaçta toplam alanı `_n` — `n` at demek (ilk sürümde çakıştı).
  Yatayda boşluk iki yanda: yığın tahtanın yanında sütun (x=±5.1); beyazın aldıkları ekran solunda (BEYAZ listesi
  tarafı), siyahınkiler sağda. Ekran dönünce `resize` ile yeniden kurulur (`esirKonum`, `_esirDikey`).

### 8.49 Karar değişti: varsayılan Yüksek · ekranın en yükseği (8 Ekim 2026)
- 8.46'daki "varsayılan 60 Hz" geri alındı (sahibin kararı). `yuksekHz` kayıt yoksa 'maks'; yalnız '60' açıkça
  seçilirse 60. "maks" sabit 120 DEĞİL: `enYuksekMod()` aynı çözünürlükteki en hızlı modu ister (90 Hz ekranda 90,
  144'te 144); ekran 60 Hz ise seçenek gizli. Isınma koruması sıcakta yine 60'a indirir.
- İlk açılışta "Yüksek · En akıcı · <maks> Hz · Önerilen" önceden seçili; ikinci seçenek "Yüksek · 60 Hz · daha az
  ısınma". Varsayılan seçenekten kırmızı ısınma uyarısı kaldırıldı (önerilen seçenekte uyarı çelişiyordu).

### 8.50 Sinematik açılışta rastgele mat (8 Ekim 2026)
- `MATLAR` (17 konum, ilki eski sabit Şh8/Vg7#): her açılışta rastgele, bir öncekinden farklı (`localStorage.acilisMatSon`);
  ilk beş taşın düşüş sırası karışık, son taş matı verir (büyük iniş). Kızarma/devrilme `SK` karesinde.
- Konumlar arama programıyla bulundu (beyaz P N B R Q K + siyah şah; tek taş şah çeker; altı taşın her biri gerekli;
  şahlar bitişik değil) ve telefonda oyunun `Motor`'uyla doğrulandı: tam konum `durum()==='mat'`, matlayan olmadan
  `sahTehdit('b')===false`. Matlayan taşlar: vezir 5, kale 3, fil 3, at 3, piyon 3. YENİ KONUM EKLERKEN aynı kontrol.

### 8.51 Tahta tercihleri kalıcı (8 Ekim 2026)
- Oyun içi tahta ayarları son kullanıldığı gibi kalır (sonraki oyunda ve uygulama kapanıp açılınca):
  2B görünüm `tahta_duz`, taş adları `tahta_tasAdi` (`tahtaTercihi()`), savaş sahnesi `sahneAyari` (eskiden HER AÇILIŞTA
  açık başlıyordu; artık kayıtlı, kurulum düğmeleri de kayıtlıyı gösterir). Zaten kalıcı olanlar: ses `sesKapali`,
  Gizle `araclarGizli`, ekran yönü `oyunYonu`, grafik, Seçenekler `oyunAyar`. Sesli oynama bilerek ayrı tutuldu.
- `tahtaTercihleriniUygula()` kamera kurulduktan SONRA çağrılır: oyunaBasla, cevrimiciOyunBaslat, bulmacaGoster.
- Ekran dönünce (`yerlesimTazele`) 2B'de tepe açısı korunur (eskiden 3B açısına dönüyordu). `duzUzaklik()` = 0.92.
- **Yatay üst düğmeler:** tahtayı küçültmek yerine (sahibin tercihi) `.hud-sag` yatayda tahtanın sağındaki boşluğa
  sığacak genişlikte sağa yaslı sarılır (`max-width: 50vw - 49vh - 10px`; CSS "YATAY ÜST DÜĞMELER"); 20:9 telefonda
  iki sıra, Gizle hapı Sahne'nin altında, SİYAH paneliyle çakışmaz. 16:9 gibi daha kare ekranlarda üç sıra olabilir.
- **2B/3B düğmesi** geçilecek görünümü gösterir: 3B'de ızgara + "2B", 2B'de küp + "3B" (`duzSimgeGuncelle`);
  yatayda bu düğmenin yazısı da görünür. Eski "soluk = kapalı" görünümü kaldırıldı.

### 8.52 Açılışta baba-çocuk resmi (8 Ekim 2026)
- Sinematik açılışta taşlar düşmeye başlarken (TTAS-120) üst boşlukta, lamba ışığında satranç oynayan baba ve çocuk
  siluet resmi belirir (1.5 sn), perdeyle birlikte kalkar. **Süre değişmedi** (ACILIS_MS 10930, telefonda ölçüldü).
- Elle çizilmiş SVG, index.html'de `ACILIS_RESIM` olarak gömülü (~4.4 KB, dış dosya ve lisans yok). Düzenlenebilir
  kaynak: `araclar/acilis-resim.svg` (yorumlu). Değiştirince tek satıra sıkıştırıp `ACILIS_RESIM`'e koy.
- Kenar ışığı `feMorphology` süzgeciyle (siluet parçaları tek gövde gibi birleşir). Yerleşim: üst kenar (34 px) ile
  logo arası, `z-index:-1` ile taş sırasının arkasında; boşluk <90 px ise gösterilmez. Klasik açılışta yok.
- **Işıkla giriş:** resim iki katman — lamba (kablo + abajur) karanlıkta da görünür; `.acrIsikli` (ışık, figürler, masa,
  tahta) lamba yanınca belirir. Titreşimli açılış: yanar → söner → ~0.27 sn karanlık → kalıcı yanar (1 sn). Her yanışta
  `anahtarTik()` (WebAudio düğme sesi; ses kapalıysa çalmaz). Yumuşak açılma da denendi, sahibi titreşimliyi seçti.

### 8.53 Hamle titreşimi + fil/at/top sesleri, Destan paketi (8 Ekim 2026)
- **Titreşim** (Ayarlar): ana Açık/Kapalı'nın altında (yalnız açıkken görünür) "Hamlelerde titreşim": Kapalı (varsayılan) /
  Rakibin hamlesinde / Her hamlede (`hamleTitresim`), "Titreşim şiddeti": Hafif 14 / Orta 28 / Güçlü 50 ms
  (`titresimGuc`). Desen: hamle tek vuruş, yeme çift, şah uzun çift (`titresimDesen`). `hamleTitret()` hamleOyna'da taş
  oturunca; "rakip" = yapay zekânın/çevrimiçi rakibin hamlesi (yerel iki kişilikte her hamle). Telefonda doğrulandı.
- **Sesler:** sfx/kutu'ya fil_01-04 (fil borusu), kisneme_01-04, top_01-04 (~170 KB). Freesound CC0 HQ önizlemeden,
  spektrograma bakılarak seçildi (yapay/gürültülü adaylar elendi), scratchpad fs/kes.py ile kesildi (baş sessizliği,
  sönme, tepe .70-.75; hayvan sesleri ≤1.4 sn). Kaynaklar KAYNAK.txt; KREDILER.txt'ye Freesound eklendi (eksikti).
  KUTU'da kısa ad "Fil" DEĞİL "Fil borusu" (sözlük "Fil"i taş adı Bishop diye çevirir).
- **Destan paketi:** Savaş'ın üstüne fil seç/yeme = fil borusu, at seç/yeme = kişneme, kale yeme = top, vezir yeme = top+kılıç.
  Savaş paketi değişmedi. Taş sesleri ipucundaki ses sayısı artık hesaplanıyor.

### 8.54 Olay sesleri (başlama, şah, rok, mat) + ses düzeyi eşitleme (8 Ekim 2026)
- Taş sesleri sayfasında "Olay sesleri": her olay için Klasik (eski davranış; mat'ta klasik = başlama sesi) + 5-6 seçenek,
  dokun = seç ve dinle; "Varsayılana dön" bunları da sıfırlar. `Ses.olay(tur)`, `olaySec`, `olayDinle`, `olayAyar`;
  localStorage.olaySesleri; seçilenler sesAc'ta önyüklenir. Çağrılar: sahGosterge (şah), rok, oyunSonu+bulmaca matı
  (mat), oyunaBasla + cevrimiciOyunBaslat (başlama). Bulmaca "yanlış" uyarısı ve başarım sesi bilerek klasik.
- Kütüphaneye 21 ses (Freesound CC0): gong 3, çan 4, borazan 3, fanfar 4, tezahürat 3, kapı 4 (KAYNAK.txt). Spektrograma
  bakılarak seçildi; yavaş şişen gong, gürültü-boru, sentetik fanfar elendi; gong_03 ikinci vuruştan önce bitirildi.
- **Ölçüm ve karar:** mevcut standart sesler — yeme 1.35-2.2 sn, şah 1.56, rok 1.47, başlama 1.6 sn; RMS yeme/şah
  ≈ -19..-21 dB. Yeni hayvan/top sesleri UZUNLUK olarak uyumlu (1.0-1.4 sn) ama 4-10 dB YÜKSEKTİ → tümü RMS -20 dB'ye
  eşitlendi (tepe ≤ .89). Olay sesleri: kapı ≤1.6, çan ≤1.8, gong/boru 2.2, fanfar/tezahürat ≤2.5 sn (oyun sonu).

### 8.55 Kapalı test incelemeye gönderildi (9 Ekim 2026)
- Play Console: "Kapalı test - Alpha", sürüm **5 (1.5)**, ülke Türkiye, test kullanıcıları "Testerler" e-posta listesi
  (32 kişi; Rabbine Dön'ün kapalı testiyle aynı liste), geri bildirim mrbrdkc28@gmail.com, Türkçe sürüm notları.
  15 değişiklik (mağaza girişi, içerik beyanları dahil) 9 Ekim'de incelemeye gönderildi. Google PC'de Google Play
  Games de AÇIK (sahibinin kararı) — PC kalite yönergelerine göre ayrıca incelenir.
- Yükleme hatası: Play, Faturalandırma kütüphanesi en az 8.0.0 istedi → billing-ktx 8.0.0, queryProductDetailsAsync
  geri çağrısı QueryProductDetailsResult (versionCode 4 kitaplıkta kaldı, kullanılmadı).
- Hesapta **ödeme profili (satıcı hesabı) yok** → `chess64_premium` oluşturulamaz, testte Premium "yakında" der.
- Tarayıcıda PC denemesi (fare): seçim/hamle, tekerlek yakınlaştırma, sağ tık sürükle döndürme çalışıyor. Sonraya kalan
  küçük işler: "Nasıl oynanır" yalnız dokunmatiği anlatıyor (ve "tek parmakla sürükle: döndür" telefonda da yanlış —
  tek parmak yalnız seçim); kareye yakın yatay pencerede üst düğmeler tek sütuna iner (`max-width: 50vw-49vh` çok küçülür).
- Yerel deneme: `.claude/launch.json` "oyun-web" (python http.server 8765, assets/).

### 8.56 Çıkış penceresi + geri tuşu, yatay çevrimiçi çakışma, sohbet baloncuğu (10 Ekim 2026)
- **Geri tuşu oyun sürerken** artık sormadan çıkmıyor: `cikisPopAc('geri')` ortada karartmalı pencere — Oyuna devam et /
  Yeni Oyun (yerel) / Teslim Ol (ikinci adımda uygulama içi onay; `window.teslimOlUygula`, eski confirm() yerine) /
  Menüye Dön ("oyun sürer" çevrimiçide). Sol alt düğme aynı pencereyi düğmenin üstünde açar (`cikisPopAc('menu')`).
- **Yatay çevrimiçi çakışma** (sahibi bildirdi): rakip şeridi `#cevrimiciSerit` sağ üstte, oraya taşınan düğmelerin 2. sırası
  üstündeydi → yatayda sol üst, hud-sol'un altı (`seritKonumla`). 11 düğmede (Sesli+Sohbet+Berabere) 3. sıradaki Menü ile
  Gizle hapı çakışıyordu → hap düğme grubunun en altının altına.
- **Sohbet baloncuğu:** rakip mesajı 5 sn rakip şeridinin yanında (dikeyde üstünde, yatayda altında) "Ad: mesaj";
  sonra sohbet düğmesine uçup okunmamış rozetine eklenir (rozet zıplar). Dokununca sohbet açılır; sohbet açılınca iptal.
  `sohbetBaloncukGoster/Ucur/Iptal`. Ses/titreşim eskisi gibi.
8.57 (10 Ekim 2026) Sohbet dil testi: Türkçe karakter, Arapça (sağdan sola), Çince, Rusça, Yunanca, emoji, uzun metin, HTML denemesi sorunsuz. Düzeltilenler: arayüz İngilizceyken mesajlar otomatik çevriliyordu ("Tamam"→"Done") — artık sohbet mesajları ve rakip adı çevrilmez (data-cevirme, dir=auto); rakip adı HTML olarak değil düz metin olarak basılıyor; hazır ifadeler Türkçe aslıyla gidiyor (hazir:true), alıcı kendi dilinde görüyor.

### 8.58 Oyun sonu, geri tuşu, e-posta araması ve AdMob (14 Ekim 2026)
- Dikey oyun sonu ekranında inceleme bitirilince `body.incelemede` temizleniyor, kamera görünüm kayması sıfırlanıyor ve
  sonuç ekranı en üste getiriliyor. Sonuç gövdesi kaydırılabilir, alt eylem alanı sabit; Menü düğmesi küçük ekranlarda da görünür.
- Oyun içi Seçenekler açıkken Android geri tuşu Seçenekler'i kapatıp aynı basışta çıkış penceresini açıyor. Aktif oyunda
  Oyuna devam et / Yeni Oyun veya Teslim Ol / Menüye Dön seçenekleri gösteriliyor.
- Arkadaş araması kullanıcı adı yanında tam e-posta adresini de kabul ediyor. E-posta düz metin olarak oyuncu belgesine
  yazılmıyor; küçük harfe çevrilmiş adresin SHA-256 değeri `emailArama` alanında tutuluyor. Eski kullanıcılar yeni sürümde
  oturum açınca bu alan kendiliğinden eklenir; o ana kadar e-posta ile bulunamazlar. Firestore izin listesi güncellendi.
- Kullanıcıya görünen uygulama adı `Chess64`; `SahDustu` yalnız paket/klasör kimliğidir (`com.emre.sahdustu`).
- Merve AdMob hesabında `Chess64 Android` oluşturuldu. Uygulama kimliği
  `ca-app-pub-6150501660747489~1976587686`, ödüllü reklam birimi `ca-app-pub-6150501660747489/3941985052`.
  Debug derlemeleri Google test reklamını, release derlemeleri bu gerçek birimi kullanır.
- Firestore kuralları `chess64-c6ff1` projesine 14 Ekim'de başarıyla yayımlandı; kural derlemesi başarılı.
- Doğrulama: `lintDebug` 0 hata (14 mevcut uyarı), `testDebugUnitTest` NO-SOURCE, `assembleDebug` ve imzalı
  `bundleRelease` başarılı. Telefonda 1.6 (6): e-posta arama alanı, aktif oyunda geri tuşu, Seçenekler açıkken geri
  tuşu ve incelemede Bitir sonrası sonuç ekranındaki Menü düğmesi doğrulandı. AAB: 93,23 MB.

### 8.59 Sürüm 1.7 hazırlığı (28 Ekim 2026) — iOS ile ortak
- **Animasyon eşleşmesi:** Süreli maçta animasyon açık/kapalı oyuncular artık eşleşir (önce aynı ayardaki aranır).
  Taş yeme sahnesini izleyen taraf odaya `izliyor_w/b` (başlangıç anı, 0 = bitti) yazar; rakibin telefonu saati durdurur
  ve "Rakip animasyon izliyor — süre durdu" gösterir. Aynı değere bir kez tepki, en çok 9 sn (sinyal takılırsa).
  `cvSahneSabit` artık hep null: herkes kendi ayarıyla oynar.
- **Lobi:** Çevrimiçi ekranının başında. `cevrimici` (son 60) + `oyuncular` profilleri; son 5 dk = çevrimiçi (yeşil),
  diğerleri "Çevrimdışı · son görülme". "Oyun iste" = mevcut davet (seçili süre). "Lobide görün" → `lobiGizli`
  (varsayılan görünür; kurallarda izinli). Aynı kişiye istemcide 10 dk'da 1 istek. Davet ömrü 2 → 10 dk.
- **Uzak bildirim:** `functions/index.js` (`oyunIstegiBildir`, europe-west1): davet oluşunca `oyuncular/{uid}/ozel/bildirim`
  adreslerine Android FCM / iOS APNs (doğrudan, .p8 gizli anahtar `APNS_ANAHTAR`, `APNS_ANAHTAR_ID`). Sunucuda da
  gönderen→alıcı 10 dk sınırı (`bildirimSinir`). Android: `firebase-messaging`, `BildirimServisi`, kanal `davet`,
  `AndroidBildirim.uzakJeton()`. Çıkışta cihaz adresi silinir; hesap silmede `ozel` silinir. Blaze planı gerekir.
- **Arkadaş arama ortak:** iOS'taki harf duyarsız arama ortak koda alındı; e-posta özeti iki platformda `emailArama`
  (iOS eskiden `epostaOzet` yazıyordu, kurallarda yoktu).
- **Tahta kayması (çevrimiçi) düzeltildi:** Rakibin hamlesi bizim taş yeme sahnemiz sürerken gelince `hamleOyna` beklemeden
  ikinci kez çalışıyor, iki `killCam` kamerayı aynı anda oynatıyordu; ikincisi kameranın yarı yoldaki konumunu "eski" diye
  kaydedip oraya dönüyordu → tahta kayık/eğik kalıyordu (iki telefonda da olabilir). Düzeltme: (1) `hamleOyna` sayaçla sarıldı,
  rakip hamlesi süren hamle bitince uygulanır (en çok 8 sn bekleme); (2) `killCam` asıl kamera konumunu yalnız ilk sahnede alır,
  eski sahne kameraya dokunmaz, son sahne bitince asıl konuma oturtur (ekran döndüyse yeni yöne göre).
  Tarayıcıda üst üste iki sahne + hamle sırası denendi: kamera tam asıl konuma döndü.
- **28 Ekim 2026 yayımlandı (Firebase, chess64-c6ff1):** proje Blaze'e geçti ("My Billing Account", Düdük Defteri ile aynı;
  bütçe uyarısı "Chess64 uyari" ₺50/ay, yalnız uyarı). Firestore kuralları yayımlandı (lobiGizli + ozel/bildirim).
  `oyunIstegiBildir` (v2, europe-west1) kuruldu; APNs .p8 gizli değer `APNS_ANAHTAR`, Key ID AQKFN55HZS kodda.
  Artifact temizlik kuralı: 1 günden eski imajlar silinir. Telefona 1.7 (7) imzalı APK kuruldu, açıldı.
- **28 Ekim 2026 oturum sonu:** 1.7 (vc7) AAB hazır, Play'e yüklenmedi (sahibi yükleyecek). iOS 1.7 Codemagic'te derlenmedi.
  Ayrıntılı sıradaki işler: chess64-ios/OTURUM-DEVIR.md "28 Ekim 2026 (akşam) — OTURUM SONU".

---

## 13. OTURUM DEVRİ — 15 Aralık 2026, sürüm 2.3.9 (EN GÜNCEL BİLGİ BURADA)

Yeni oturum: bu klasörde (`C:\Users\Emre\Desktop\SahDustu`) açılmalı. iOS kopyası `C:\Users\Emre\Desktop\chess64-ios`.
Çalışma kuralları Claude'un hafıza notlarında (otomatik yüklenir): Türkçe, kısa; kod değişikliğinden önce plan + onay;
yayın/commit/APK öncesi "Başka isteğin var mı?"; mağaza yükleme, firebase deploy, silme öncesi sor; Android canlı,
mevcut animasyonlara/dizilişe dokunmadan önce sor; şifre/PIN girme, girişleri Emre yapar.

### 13.1 Mağaza durumu (15 Aralık 2026, 05:45)
- **Android:** Play üretim, sürüm kodu 24 / 2.3.9, notlar tr+en → "İncelenmekte". Yönetilen yayınlama kapalı; onaylanınca
  %100 kendiliğinden çıkar. AAB: `Desktop\Chess64-2.3.9-vc24.aab`. Önceki canlı: vc23 / 2.3.8.
- **iOS:** 2.3.9 derleme 133 (Codemagic #33) → "Waiting for Review", onayda otomatik yayın. 2.3.8 (build 132) yayında.
  Yaş derecelendirmesi yeni sorular (konum paylaşımı / flört) "Hayır" kaydedildi, 9+ değişmedi.
- **Firebase functions** deploy edildi (bot puanları, aşağıda).
- **Commit:** SahDustu `abd130b`, chess64-ios `6fb5ad3` (GitHub'a push'landı). SahDustu'nun uzak deposu yok/push yok.
- Onaydan sonra yapılacak bir şey yok; yalnız iki mağazada "yayında" olduğunu kontrol et.

### 13.2 2.3.9'da yapılanlar (nerede)
1. **Kütüphane** (`kutuphane.js`): Kurallar ve Varyantlar maddelerinde "▶ Tahtada göster" (Öğren oynatıcısını kullanır:
   `ozelDersBaslat(ders)`, `window._ozelDers`; bitince Kütüphane'ye döner). Yeni 4. sekme **Açılışlar** (12 açılış,
   `KUTUP_ACILIS`, `KUTUP_ACILIS_SON` son FEN'ler doğrulanmış). Efsane maçlar `kutupHikayeIzle`.
2. **Ayarlar kategorili** (chess.com gibi): `ayarAc` → Menü tasarımı / Tahta ve taşlar / Oyun / Ses / Titreşim / Bildirimler /
   Ekran ve grafik (`kategori`, `kategoriAc`, `anahtar`, `vekilAnahtar`). Oyun içi `#secenekModal` da kategorili (`secKatKur`).
3. **Google otomatik giriş (yalnız Android):** `MainActivity.kt` Credential Manager köprüsü `AndroidGoogle` /
   `googleKimlikIste`; index.html `googleGiris(yerelJeton)`, `googleOtoDene` (`#girisEkran` açılınca dener).
   iOS'ta YOK (istenirse Swift tarafı yazılmalı). Web client ID kodda (gizli değil).
4. **Bot maçları izlenemez:** `varlikYaz` bot maçında izlenebilir oda yazmaz.
5. **Bot puanları:** `CV_BOTLAR` (index.html) + `BOTLAR` (functions/index.js) 850–1800 aralığına çekildi; `botNabiz`
   değişimi tur başına ±20 ile sınırlı. (Üç liste aynı kalmalı: index CV_BOTLAR, functions BOTLAR, firestore.rules botMu.)
6. **Modern menü tasarımı** (ikinci, seçilebilir tasarım; chess.com düzeni) — YENİ DOSYALAR `app/src/main/assets/modern.js`,
   `modern.css` (index.html sonunda yüklenir):
   - `html[data-tasarim="modern"]` + `data-mrenk` (palet). localStorage: `c64_tasarim` ('klasik'|'modern', varsayılan klasik),
     `c64_mrenk` (varsayılan 'yesil' = chess.com renkleri; diğerleri klasik temaların adları). Klasik tema ayrı: `c64_tema`.
   - Menü yerine `#mdKabuk` (Ana sayfa / Oyna / Daha Fazla sayfaları + alt sekmeler). Düğmeler gizli eski kartlara vekil
     tıklar (`data-tik`), yani özellik mantığı tek yerde.
   - index.html `<style>` içindeki altın/lacivert sabit renkler `var(--g*,#eski)` / `var(--n*,#eski)` yapıldı; geri dönüş
     değerleri aynı olduğundan Klasik değişmedi. Yalnız Modern+Yeşil menü ekranlarında bu değişkenler yeşil/gri olur.
     Oyun ekranı (tahta) iki tasarımda aynı.
   - **Tek dokunuşla geçiş tuşu:** Klasik'te sağ üst `#tasarimBtn`, Modern'de üst çubukta. **Bir kerelik tanıtım**
     (spot ışığı, "Dene / Şimdi değil"): `c64_tasarimTanit`; geri tuşu `mdTanitimGeri`.
   - Modern'e özel görünümler: ana sayfada Oyun Geçmişi (son 5, `bulutIst.sonOyunlar`) + sonuç kare şeridi,
     Bulmaca Hücumu kartı; süre seçiminde Kurşun/Yıldırım/Hızlı/Süresiz başlıklı 3'lü ızgara (`sureGrupla`, `.mdSureGrup`,
     Klasik'te CSS ile gizli); Öğren'de zikzak yol haritası (`ogrenYolKur`, `window.ogrenAc` sarmalı) + "Sonraki Ders".
   - **EMRE'NİN KURALI:** görünüm/tasarım değişiklikleri YALNIZ Modern'e; Klasik'in görünümüne dokunma. Yeni ÖZELLİKLER
     iki tasarıma da eklenir (Klasik'te kendi mevcut görünümüyle). İki tasarımda özellik farkı bırakma.
7. **Bulmaca Hücumu** (iki tasarımda): Bulmacalar sayfasında Günün Bulmacası altında. 3 dk, 3 hata, Lichess puanına göre
   kolaydan zora (`hucumListe`), skor + rekor `c64_hucumRekor`. Kod index.html'de `hucumBaslat`, `hucumSonuc`,
   `hucumSonlandir`; `bulmacaSonuc` hücum modundaysa `hucumSonuc`'a yönlenir.
8. Çeviriler: yeni metinler CEVM'e eklendi (index.html "Bulmaca Hücumu (15 Aralık 2026)" bloğu; modern.js içi `T` nesnesi).

### 13.3 Telefonda test (Xiaomi, USB)
- adb: `C:\Users\Emre\AppData\Local\Android\Sdk\platform-tools\adb.exe`.
  JAVA_HOME: `C:\Program Files\Android\Android Studio\jbr`; Gradle: `~/.gradle/wrapper/dists/gradle-8.7-bin/*/gradle-8.7/bin/gradle`.
  Derleme sonrası `gradle --stop` (PC 16 GB).
- **Test sürümü** mağaza uygulamasının yanına kurulur: geçici olarak `app/build.gradle.kts` buildTypes içine
  `debug { applicationIdSuffix = ".test" }` ve `app/google-services.json`'a `com.emre.sahdustu.test` istemcisi eklenir
  (Google girişi için Firebase'de test paketi + SHA-1 kayıtlı). **Sürüm derlemesinden önce ikisi de geri alınmalı**
  (2.3.9'da geri alındı). Telefonda `com.emre.sahdustu.test` hâlâ kurulu (istenirse kaldır).
- Debug derlemede WebView hata ayıklama açık. Canlı JS: `adb forward tcp:9333 localabstract:webview_devtools_remote_<pid>`
  (`adb shell pidof com.emre.sahdustu.test`), sonra `node araclar/telefon-cdp.mjs "<js ifadesi>"`. Ekran: `adb exec-out screencap -p > x.png`.
- Tarayıcı önizleme: `.claude/launch.json` "chess64-oyun" (port 8790). Bu dosyayı commit etme.
- Sözdizimi kontrolü (her index.html değişikliğinden sonra): `node araclar/sozdizimi-kontrol.js app/src/main/assets/index.html`
  → "bad 0" olmalı.

### 13.4 Yayın adımları (özet)
1. versionCode/versionName artır (`app/build.gradle.kts`); test eklerini (yukarıda) geri al.
2. Sözdizimi kontrolü → `gradle bundleRelease` → AAB'yi `Desktop\Chess64-<sürüm>-vc<kod>.aab` olarak kopyala.
3. iOS: `cd chess64-ios && python araclar/www-hazirla.py` (index.html'deki belirli satırları birebir arar; eşleşmezse
   HATA verir ve www'yi siler → sonra `www/index.html` var mı bak). `project.yml` MARKETING_VERSION = Android versionName.
   Önce ASC'de mevcut sürümün durumuna bak (onaylanmış numarayla yeni build yüklenemez).
4. İki repoda commit (gizli dosyalar ve ilgisiz dosyalar hariç), chess64-ios'u push'la.
5. Codemagic'te chess64-ios → "Start new build" (otomatik tetik yok). "post-processing failed" normaldir (dış TestFlight
   bilgisi eksik); derleme ASC'ye düşer.
6. ASC: yeni sürüm (+), "Yenilikler", derlemeyi bağla, Add for Review → Submit. Play: Üretim → Yeni sürüm; AAB 110 MB
   olduğu için **Emre sürükler** (Chrome eklentisi sınırı); notlar `<tr-TR>…</tr-TR><en-US>…</en-US>`; "kod gösterme dosyası"
   uyarısı zararsız; Kaydet → Yayın özeti → incelemeye gönder.
7. functions değiştiyse: `firebase deploy --only functions --non-interactive` (önce sor).

### 13.5 Açık işler / hatırlatmalar
- iOS'ta yerel Google otomatik giriş yok (istenirse yapılacak).
- Çin: Güvenlik değerlendirmesi son tarih 31 Ocak 2027 (sohbet + görüntülü görüşme kapsama girebilir; karar Emre'de).
- Codemagic: Nisan 2027'den itibaren iOS 27 SDK zorunlu (şu an Xcode 27.2 kullanılıyor, sorun yok).
- Modern tasarımda olası sonraki işler (istenirse): diğer ekranların (profil, lobi, oyun kur) düzenini de chess.com'a
  yaklaştırmak — şimdilik yalnız renk/yazı tipi değişiyor. Bulmacalar için seviyeli harita (chess.com'daki gibi) yapılmadı.


## 14. 2.5.0 (vc26) — 20 Aralık 2026
- 2.4.0 iki mağazada da yayında. 2.5.0 içeriği: sinematik geliş (Kütüphane, Boğaz Köşkü, Ekspres Vagonu, Yılbaşı Ekspresi; `c64_mekan`),
  12 masa tahtasında oda arka planı, yeni 3B setler (Şimşir & Abanoz, Bordo & Fildişi, Osmanlı porselen, Ekspres, Yılbaşı), 2B Yılbaşı,
  Yılbaşı menü teması (iki tasarımda), müzikli yılbaşı açılışı (1 Ara–15 Oca varsayılan; `acilis/*.mp4`), yılbaşı taş sesleri,
  yeni taş sürme stilleri, güncelleme bildirimi (Android `AndroidGuncelle` = Play app-update; iOS = App Store lookup, Swift),
  izleme ekranında tahta/taş seçimi, profilde temaya göre sonuç renkleri (`--sG0/--sG1/--sGt/--sGr`, B ve M aynı),
  takılma düzeltmeleri (menü/seçim/profil/önizleme/geliş).
- Takılma dersi: CSS değişkeni (`--mkA`) ya da `left` ile dönen/kayan süs her karede boyatır; `transform` kullan. `menuDur` sınıfı
  tam ekran sayfa açıkken menü animasyonlarını durdurur.
- AAB 182 MB (Play sınırı 200 MB): bir sonraki büyük eklemede Play Asset Delivery gerekir.
