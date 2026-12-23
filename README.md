# flower-animations

Flowers that never fade, drawn letter by letter

**Site:** https://nidakd.github.io/flower-animations/

- [Glowing Lilies](https://nidakd.github.io/flower-animations/glowing-lilies/)
- [Love Heart](https://nidakd.github.io/flower-animations/love-heart/)
- [Kokina Bouquet](https://nidakd.github.io/flower-animations/kokina-bouquet/)

## Yeni animasyon eklemek

1. `yeni-cicek/` klasörüne `giris.mp4` (oluşma), `video.mp4` (döngü) ve `kapak.jpg` koyun.
2. `araclar/sayfalar.py` içindeki listeye bir satır ekleyin.
3. `python3 araclar/sayfalar.py` çalıştırın.

## Videoları yeniden üretmek

`kaynak/` çizim dosyalarını, `araclar/` onları hareketlendiren kodu içerir. Python ve ffmpeg gerekir (yazı tipleri macOS'a göre ayarlı).

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python araclar/render.py love_heart /tmp/kareler 6
```
