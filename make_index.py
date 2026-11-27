"""Собирает index.json и миниатюры для репозитория галереи.

Запускать после make_clips.py: читает клипы рядом с собой, кладёт index.json и
previews/<id>.jpg. Видео на GitHub заливаются ассетами релиза — в манифест
попадают ссылки и sha256.
"""
import hashlib
import json
import os
import sys

import av
from PIL import Image

REPO = "zxcatsu/glyphwall-gallery"
TAG = "v1"
BASE = f"https://github.com/{REPO}/releases/download/{TAG}"
RAW = f"https://raw.githubusercontent.com/{REPO}/master"

META = {
    "nebula": ("Туманность", "Вращающиеся рукава газа вокруг яркого ядра.",
               {"size": 10, "co": "Цвета видео", "gain": 1.4, "dark": 0.12}),
    "vortex": ("Вихрь", "Спираль, которая медленно закручивается.",
               {"size": 12, "co": "Янтарный", "gain": 1.6, "dark": 0.15}),
    "pulse": ("Пульс", "Расходящиеся кольца с затуханием.",
              {"size": 8, "co": "Циан", "gain": 1.8, "dark": 0.10}),
    "aurora": ("Полярное сияние", "Волны света в ночном небе.",
               {"size": 10, "co": "Цвета видео", "gain": 1.5, "dark": 0.18}),
}


def frame(path, frac=0.3):
    c = av.open(path)
    st = c.streams.video[0]
    dur = float(st.duration * st.time_base) if st.duration else 0.0
    if dur and frac:
        c.seek(int(dur * frac / st.time_base), stream=st, backward=True)
    img = next(c.decode(st)).reformat(format="rgb24").to_ndarray()
    c.close()
    return img


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    os.makedirs(os.path.join(here, "previews"), exist_ok=True)
    items = []
    for cid, (title, about, params) in META.items():
        path = os.path.join(here, cid + ".mp4")
        if not os.path.isfile(path):
            print("нет файла:", path)
            continue
        Image.fromarray(frame(path)).resize((480, 270), Image.LANCZOS).save(
            os.path.join(here, "previews", cid + ".jpg"), quality=86)
        digest = hashlib.sha256(open(path, "rb").read()).hexdigest()
        items.append({"id": cid, "title": title, "about": about,
                      "preview": f"{RAW}/previews/{cid}.jpg",
                      "video": f"{BASE}/{cid}.mp4",
                      "sha256": digest, "size": os.path.getsize(path),
                      "params": params})
        print(f"{cid}: {os.path.getsize(path) // 1024} КБ, sha256 {digest[:12]}…")
    with open(os.path.join(here, "index.json"), "w", encoding="utf-8") as fh:
        json.dump({"version": 1, "items": items}, fh, ensure_ascii=False, indent=2)
    print("index.json:", len(items), "обоев")


if __name__ == "__main__":
    main()
