# Emre'nin istekleri — 9 Aralık 2026 (hiçbiri unutulmayacak)

Durum: [ ] bekliyor, [~] sürüyor, [x] bitti

1. [x] Oyun içi sohbet: mesajı atanın kullanıcı adı yazsın.
2. [x] Maç izleme ekranı: izleyenin ekranının altında kalan büyük boşluğa reklam (büyük tek reklam ya da birkaç reklam).
3. [x] "Bot oyununa dön" en çok 1 gün geçerli olsun.
4. [x] Bot oyununda geri basınca en altta "Teslim ol" yerine "Bitir"; çıkınca bot oyunu istatistiğe yansımasın.
5. [x] Gizle tuşu: kullanıcı adı şeritleri, notasyon ve yenilen taşlar tahtada kalıyor → bunlar da silikleşsin.
6. [x] 2B modunda açılan her oyun telefonda ve tablette dikey açılsın.
7. [x] Öğren ekranında en alttaki Kütüphane bölümü en üste taşınsın, ayırt edilir biçimde tasarlansın.
8. [x] Kütüphane "Hikâyeyi izle" tahtası ve taşları, günlük bulmacadaki tasarımla aynı olsun.
9. [x] Tablet ve bilgisayarda ana ekran ve diğer ekranlar küçük kalıyor → kontrol et, büyüt (tahta iyi).
10. [x] YENİ: oyunda sesli + kameralı görüşme (isteğe bağlı açılır), maliyeti düşük kalacaksa.

## Notlar (9 Aralık)
- 2: 300x250 kare reklam (banner birimi), yalnız Android/iOS yerel katmanda; iOS kodu Codemagic'te derlenince denenmeli (AdSizeMediumRectangle).
- 4: Bitir = istatistik/seri/son oyunlara yazılmaz, kayıtlı yarım oyun silinir.
- 8: Hikâye artık bulmacadaki gibi 3B Çizgi Film + Oyma Tahta (2B'ye zorlanmıyor).
- 9: --uiZ/--uiZk ile zoom (tablet 800x1280 ~1.5x, PC 1920x1080 ~1.4x); Oyun Kur 3B/2B kartları 560px'e sınırlandı. iPad'de (Safari zoom) görülmeli.
- 10: WebRTC (doğrudan, ücretsiz STUN). Sinyal oyunlar/{oda}/kamera/{uid} (kural eklendi, DEPLOY EDİLMEDİ). Yalnız tablet/PC (kısa kenar ≥600 ya da dokunmasız ≥1000). Android CAMERA izni + onPermissionRequest; iOS mikrofon metni + requestMediaCapturePermission. Yayından önce: Firestore kural deploy, Play veri güvenliği + App Store gizlilik (kamera/mikrofon, cihazda kalır/paylaşılmaz). Bazı mobil ağlarda TURN gerekebilir.

# İkinci liste — 9 Aralık 2026 (Emre, 2.3.6 denemesinden sonra)
11. [x] iPad: otomatik döndürme açık gibi davranıyor; oyundayken yan çevirince uygulama kapanıyor.
12. [x] Tablet dikey modda kamera yerleşimi olmamış → dikeyde kamera ekranı küçük kalsın.
13. [x] Telefona da kamera: kamera açılınca tüm düğmeler tek bir ayar düğmesi altında toplansın, tahta buna göre düzenlensin.
14. [x] Rastgele maç ekranındaki çevrimiçi sayı, ana ekrandaki (botlar dahil) sayıyla aynı olsun.
15. [x] İzleyici düğmesi diğer düğmelerin üstüne binmesin, boş yere konsun; basınca kimlerin izlediği görünsün, profillerine bakılabilsin.
16. [x] Oyun isteğini kabul eden tarafın tahta/taş seçim kısmı küçük → telefon, tablet, tarayıcıya göre (makul) büyüsün.
17. [x] Android: Taş ve tahta ekranı (seçim) açılırken kasıyor (iOS'ta yok).
- 11: iOS artık iPhone+iPad (TARGETED_DEVICE_FAMILY 1,2, iPad dört yön); dönmeyi oyun yönetir. TestFlight'ta çökme kaydı yoktu → büyük olasılıkla bellek yüzünden sayfa yeniden yükleniyordu; 3B çizim ~4,5 MP ile sınırlandı (yalnız iPad Pro boyu etkilenir). Yayında App Store'a iPad ekran görüntüleri gerekir.
- 13: Telefonda kamera: düğmeler "Araçlar" altında, görüntü üstte şerit (dikey) / sağda (yatay).
- 17: Sebep: sekme değişiminde her kart için ayrı düzen hesabı (offsetWidth). Tek hesaba indirildi; 6x yavaş CPU'da 300 ms → 76 ms.

# Üçüncü liste — 9 Aralık 2026 (2.3.6 build 123 / APK denemesi)
18. [x] Android tablette tahta analizinde anlatıcı konuşmadı (iOS'ta konuştu).
19. [x] Çevrimiçi maç Android–iOS beraberlik: iOS −2, Android +2 puan aldı (kontrol: puan farkından mı?). → Değişiklik yok: Elo (K=24), puan farkına göre normal.
20. [x] (Kamera açıkken) iOS telefon: üstteki notasyon+isim şeridi biraz daha yukarı.
21. [x] (Kamera açıkken) iOS telefon altta büyük boşluk: alt menü düğmeleri en alta, alt notasyon şeridi tahtanın altındaki boşluğa.
22. [x] (Kamera açıkken) 2B modunda tahtanın yanındaki rakamlar görünmüyor.
23. [x] (Kamera açıkken) Android dikey 2B: üstteki şerit biraz yukarı (3B harika, alt idare eder).
24. [x] (Kamera açıkken) notasyon+isim şeritleri (üst ve alt) daha basık/ince.
25. [x] (Kamera açıkken, yatay) tahta kamera kutusunun hemen soluna gelsin (iOS + Android, 2B ve 3B).
Not: 20–25 yalnız kamera açıkken; normal tahta düzenine dokunulmayacak.
26. [x] (Kamera açıkken, telefon dikey) iOS: üst şerit kameranın hemen altına (çentik payı iki kez sayılıyordu); boş yer varsa tahta büyür.
27. [x] (Kamera açıkken, telefon yatay) tahta kameraya yanaşır (görünen çerçeveye göre ölçülür); sol üstteki sıra/süre ve rakip yazısı tahtanın solundaki boşluğa sığar.
28. [x] Ekran görüntüsü: iOS'ta engellenemediği için Android'de de açıldı (çevrimiçi maçta FLAG_SECURE artık açılmıyor).
29. [x] İnceleme: hamle paylaşım kartı (Paylaş düğmesi; gönderi 4:5 / hikâye 9:16; Android AndroidPaylas + iOS köprüsü).
30. [x] Rozetler: 22 rozet, bronz/gümüş/altın madalyon; çevrimiçi sayaçlar (seri, galibiyet, dev avcısı, hızlı mat, siyahla, gün serisi); oyuncu kartında ve Profilim'de vitrin; yeni rozet bildirimi → paylaşım kartı. Firestore kuralı yayınlandı.
