"""Обложки для статей о «Сканере тестов» — в стиле обложки README (доска в точку, бумажка со скотчем, экраны веером).
Запуск из корня проекта: python store/статья/make_covers.py
Нужны store/rustore/screens/*.png и store/rustore/icon-512.png. Результат — store/статья/обложки/*.png."""
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
FONTS = os.path.join(ROOT, "app", "src", "main", "res", "font")
STORE = os.path.join(ROOT, "store", "rustore")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "обложки")
os.makedirs(OUT, exist_ok=True)

INK = (46, 42, 37)
BOARD = (233, 226, 212)
LEMON = (255, 240, 160)
MINT = (168, 230, 207)
SKY = (217, 242, 255)
ROSE = (255, 183, 197)
PEACH = (255, 214, 186)
LAVENDER = (199, 206, 255)
TAPE_Y = (255, 214, 90, 210)
TAPE_B = (150, 205, 245, 200)
TAPE_P = (245, 150, 175, 200)

hand = lambda s: ImageFont.truetype(os.path.join(FONTS, "amatic_sc_bold.ttf"), s)
body = lambda s: ImageFont.truetype(os.path.join(FONTS, "nunito_bold.ttf"), s)
_m = ImageDraw.Draw(Image.new("RGB", (1, 1)))


def dotted(w, h, color):
    im = Image.new("RGB", (w, h), color)
    d = ImageDraw.Draw(im)
    dot = tuple(max(0, c - 20) for c in color)
    for y in range(5, h, 12):
        for x in range(5, w, 12):
            d.ellipse((x - 1, y - 1, x + 1, y + 1), fill=dot)
    return im


def shadowed(im, radius=12, off=(10, 14), alpha=80):
    w, h = im.size
    sh = Image.new("RGBA", (w + 60, h + 60), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((30 + off[0], 30 + off[1], 30 + off[0] + w, 30 + off[1] + h), radius, fill=(0, 0, 0, alpha))
    sh = sh.filter(ImageFilter.GaussianBlur(12))
    sh.paste(im, (30, 30), im if im.mode == "RGBA" else None)
    return sh


def paste_note(im, lines, size, xy, angle=-2, tape=TAPE_Y, pad=(44, 14), line_gap=0.92):
    """Белая бумажка с рукописным заголовком и полоской скотча сверху."""
    f = hand(size)
    w = int(max(_m.textlength(l, font=f) for l in lines)) + 2 * pad[0]
    lh = int(size * line_gap)
    h = lh * len(lines) + 2 * pad[1] + int(size * 0.18)
    note = Image.new("RGBA", (w, h), (255, 255, 255, 255))
    d = ImageDraw.Draw(note)
    for i, l in enumerate(lines):
        lw = _m.textlength(l, font=f)
        d.text(((w - lw) / 2, pad[1] + i * lh - size * 0.08), l, font=f, fill=INK)
    note = shadowed(note.rotate(angle, expand=True, resample=Image.BICUBIC), 4, (8, 10), 60)
    im.paste(note, xy, note)
    t = Image.new("RGBA", (170, 42), tape).rotate(-angle * 2 - 3, expand=True, resample=Image.BICUBIC)
    im.paste(t, (xy[0] + note.size[0] // 2 - 85, xy[1] - 4), t)
    return note.size


def phone(fn, w, ang):
    sc = Image.open(os.path.join(STORE, "screens", fn)).convert("RGB")
    h = int(w * sc.size[1] / sc.size[0])
    sc = sc.resize((w, h), Image.LANCZOS).convert("RGBA")
    mk = Image.new("L", sc.size, 0)
    ImageDraw.Draw(mk).rounded_rectangle((0, 0, w - 1, h - 1), int(w * 0.09), fill=255)
    sc.putalpha(mk)
    return shadowed(sc.rotate(ang, expand=True, resample=Image.BICUBIC), 26, (8, 12), 90)


def icon_badge(im, xy, size=96):
    ic = Image.open(os.path.join(STORE, "icon-512.png")).convert("RGBA").resize((size, size), Image.LANCZOS)
    m = Image.new("L", ic.size, 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, size - 1, size - 1), int(size * 0.24), fill=255)
    ic.putalpha(m)
    s = shadowed(ic, 20, (5, 6), 60)
    im.paste(s, (xy[0] - 30, xy[1] - 30), s)
    d = ImageDraw.Draw(im)
    d.text((xy[0] + size + 22, xy[1] + size / 2 - 40), "Сканер тестов", font=hand(72), fill=INK)


def chips(im, items, x, y, size=26):
    d = ImageDraw.Draw(im)
    fc = body(size)
    hgt = int(size * 1.9)
    for t, c in items:
        w = d.textlength(t, font=fc) + 40
        d.rounded_rectangle((x, y, x + w, y + hgt), hgt // 2, fill=c, outline=INK, width=3)
        d.text((x + 20, y + (hgt - size * 1.32) / 2), t, font=fc, fill=INK)
        x += w + 14


def text_lines(im, lines, x, y, size=32, gap=1.45):
    d = ImageDraw.Draw(im)
    for l in lines:
        d.text((x, y), l, font=body(size), fill=INK)
        y += int(size * gap)


def wide(name, bg, title, sub, chip_items, shots, tape=TAPE_Y):
    """Обложка 1600×800: слева заголовок и подпись, справа два экрана веером."""
    W, H = 1600, 800
    im = dotted(W, H, bg)
    icon_badge(im, (80, 60))
    _, nh = paste_note(im, title, 100, (55, 175), angle=-2, tape=tape)
    y = 175 + nh + 4
    text_lines(im, sub, 92, y, 30, gap=1.4)
    chips(im, chip_items, 92, H - 108)
    # экраны: задний повёрнут вправо, передний — влево
    a = phone(shots[0], 300, 6)
    b = phone(shots[1], 300, -5)
    im.paste(a, (940, 45), a)
    im.paste(b, (1170, 105), b)
    im.save(os.path.join(OUT, name), optimize=True)


def square(name, bg, title, sub, shots, tape=TAPE_Y):
    """Квадрат 1080×1080 для постов: заголовок сверху, три экрана веером снизу."""
    S = 1080
    im = dotted(S, S, bg)
    f = hand(108)
    nw = int(max(_m.textlength(l, font=f) for l in title)) + 88
    paste_note(im, title, 108, ((S - nw) // 2 - 30, 55), angle=-2, tape=tape)
    d = ImageDraw.Draw(im)
    fb = body(32)
    y = 350
    for l in sub:
        d.text(((S - d.textlength(l, font=fb)) / 2, y), l, font=fb, fill=INK)
        y += 46
    pos = [(120, 500, 8), (365, 470, 0), (610, 500, -8)]
    for fn, (px, py, ang) in zip(shots, pos):
        p = phone(fn, 300, ang)
        im.paste(p, (px - 40, py), p)
    im.save(os.path.join(OUT, name), optimize=True)


wide(
    "1_проверка_класса.png", LEMON,
    ["Проверить класс", "за пару минут"],
    ["Ученики закрашивают кружки, вы снимаете", "бланки телефоном — оценки и ошибки", "приложение посчитает само."],
    [("бесплатно", MINT), ("без рекламы", SKY), ("без интернета", ROSE)],
    ["02.png", "01.png"],
)
wide(
    "2_отчёт_для_завуча.png", LAVENDER,
    ["Отчёт, который", "не стыдно показать"],
    ["Средняя оценка, качество знаний,", "сравнение классов и трудные вопросы.", "Выгрузка в Excel и PDF."],
    [("классы", LEMON), ("варианты", MINT), ("вопросы", ROSE)],
    ["06.png", "05.png"], tape=TAPE_B,
)
wide(
    "3_фамилия_сама.png", SKY,
    ["Фамилия", "подставится сама"],
    ["Именные бланки на весь класс из журнала.", "При проверке приложение узнаёт ученика", "по номеру на бланке."],
    [("до 4 вариантов", LEMON), ("классы из Excel", MINT)],
    ["04.png", "03.png"], tape=TAPE_P,
)
wide(
    "4_без_интернета.png", MINT,
    ["Без интернета", "и без рекламы"],
    ["Всё считается на телефоне. Фото бланков", "и оценки учеников никуда не уходят.", "Нет регистрации и подписок."],
    [("бесплатно", LEMON), ("Android 8+", SKY), ("RuStore", ROSE)],
    ["07.png", "08.png"],
)
square(
    "5_квадрат_для_поста.png", BOARD,
    ["Проверка тестов", "по фото"],
    ["Оценки, ошибки и отчёт по классу —", "телефоном, бесплатно и без интернета"],
    ["01.png", "02.png", "05.png"],
)
for f in sorted(os.listdir(OUT)):
    print(f, os.path.getsize(os.path.join(OUT, f)) // 1024, "КБ")
