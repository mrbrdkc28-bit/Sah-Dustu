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
