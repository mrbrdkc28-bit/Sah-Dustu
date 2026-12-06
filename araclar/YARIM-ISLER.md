# Yarım işler (6 Aralık 2026 gecesi) — Emre onayladı: "başla ve bitir, bitince APK'yı masaüstüne bırak, PC'yi kapat"

Oyun: app/src/main/assets/index.html (tek dosya). Son commit: 1e2d728 (yeni 2B setler).
Test: scratchpad yoksa python -m http.server 8766 (assets klasöründe) + puppeteer-core (Chrome) ile ekran görüntüsü.

Sırayla yapılacaklar (bitenin başına [x] koy, her biri bitince commit at):
- [x] 1. Ayarlar alt grupları katlanabilir (başlıkta chevron ›/⌄, başta kapalı). ayarAc() içindeki grup() / .ssGrup.
- [x] 2. Taş hareketi seçimi Ayarlar'dan çıkıp Taş sesleri satırının altına çip satırı olarak (Oyun Kur #kurSesSatir ve Çevrimiçi #cvSesSatir), yanında küçük canlı önizleme (mini tahtada at sıçrar/kayar). TAS_HAREKETLERI, tasHareketi(), localStorage 'tasHareket'.
- [x] 3. 2B seçim ekranı daha anlaşılır + önizleme: 2B kartına basınca tam ekran önizleme penceresi: büyük tahta, sekmeler Taşlar / Tahta / Renk, arka planda demo hamleler oynar. duzKartlariKur(), duzMiniTahta, DUZ_SETLER, DUZ_TEMALAR.
- [x] 4. Taş rengi ayarı: beyaz/siyah için hazır renk tonları (Orijinal + birkaç ton). Şahî setine UYGULANMAZ (lisans değişikliğe izin vermiyor). Klasik (cburnett) dokunulmaz değil ama renk sadece boyama filtresi.
- [x] 4b. (Emre ekledi) araclar/tas-setleri/ham/ altındaki İYİ 3B modelleri oyuna 3B ordu olarak ekle: her setten 6 taş tipini ayır (bol.mjs yöntemi), models/<id>_<t>_<c>.glb, ORDULAR listesine ekle, onizleme/ordu_<id>.webp üret, Lisanslar ekranına CC BY satırı (KAYNAK.md'deki sanatçı adlarıyla). Dosya boyutunu makul tut (doku 1k-2k'ya indir, gltf-transform varsa). Bozuk/eksik olanı ekleme.
- [x] 5. kontrol (sözdizimi + çift çeviri anahtarı), ekran görüntüleriyle doğrula, commit.
- [x] 6. Release APK: JAVA_HOME="/c/Program Files/Android/Android Studio/jbr", gradle 8.7 (/c/Users/Emre/.gradle/wrapper/dists/gradle-8.7-bin/*/gradle-8.7/bin/gradle) assembleRelease → app/build/outputs/apk/release/app-release.apk → C:\Users\Emre\Desktop\Chess64-deneme.apk. Sonra gradle --stop.
- [ ] 7. PC'yi kapat: shutdown /s /t 60

Kurallar: Mağaza yükleme/Codemagic/Firebase YOK. iOS kopyasına (chess64-ios) dokunma. Var olan 3B animasyon/yerleşimi değiştirme. Tüm metinler çeviri tablosuna (en/ru/ar) eklenir.

## 4b ön inceleme (01:50, araç: scratchpad setler/incele.mjs; gltf-transform kurulu: scratchpad/setler/node_modules)
Eski bol.mjs silinmiş, yeni bölme betiği yazılmalı. Bulgular:
- EN KOLAY: abeautifulgame (Khronos, her taş ayrı düğüm: King_W/B, Queen, Pawn_Body_W1+Pawn_Top_W1, Castle, Knight, Bishop; 2k doku 33 adet → 1k'ya indir).
- ronildo: 12 ayrı ağ (siyah/beyaz düz malzeme, dokusuz), taşlar düz dizili → kolay.
- classic-rautkrutant: taşlar ayrı düğüm (bazı piyonlar tek ağda birleşik: WhitePawnPiece4.006 w=0.40), doku 4k → 1k.
- oleksandr: 44 ağ, taş başına ayrı, malzeme Black/White.
- wooden-igor, marble-gozdemrl, yarik: parça parça / ölçek tuhaf, daha zor.
- ATLA: ornate-golden (1.4M üçgen, altın r128'de beyaz görünüyor), mik1190 (birleşik), photogrammetry (tek tarama ağı), agloria87 (.blend), verfassen (zaten gercek6), julialemke (daha önce elendi), starov (yalnız tahta).
Zaman yetmezse 4b'yi atla, 5-6-7'yi yap.
