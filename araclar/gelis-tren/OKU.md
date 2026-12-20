# Ekspres Vagonu, Yılbaşı Ekspresi, iki taş seti ve Yılbaşı menü teması (20 Aralık 2026)

Scriptler scratchpad'de çalıştırıldı (K_ = scriptin klasörü, çıktılar `tren/`, `tema/`). Blender 4.5 `-b --factory-startup -P <script>`.
`bl/`, indirilen dokular ve ara dosyalar depoda değildir; `set_indir.py`, `tren_ara.py`, `tren_wiki.py` yeniden indirir.

1. Dokular: `tren_doku.py`, `tren_dal.py`, `tren_agac.py`; dağ fotoğrafı `dag_dik.py` (aynasız sıradağ, 66 derece).
2. Oda: `tren_kur.py` (sonunda `tren_yil.py` süsleri ekler) -> `tren_isik.py` (`sade` süsleri gizler) -> `tren.sh` ile bakış.
3. Pişirme: `tren_pisir.py` (~6 dk) -> `tren_ust.py` (izleme ekranının masa resmi) -> `tren_paket.py` (assets/gelis/tren).
4. Oyun: `tren_dis.js` (akan manzara, JS) `tren_oyun.py` ile index.html'e bir kez yamalandı; artık doğrudan index.html düzenlenir.
5. Taşlar: `set_tas.py <ekspres|yilbasi>` -> `set_renk.py` -> `set_pisir.py <set> <klasör>`; bakış `set_cek.py`, odada `tren_poz.py`, menü kartı resmi `tren_kart.py`.
6. Menü teması: `tema_celenk.py` (çelenk + ampul yerleri), gece manzarası ve ışık/kar katmanları assets/tema; CSS modern.css sonunda.
   `tema_kur.py` bir kerelik yamadır.

Ayar `c64_mekan`: sira | yilbasi | tren | kosk | kutuphane. Sırayla: 1 Aralık - 15 Ocak arası trenin süslü hâli gelir.

7. 2B Yılbaşı taşları (assets/tas/yilbasi, kendi vektör çizimimiz): `tas2b.py`. Tahtası DUZ_TEMALAR.yilbasi + kareSusu + tema/kare.svg.
