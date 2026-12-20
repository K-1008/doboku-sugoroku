# PV: テロップ / ラベル / エンドカードの透過 PNG (1920x1080) を作る (2026-09-29)
#   python telop.py <outdir>
import os, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1920, 1080
BOLD = r"C:\Windows\Fonts\BIZ-UDGothicB.ttc"
PROJ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
LOGO = os.path.join(PROJ, "Docs", "タイトル画面", "タイトル一体版.png")

NAVY = (16, 36, 84, 255)
YELLOW = (255, 214, 0, 255)


def _font(size):
    return ImageFont.truetype(BOLD, size)


def _shadow(img, off=6, blur=8):
    a = img.split()[3].point(lambda v: v * 0.55)
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    sh.putalpha(a)
    sh = sh.filter(ImageFilter.GaussianBlur(blur))
    out = Image.new("RGBA", img.size, (0, 0, 0, 0))
    out.alpha_composite(sh, (off, off))
    out.alpha_composite(img)
    return out


def big(text, y=880, size=92, fill=(255, 255, 255, 255), stroke=NAVY):
    """大きな白文字 + 紺の太いフチ (画面下の中央)"""
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    f = _font(size)
    while d.textlength(text, font=f) > W - 160:
        size -= 4
        f = _font(size)
    d.text((W // 2, y), text, font=f, fill=fill, anchor="mm", stroke_width=max(8, size // 9), stroke_fill=stroke)
    return _shadow(img)


def badge(text, x=90, y=250, size=72):
    """黄色い札 + 黒文字 (左上、HUD の下)。施設名・ミニゲーム名用"""
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    f = _font(size)
    tw = d.textlength(text, font=f)
    pad = 34
    box = (x, y, x + tw + pad * 2, y + size + pad * 1.4)
    d.rounded_rectangle(box, radius=26, fill=YELLOW, outline=(20, 20, 20, 255), width=7)
    # 工事現場のしましま (左端)
    d.text((x + pad, (box[1] + box[3]) / 2), text, font=f, fill=(20, 20, 20, 255), anchor="lm")
    return _shadow(img, off=5, blur=6)


def compare(text, color, x=60, y=250, size=64):
    """「整備前」「整備後」の比較ラベル"""
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    f = _font(size)
    tw = d.textlength(text, font=f)
    box = (x, y, x + tw + 60, y + size + 40)
    d.rounded_rectangle(box, radius=20, fill=color, outline=(255, 255, 255, 255), width=6)
    d.text((x + 30, (box[1] + box[3]) / 2), text, font=f, fill=(255, 255, 255, 255), anchor="lm")
    return _shadow(img, off=4, blur=5)


def band(text, top=850, size=80):
    """画面下いっぱいの紺の帯 + 白文字"""
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rectangle((0, top, W, H), fill=(16, 36, 84, 255))
    d.rectangle((0, top, W, top + 10), fill=YELLOW)
    d.text((W // 2, (top + H) // 2 + 5), text, font=_font(size), fill=(255, 255, 255, 255), anchor="mm")
    return img


def endcard(team="チーム CULVERT", members="木下 豪 ・ 渡部 洸太郎"):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    logo = Image.open(LOGO).convert("RGBA")
    lw = 1500
    logo = logo.resize((lw, int(logo.height * lw / logo.width)), Image.LANCZOS)
    img.alpha_composite(logo, ((W - lw) // 2, 170))
    d = ImageDraw.Draw(img)
    d.text((W // 2, 820), team, font=_font(88), fill=(255, 255, 255, 255), anchor="mm", stroke_width=10, stroke_fill=NAVY)
    d.text((W // 2, 930), members, font=_font(56), fill=(255, 255, 255, 255), anchor="mm", stroke_width=7, stroke_fill=NAVY)
    return _shadow(img)


def logo_only(y=330, lw=1300):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    logo = Image.open(LOGO).convert("RGBA")
    logo = logo.resize((lw, int(logo.height * lw / logo.width)), Image.LANCZOS)
    img.alpha_composite(logo, ((W - lw) // 2, y - logo.height // 2))
    return _shadow(img)


ITEMS = {
    "t01_mondai": lambda: big("この町、問題だらけ!?", size=110),
    "t02_logo": lambda: logo_only(),
    "t03_dice": lambda: big("サイコロを振って町を進もう！"),
    "t04_bridge": lambda: badge("橋"),
    "t04_road": lambda: badge("道路"),
    "t04_levee": lambda: badge("堤防"),
    "t04_dam": lambda: badge("ダム"),
    "t04_sewage": lambda: badge("下水処理場"),
    "t05_sonae": lambda: big("備えが町を守る！", size=110),
    "t05_before": lambda: compare("そなえが ないと…", (200, 40, 40, 255)),
    "t05_after": lambda: compare("そなえが あると！", (20, 140, 60, 255)),
    "t06_quiz": lambda: big("遊びながら土木を学ぼう！"),
    "t07_race": lambda: badge("重機レース"),
    "t07_pipe": lambda: badge("下水道管そうじ", x=20, y=15),   # 2P のロボット視点なので左上の「1P」表示を隠す
    "t07_bridge": lambda: badge("橋の点検"),
    "t08_players": lambda: big("1～4人で遊べる！", y=450),   # 人数設定画面の UI (画面下半分) を避ける
    "t08_cpu": lambda: big("学習したCPUも参戦", y=930, size=80, fill=YELLOW),
    "t09_matome": lambda: big("遊んで、学んで、町をつくろう！"),
    "t10_minna": lambda: band("みんなの力で、安全な町を完成させよう！"),   # 結果画面の仮の成績表を帯で隠す
    "t10_end": lambda: logo_only(y=540, lw=1500),   # ユーザー指示 (2026-09-29): チーム名・メンバー名は入れない
}

if __name__ == "__main__":
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    for k, fn in ITEMS.items():
        fn().save(os.path.join(out, k + ".png"))
    print(len(ITEMS), "telops")
