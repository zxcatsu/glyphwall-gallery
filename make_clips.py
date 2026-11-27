"""Генератор демо-клипов для галереи GlyphWall.

Все клипы считаются на numpy и кодируются libx264 в 720p: под мозаику из
символов важны крупные контрастные формы, а не детализация, поэтому чистая
математика выглядит не хуже съёмки.
"""
import math
import os
import sys

import av
import numpy as np

W, H, FPS = 1280, 720, 30


def _grid():
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    return (x - W / 2) / (H / 2), (y - H / 2) / (H / 2)


def nebula(t):
    """Туманность: частицы вращаются вокруг центра и подсвечиваются по фазе."""
    X, Y = _grid()
    r = np.sqrt(X ** 2 + Y ** 2)
    a = np.arctan2(Y, X)
    out = np.zeros((H, W, 3), np.float32)
    for k in range(5):
        phase = t * 0.35 + k * 1.1
        rr = 0.35 + 0.22 * math.sin(phase * 0.9) + k * 0.16
        arm = np.exp(-((r - rr) ** 2) / 0.012)
        swirl = 0.5 + 0.5 * np.cos(3 * a - t * 1.6 + k * 2.0)
        glow = arm * (0.35 + 0.65 * swirl)
        col = np.array([0.25 + 0.5 * math.sin(phase), 0.7, 0.9], np.float32)
        out += glow[..., None] * col
    core = np.exp(-(r ** 2) / 0.02)
    out += core[..., None] * np.array([1.0, 0.85, 0.55], np.float32)
    return out


def vortex(t):
    """Вихрь: спиральные рукава, которые медленно закручиваются."""
    X, Y = _grid()
    r = np.sqrt(X ** 2 + Y ** 2) + 1e-4
    a = np.arctan2(Y, X)
    arms = 0.5 + 0.5 * np.cos(3 * (a - t * 0.6) + 4.0 * np.log(r + 0.15))
    body = np.exp(-(r ** 2) / 0.9) * arms
    ring = np.exp(-((r - 0.55 - 0.1 * math.sin(t * 1.2)) ** 2) / 0.004)
    out = body[..., None] * np.array([1.0, 0.55, 0.15], np.float32)
    out += ring[..., None] * np.array([0.3, 0.9, 1.0], np.float32)
    return out


def pulse(t):
    """Пульс: расходящиеся кольца с затуханием."""
    X, Y = _grid()
    r = np.sqrt(X ** 2 + Y ** 2)
    out = np.zeros((H, W, 3), np.float32)
    for k in range(4):
        ph = (t * 0.55 + k * 0.25) % 1.0
        ring = np.exp(-((r - ph * 1.6) ** 2) / 0.0025) * (1.0 - ph)
        out += ring[..., None] * np.array([0.2, 1.0, 0.8], np.float32)
    core = np.exp(-(r ** 2) / 0.03) * (0.6 + 0.4 * math.sin(t * 3.0))
    out += core[..., None] * np.array([1.0, 1.0, 1.0], np.float32)
    return out


def aurora(t):
    """Полярное сияние: вертикальные волны с плавным переливом."""
    X, Y = _grid()
    out = np.zeros((H, W, 3), np.float32)
    for k in range(3):
        band = Y + 0.15 * np.sin(3.0 * X + t * 1.1 + k * 1.7) - 0.25 + k * 0.3
        glow = np.exp(-(band ** 2) / 0.02)
        col = np.array([0.1 + 0.2 * k, 0.9 - 0.15 * k, 0.5 + 0.25 * k], np.float32)
        out += glow[..., None] * col
    # Звёзды — редкие точки по хешу координат. Синус по x/y даёт диагональную
    # рябь: он периодичен по обеим осям сразу.
    h = np.sin((X * 127.1 + Y * 311.7) * 43.7) * 43758.5453
    stars = (h - np.floor(h) > 0.9993).astype(np.float32)
    out += stars[..., None] * 0.8
    return out


CLIPS = {"nebula": nebula, "vortex": vortex, "pulse": pulse, "aurora": aurora}


def encode(name, fn, seconds=10):
    out = av.open(f"{name}.mp4", "w")
    st = out.add_stream("libx264", rate=FPS)
    st.width, st.height, st.pix_fmt = W, H, "yuv420p"
    st.options = {"preset": "slow", "crf": "22", "g": "60"}
    frames = seconds * FPS
    for i in range(frames):
        img = fn(i / FPS)
        img = np.clip(img, 0.0, 1.0)
        # мягкое свечение: усреднение с соседями даёт ореол вокруг ярких мест
        blur = img
        for _ in range(2):
            blur = (blur + np.roll(blur, 1, 0) + np.roll(blur, -1, 0)
                    + np.roll(blur, 1, 1) + np.roll(blur, -1, 1)) / 5.0
        img = np.clip(img + 0.35 * blur, 0.0, 1.0)
        rgb = (img * 255).astype(np.uint8)
        frame = av.VideoFrame.from_ndarray(rgb, format="rgb24")
        for pkt in st.encode(frame.reformat(format="yuv420p")):
            out.mux(pkt)
        if i % 30 == 0:
            print(f"  {name}: {i}/{frames}", flush=True)
    for pkt in st.encode():
        out.mux(pkt)
    out.close()
    return f"{name}.mp4"


if __name__ == "__main__":
    names = sys.argv[1:] or list(CLIPS)
    for n in names:
        p = encode(n, CLIPS[n])
        print(n, os.path.getsize(p) // 1024, "КБ")
