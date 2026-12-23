"""kaynak/ içindeki çizimleri kesintisiz dönen videolara çevirir (özgün dosyaları değiştirmez).

Kullanım: python araclar/render.py <ad> <kare_klasörü> [işçi_sayısı] [giris] [video]
Adlar: glowing_lilies, love_heart, kokina_bouquet
"""
import importlib
import math
import os
import subprocess
import sys
from multiprocessing import get_context
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "kaynak"))

import numpy as np
import pygame

import olusum

TAU = math.tau
FPS = 30
OLUSUM = 7  # sıfırdan oluşma bölümünün süresi (saniye)
SECONDS = {"glowing_lilies": 10, "love_heart": 12, "kokina_bouquet": 10}
IMZA = "nidakd"
SOZLER = {
    "glowing_lilies": "hiç solmasın diye",
    "love_heart": "29 dilde, tek cümle",
    "kokina_bouquet": "yeni yılın kutlu olsun",
}
SENI_SEVIYORUM = 3  # Türkçe ifade diğer dillerden kaç kat sık seçilsin
MAC_FONTS = {
    "japanese": "/System/Library/Fonts/ヒラギノ角ゴシック W4.ttc",
    "chinese": "/System/Library/Fonts/STHeiti Medium.ttc",
    "devanagari": "/System/Library/Fonts/Supplemental/Devanagari Sangam MN.ttc",
}


def imzala(m, name):
    """Sol alttaki yazıyı imza ve kısa bir sözle değiştirir."""
    def draw_hud(self, *_):
        font, margin = self.hud_font, round(m.HUD_MARGIN * self.k)
        line = round(font.get_linesize() * 1.25)
        top = self.size[1] - margin - line * 2
        for i, (text, color) in enumerate(((IMZA, (235, 235, 235)), (SOZLER[name], (200, 190, 196)))):
            self.canvas.blit(font.render(text, True, (0, 0, 0)), (margin + 2, top + i * line + 2))
            self.canvas.blit(font.render(text, True, color), (margin, top + i * line))
    m.Painter._draw_hud = draw_hud


def lilies(m):
    p = m.Painter(m.WIDTH, m.HEIGHT)
    s, rng = p.scene, np.random.default_rng(5)
    x, y = np.meshgrid((np.arange(s.cols) + 0.5) * s.unit[0], (np.arange(s.rows) + 0.5) * s.unit[1])
    x, y, aura = x.ravel(), y.ravel(), s._aura()
    profile = np.array(m.PETAL_PROFILE)
    smoke_angle, sway, roll, glow = m.SMOKE_ANGLE, m.SWAY, m.ROLL, m.KIND_GLOW
    spark, dust = rng.uniform(0, TAU, m.SPARKLES), rng.uniform(0, TAU, m.GLITTER)

    grow = olusum.lilies(m, s)

    def frame(t, g=1.0):
        a = TAU * t
        m.SMOKE_ANGLE = smoke_angle + a
        s.smoke = m.smoke(x, y, aura)
        m.SWAY, m.ROLL = sway * math.cos(a) * 1.6, roll + 1.3 * math.sin(a)
        m.PETAL_PROFILE = profile * (0.955 + 0.045 * math.cos(a - 0.6))
        m.KIND_GLOW = tuple(g * (1 + 0.18 * math.sin(a + 0.8)) for g in glow)
        s.spark_light = m.smoothstep(0.6, 1.0, 0.5 + 0.5 * np.sin(spark + 2 * a))
        s.glitter_light = m.smoothstep(0.55, 1.0, 0.5 + 0.5 * np.sin(dust + a))
        grow(g)
        return p.draw()
    return frame


def heart(m):
    m.PHRASES += (("Seni seviyorum", "latin"),) * SENI_SEVIYORUM
    m.HEART_WIDTH = 0.88  # dönerken kenarlara değmesin
    find = m.find_font

    def find_font(group, size):
        path = MAC_FONTS.get(group)
        if path and Path(path).is_file():
            font = pygame.font.Font(path, size)
            font.set_script(m.SHAPING[group])
            return font
        return find(group, size)

    m.find_font = find_font
    p = m.Painter(m.WIDTH, m.HEIGHT)
    stars, rng = p.heart.stars, np.random.default_rng(5)

    def phases(count):
        half = count // 2
        return np.tile(rng.uniform(0, 1, half), 2), np.tile(rng.integers(2, 4, half), 2)

    (u1, n1), (u2, n2) = phases(m.AMBIENT_STARS), phases(m.GLITTER_STARS)
    start = 180.0  # ilk kare kalbi tam karşıdan gösterir

    grow = olusum.heart(m, p)

    def frame(t, g=1.0):
        m.TURN = (start + 360 * t) % 360
        p.yaw = math.radians(m.TURN)
        ambient = 0.8 * np.sin(np.pi * (u1 + n1 * t)) ** 8
        glitter = np.sin(np.pi * (u2 + n2 * t)) ** (2 * m.GLITTER_SHARPNESS)
        stars.light = np.concatenate([ambient, glitter])
        grow(g)
        return p.draw()
    return frame


def kokina(m):
    p = m.Painter(m.WIDTH, m.HEIGHT)
    s, b, rng = p.scene, p.scene.bouquet, np.random.default_rng(5)
    sway, tail, turn = m.SWAY_BEND, m.TAIL_BEND, s.flake_turn.copy()
    snow, flake = s.snow_place.copy(), s.flake_place.copy()
    share = (np.arange(m.BULBS) + 0.5) / m.BULBS
    drift, drift2 = rng.uniform(0, TAU, m.FLAKES), rng.uniform(0, TAU, m.CRYSTAL_FLAKES)
    spin = rng.choice([-1, 1], m.CRYSTAL_FLAKES)
    tilt, spark = rng.uniform(0, TAU, m.CRYSTAL_FLAKES), rng.uniform(0, TAU, m.SPARKLES)
    glint = rng.uniform(0, TAU, len(b.berries))

    grow = olusum.kokina(m, s)

    def frame(t, g=1.0):
        a = TAU * t
        m.SWAY_BEND, m.TAIL_BEND = sway + a, tail + a
        s.snow_place = np.stack([snow[:, 0] + 0.012 * np.sin(a + drift), (snow[:, 1] + t) % 1], 1)
        s.flake_place = np.stack([flake[:, 0] + 0.025 * np.sin(a + drift2), (flake[:, 1] + t) % 1], 1)
        s.flake_turn = turn + spin * a / 3  # kar tanesi 6 kollu: 120 derece aynı görünür
        s.flake_tilt = 0.62 + 0.38 * np.cos(tilt + a)
        s.bulb_wave = (0.5 + 0.5 * np.cos(TAU * (m.BULB_SHIFT + 2 * t - 2 * share))) ** 5
        s.sparkle_glow = (0.5 + 0.5 * np.cos(spark + 2 * a)) ** 7
        b.berry_glint = (0.5 + 0.5 * np.sin(glint + a)) ** 4
        grow(g)
        return p.draw()
    return frame


SETUP = {"glowing_lilies": lilies, "love_heart": heart, "kokina_bouquet": kokina}


def work(job):
    name, folder, picks, total, intro = job
    pygame.init()
    pygame.display.set_mode((1, 1))
    module = importlib.import_module(name)
    imzala(module, name)
    frame = SETUP[name](module)
    for i in picks:
        # Oluşma bölümü döngünün ilk karesinde biter; iki video böylece ek yeri görünmeden birleşir.
        image = frame((i - intro) / total % 1, i / intro) if intro else frame(i / total)
        pygame.image.save(image, f"{folder}/{i:04d}.png")


# Oluşmanın başındaki boş kareler: videoya alınmaz ki açılışta takılmış gibi durmasın.
BOS_KARE = {"glowing_lilies": 24, "love_heart": 36, "kokina_bouquet": 0}


def encode(folder, out, width, crf, ilk=0):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-start_number", str(ilk), "-i", f"{folder}/%04d.png",
                    "-vf", f"scale={width}:-2:flags=lanczos,format=yuv420p", "-c:v", "libx264", "-preset", "slower",
                    "-crf", str(crf), "-maxrate", "2M", "-bufsize", "3M", "-movflags", "+faststart", "-an", str(out)], check=True)


def render(name, base, part, workers):
    folder = base / f"{name}-{part}"
    folder.mkdir(parents=True, exist_ok=True)
    total, intro = FPS * SECONDS[name], FPS * OLUSUM if part == "giris" else 0
    jobs = [(name, str(folder), range(k, intro or total, workers), total, intro) for k in range(workers)]
    with get_context("spawn").Pool(workers, maxtasksperchild=1) as pool:
        pool.map(work, jobs, chunksize=1)
    out = ROOT / name.replace("_", "-")
    out.mkdir(exist_ok=True)
    encode(folder, out / f"{part}.mp4", 720, 28, BOS_KARE[name] if part == "giris" else 0)  # telefonda takılmadan insin diye 720p
    if part == "video":
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{folder}/0000.png", "-q:v", "4", str(out / "kapak.jpg")], check=True)
    print(name, part, f"{(out / f'{part}.mp4').stat().st_size / 1e6:.1f}MB")


def main():
    name, base = sys.argv[1], Path(sys.argv[2])
    workers = int(sys.argv[3]) if len(sys.argv) > 3 else 4
    for part in sys.argv[4:] or ("giris", "video"):
        render(name, base, part, workers)


if __name__ == "__main__":
    main()
