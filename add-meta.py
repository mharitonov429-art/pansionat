# -*- coding: utf-8 -*-
"""Добавляет иконки и превью-картинку (og:image) во все HTML-страницы сайта.
Запуск из корня репозитория:  python add-meta.py
Повторный запуск безопасен. Ключ --force заменяет уже существующий og:image."""
import os, re, sys

BASE = "https://xn----7sbavm3abdeguerd1d.xn--p1ai"
IMG = BASE + "/og-image.jpg?v=1"
FORCE = "--force" in sys.argv
SKIP_DIRS = {".git", "node_modules", ".github"}

ICONS = (
    '<link rel="icon" href="/favicon.ico" sizes="any">\n'
    '<link rel="icon" type="image/png" sizes="32x32" href="/favicon-32.png">\n'
    '<link rel="icon" type="image/png" sizes="16x16" href="/favicon-16.png">\n'
    '<link rel="apple-touch-icon" sizes="180x180" href="/apple-touch-icon.png">\n'
    '<link rel="manifest" href="/site.webmanifest">\n'
    '<meta name="theme-color" content="#1F5F7A">\n'
)
OG = (
    '<meta property="og:image" content="%s">\n'
    '<meta property="og:image:secure_url" content="%s">\n'
    '<meta property="og:image:type" content="image/jpeg">\n'
    '<meta property="og:image:width" content="1200">\n'
    '<meta property="og:image:height" content="630">\n'
    '<meta property="og:image:alt" content="Справочник по выбору пансионата для родственников">\n'
    '<meta name="twitter:card" content="summary_large_image">\n'
    '<meta name="twitter:image" content="%s">\n'
) % (IMG, IMG, IMG)

LINK_ICON = re.compile(r'[ \t]*<link[^>]+rel=["\'](?:shortcut icon|icon|apple-touch-icon|manifest)["\'][^>]*>[ \t]*\r?\n?', re.I)
THEME = re.compile(r'[ \t]*<meta[^>]+name=["\']theme-color["\'][^>]*>[ \t]*\r?\n?', re.I)
OG_ANY = re.compile(r'[ \t]*<meta[^>]+(?:property=["\']og:image[^"\']*["\']|name=["\']twitter:(?:image|card)["\'])[^>]*>[ \t]*\r?\n?', re.I)

changed = kept = skipped = 0
for root, dirs, files in os.walk("."):
    dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
    for f in files:
        if not f.lower().endswith(".html"):
            continue
        low = f.lower()
        if low.startswith("google") or low.startswith("yandex_") or low.startswith("yandex-"):
            skipped += 1; continue
        p = os.path.join(root, f)
        with open(p, "rb") as fh:
            raw = fh.read()
        try:
            s = raw.decode("utf-8")
        except UnicodeDecodeError:
            print("пропуск (не UTF-8):", p); skipped += 1; continue
        if "</head>" not in s.lower():
            skipped += 1; continue
        if "/favicon.ico" in s and "/site.webmanifest" in s and (IMG in s or not FORCE and re.search(r'property=["\']og:image["\']', s, re.I)):
            skipped += 1; continue
        nl = "\r\n" if s.count("\r\n") > s.count("\n") / 2 else "\n"
        has_og = bool(re.search(r'property=["\']og:image["\']', s, re.I))
        t = LINK_ICON.sub("", s)
        t = THEME.sub("", t)
        add = ICONS
        if has_og and not FORCE:
            kept += 1
        else:
            t = OG_ANY.sub("", t)
            add += OG
        add = add.replace("\n", nl)
        i = t.lower().rfind("</head>")
        t = t[:i] + add + t[i:]
        if t != s:
            with open(p, "wb") as fh:
                fh.write(t.encode("utf-8"))
            changed += 1
print("Обновлено страниц:", changed)
print("из них со своим og:image (оставлен без изменений):", kept)
print("Пропущено файлов:", skipped)
