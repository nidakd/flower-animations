"""Ana sayfayı ve animasyon sayfalarını üretir. Yeni animasyon için listeye bir satır ekleyin."""
from hashlib import md5
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def surum(yol):
    """Dosya değişince adresi de değişsin ki tarayıcı eski sürümü göstermesin."""
    return f"{yol.name}?v={md5(yol.read_bytes()).hexdigest()[:8]}"


# klasör, görünen ad, zemin rengi
ANIMASYONLAR = (
    ("glowing-lilies", "Glowing Lilies", "#040203"),
    ("love-heart", "Love Heart", "#000"),
    ("kokina-bouquet", "Kokina Bouquet", "#000"),
)
SITE = "https://nidakd.github.io/flower-animations/"
ACIKLAMA = "Flowers that never fade, drawn letter by letter"
BAS = """<!DOCTYPE html>
<html lang="tr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="theme-color" content="#000000">
<title>{baslik}</title>
<meta name="description" content="{aciklama}">
<meta property="og:title" content="{baslik}">
<meta property="og:description" content="{aciklama}">
<meta property="og:type" content="website">
<meta property="og:url" content="{site}{yol}">
{resim}<link rel="icon" href="data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'><text y='.9em' font-size='90'>🌸</text></svg>">
<link rel="stylesheet" href="{kok}{stil}">
</head>
"""
secenekler = "\n".join(f'<li><a href="{k}/">{ad}</a></li>' for k, ad, _ in ANIMASYONLAR)
# Ana sayfada ve link önizlemesinde bilerek görsel yok: animasyon seçince görünür.
(ROOT / "index.html").write_text(BAS.format(stil=surum(ROOT / "stil.css"), baslik="Bir çiçek seç", kok="", site=SITE, aciklama=ACIKLAMA, yol="", resim="") + f"""<body class="secim">
<main>
<h1>Bir çiçek seç</h1>
<ol>
{secenekler}
</ol>
</main>
</body>
</html>
""", encoding="utf-8")
for k, ad, zemin in ANIMASYONLAR:
    (ROOT / k / "index.html").write_text(BAS.format(stil=surum(ROOT / "stil.css"), baslik=ad, kok="../", site=SITE, aciklama=ACIKLAMA, yol=f"{k}/", resim=f'<meta property="og:image" content="{SITE}{k}/kapak.jpg">\n<meta name="twitter:card" content="summary_large_image">\n') + f"""<body class="sahne" style="--zemin:{zemin}">
<nav><a href="../">← Tüm çiçekler</a></nav>
<div class="kat">
<video id="dongu" data-src="{surum(ROOT / k / "video.mp4")}" muted loop playsinline aria-hidden="true"></video>
<video id="giris" data-src="{surum(ROOT / k / "giris.mp4")}" muted playsinline aria-label="{ad} animasyonu"></video>
<p id="durum" role="status">Yükleniyor</p>
<button id="baslat" type="button" hidden>▶ Başlat</button>
</div>
<script src="../{surum(ROOT / "oynat.js")}"></script>
</body>
</html>
""", encoding="utf-8")
