# GlyphWall Gallery

Готовые обои для [GlyphWall](https://github.com/zxcatsu/glyphwall) — живых обоев
Windows, которые рисуют видео символами.

Каталог читает сама программа: кнопка **«Галерея»** в окне настроек. Список
лежит в [`index.json`](index.json), клипы — ассетами релиза `v1`.

## Как это работает

```json
{
  "version": 1,
  "items": [
    {
      "id": "nebula",
      "title": "Туманность",
      "preview": "https://raw.githubusercontent.com/.../previews/nebula.jpg",
      "video": "https://github.com/.../releases/download/v1/nebula.mp4",
      "sha256": "8a7fd5cf…",
      "size": 599576,
      "params": { "size": 10, "co": "Цвета видео", "gain": 1.4, "dark": 0.12 }
    }
  ]
}
```

Программа качает только по требованию, сверяет `sha256` и пускает запросы лишь
на хосты GitHub. Подменённый манифест ничего не сможет скачать со стороны.

## Как добавить обои

1. Положить клип 720p H.264 в папку с `make_clips.py`.
2. `py make_index.py` — пересоберёт `index.json` и миниатюры в `previews/`.
3. Залить клип ассетом в релиз, закоммитить манифест.

Сами клипы считаются на numpy в `make_clips.py`: под мозаику из символов важны
крупные контрастные формы, а не детализация, поэтому математика выглядит не
хуже съёмки и весит меньше мегабайта.

## Лицензия

Клипы и манифест — [CC0](https://creativecommons.org/publicdomain/zero/1.0/):
берите и используйте как угодно.
