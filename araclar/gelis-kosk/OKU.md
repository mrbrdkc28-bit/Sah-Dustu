# Boğaz Köşkü (ikinci geliş mekânı) ve Boğaziçi taş seti

Betikler bir çalışma klasöründe (S) durur, çıktıları `S/kosk/` altına yazar. Blender 4.5 gerekir.
Kütüphane odasının betikleri de aynı klasörde olmalı: `kur.py`, `paket.py`, `glbyaz.py` (bkz. araclar).

Sıra:
1. `kosk_ara.py`, `kosk_indir.py`: model, doku ve fotoğrafları bulur, indirir (kaynaklar KREDILER.txt içinde).
2. `kosk_desen.py`, `kosk_doku.py`, `kosk_doku2.py`, `kosk_doku3.py`: dokular (sıra önemli).
3. `kosk.sh`: odayı kurar, ışığı verir, önizleme çeker (`kosk_kur.py`, `kosk_isik.py`).
4. `kosk_pisir.py`: ışığı dokulara işler. `kosk_paket.py`: `assets/gelis/kosk/` içine yazar.
5. `kosk_ust.py`: izleme ekranının masa görüntüsü. Oyuna konurken doygunluk %62'ye düşürüldü.
6. `kosk_tas.py`, `kosk_taspisir.py -- <models klasörü>`: 12 taş modeli.

Dikkat:
- Pencere manzarası oyunda 0,56 oranında küçültülür (kamera görüş mesafesi 200 birim).
- Taş gövdelerinin yüzey yönü dışa bakmalı; ters kalırsa taş oyunda saydam görünür.
- Çini kuşak dokusu 8 tekrarlı şerittir; tek parça konursa taşın çevresinde dönmez.
