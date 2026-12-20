# Yılbaşı açılışı ve yılbaşı taş sesleri

- `acilis_tren.py`, `acilis_cevre.py`: Blender 4.5 sahnesi. `blender -b --factory-startup -P acilis_tren.py -- dik|yan 0-239 84 56` → `acilis/f/*.png` (30 kare/sn, 240 kare)
- `yil_ses.py`: müzik (Jingle Bells, 1857, kamu malı; kendi düzenlememiz) ve `sfx/kutu/yilbasi_*.ogg`. Tüm sesler kodla üretilir, kayıt kullanılmaz.
- `acilis_video.sh dik|yan`: kareler + müzik → `app/src/main/assets/acilis/yilbasi_*.mp4` ve ilk kare `.jpg`

Yollar çalışma klasörüne göredir; yeniden üretmeden önce betiklerin başındaki yolları düzeltin.
