# PV v3: テロップ (1920x1080 透過 PNG) をルビ付きで作る (2026-09-30, 位置修正 2026-12-20)
#   python telop3.py <outdir>
# v2 からの変更: ゲームの UI と重ならない位置へ
#   t02_logo  上の HUD と重なる -> 下げる (y 330 -> 450)
#   t03_dice / t09_matome  左下の「○Pのばん」と重なる -> 右へ寄せる (cx)
#   t05_before / t05_after  上中央の説明文の箱と重なる -> 左下へ
#   t06_quiz  暗くなった上の HUD と重なる -> HUD と「正解は」の箱の間へ
#   t08_cpu   現場監督の説明と重なる -> edl_v3.json で説明が出る前に消す
# 文言の変更 (ナレーション n06/n08 に合わせる): t06_quiz「クイズで土木を学べる！」、t08_cpu「人の遊び方を学んだCPUも参戦！」
# ルビの書き方: "{地震|じしん}" -> 漢字の上に小さくよみがなを付ける。
# ルール (ユーザー指定): 小学4年以降で習う漢字にはルビを振る。熟語の一部だけが対象でも、熟語全体に振る。
#   例: 堤防 / 建設 / 重機 / 点検 / 参戦 / 完成 / 下水道管 / 地震 / 舗装 / 備え / 振る
# デザイン: 紺の角丸の箱 + 上辺に工事の黄黒しましま (big) / 黄色い札 + 左に黄黒しましま (badge)
import os, re, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1920, 1080
BOLD = r"C:\Windows\Fonts\BIZ-UDGothicB.ttc"
PROJ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
LOGO = os.path.join(PROJ, "Docs", "タイトル画面", "タイトル一体版.png")

NAVY = (16, 36, 84, 235)
NAVY_S = (16, 36, 84, 255)
YELLOW = (255, 204, 0, 255)
BLACK = (24, 24, 24, 255)
WHITE = (255, 255, 255, 255)


def _font(size):
    return ImageFont.truetype(BOLD, size)


def parse(text):
    """'{地震|じしん}が来た' -> [('地震', 'じしん'), ('が来た', None)]"""
    out, pos = [], 0
    for m in re.finditer(r"\{([^|}]+)\|([^}]+)\}", text):
        if m.start() > pos:
            out.append((text[pos:m.start()], None))
        out.append((m.group(1), m.group(2)))
        pos = m.end()
    if pos < len(text):
        out.append((text[pos:], None))
    return out


def measure(d, parts, size):
    f = _font(size)
    return sum(d.textlength(b, font=f) for b, _ in parts)


def draw_ruby_line(d, parts, cx, cy, size, fill, stroke=0, stroke_fill=None, anchor_left=None):
    """base text vertically centered at cy; ruby (0.42x) above each annotated block"""
    f = _font(size)
    rf = _font(max(14, int(size * 0.42)))
    total = measure(d, parts, size)
    x = anchor_left if anchor_left is not None else cx - total / 2
    for base, ruby in parts:
        bw = d.textlength(base, font=f)
        d.text((x, cy), base, font=f, fill=fill, anchor="lm", stroke_width=stroke, stroke_fill=stroke_fill)
        if ruby:
            rw = d.textlength(ruby, font=rf)
            ry = cy - size * 0.5 - rf.size * 0.55
            if rw > bw:   # ruby wider than the base: center it anyway (slight overhang is normal)
                rx = x + bw / 2 - rw / 2
                d.text((rx, ry), ruby, font=rf, fill=fill, anchor="lm", stroke_width=max(0, stroke // 2), stroke_fill=stroke_fill)
            else:         # spread the kana evenly over the base
                n = len(ruby)
                step = bw / n
                for i, ch in enumerate(ruby):
                    d.text((x + step * (i + 0.5), ry), ch, font=rf, fill=fill, anchor="mm",
                           stroke_width=max(0, stroke // 2), stroke_fill=stroke_fill)
        x += bw
    return total


def stripes(d, box, band=16, gap=18):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=YELLOW)
    k = x0 - (y1 - y0)
    while k < x1:
        d.polygon([(k, y1), (k + gap, y1), (k + gap + (y1 - y0), y0), (k + (y1 - y0), y0)], fill=BLACK)
        k += gap * 2


def _shadow(img, off=6, blur=10, a=0.5):
    al = img.split()[3].point(lambda v: v * a)
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    sh.putalpha(al)
    sh = sh.filter(ImageFilter.GaussianBlur(blur))
    out = Image.new("RGBA", img.size, (0, 0, 0, 0))
    out.alpha_composite(sh, (off, off))
    out.alpha_composite(img)
    return out


def big(text, y=900, size=84, cx=W / 2):
    """紺の箱 + 上辺しましま + 白い大きな文字 (ルビ対応)。y は箱の中心、cx は箱の横の中心"""
    parts = parse(text)
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    while measure(d, parts, size) > W - 360:
        size -= 4
    tw = measure(d, parts, size)
    has_ruby = any(r for _, r in parts)
    padx, top_pad = 64, (0.62 if has_ruby else 0.38) * size
    bh = size + top_pad + 0.34 * size
    x0, x1 = cx - tw / 2 - padx, cx + tw / 2 + padx
    y0 = y - bh / 2
    stripe_h = 16
    stripes(d, (x0 + 18, y0 - stripe_h, x1 - 18, y0 + 2))
    d.rounded_rectangle((x0, y0, x1, y0 + bh), radius=22, fill=NAVY)
    cy = y0 + top_pad + size * 0.5
    draw_ruby_line(d, parts, cx, cy, size, WHITE)
    return _shadow(img)


def badge(text, x=70, y=195, size=66):
    """黄色い札 + 左端しましま + 黒文字 (左上、HUD の下)。施設名・ミニゲーム名用"""
    parts = parse(text)
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    tw = measure(d, parts, size)
    has_ruby = any(r for _, r in parts)
    sw, padx = 34, 36
    top_pad = (0.62 if has_ruby else 0.34) * size
    bh = size + top_pad + 0.3 * size
    box = (x, y, x + sw + padx * 2 + tw, y + bh)
    d.rounded_rectangle(box, radius=16, fill=YELLOW, outline=BLACK, width=6)
    # しましま (左端)
    band = Image.new("RGBA", (sw, int(bh) - 12), (0, 0, 0, 0))
    bd = ImageDraw.Draw(band)
    stripes(bd, (0, 0, sw, band.height), gap=12)
    img.alpha_composite(band, (x + 6, int(y) + 6))
    d.line((x + 6 + sw, y + 4, x + 6 + sw, y + bh - 4), fill=BLACK, width=5)
    draw_ruby_line(d, parts, 0, y + top_pad + size * 0.5, size, BLACK, anchor_left=x + 6 + sw + padx)
    return _shadow(img, off=5, blur=7)


def compare(text, color, x=60, y=195, size=58):
    """「備えがないと…」「備えがあると！」の比較ラベル (ルビ対応)"""
    parts = parse(text)
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    tw = measure(d, parts, size)
    top_pad = 0.62 * size if any(r for _, r in parts) else 0.34 * size
    bh = size + top_pad + 0.32 * size
    d.rounded_rectangle((x, y, x + tw + 64, y + bh), radius=18, fill=color, outline=WHITE, width=6)
    draw_ruby_line(d, parts, 0, y + top_pad + size * 0.5, size, WHITE, anchor_left=x + 32)
    return _shadow(img, off=4, blur=6)


def logo_only(y=540, lw=1500):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    logo = Image.open(LOGO).convert("RGBA")
    logo = logo.resize((lw, int(logo.height * lw / logo.width)), Image.LANCZOS)
    img.alpha_composite(logo, ((W - lw) // 2, y - logo.height // 2))
    return _shadow(img, off=8, blur=14, a=0.6)


RED = (200, 40, 40, 255)
GREEN = (24, 140, 64, 255)
ITEMS = {
    "t01_mondai": lambda: big("この町、問題だらけ!?", size=100),
    "t02_logo": lambda: logo_only(y=450, lw=1300),   # 上の HUD (y<200) にかからない高さ
    "t03_dice": lambda: big("サイコロを{振|ふ}って町を進もう！", cx=1150),   # 左下の「○Pのばん」(x<440) を避ける
    "t04_bridge": lambda: badge("橋"),
    "t04_road": lambda: badge("道路{舗装|ほそう}"),
    "t04_levee": lambda: badge("{堤防|ていぼう}"),
    "t05_sonae": lambda: big("{備|そな}えが町を守る！", size=100),
    "t05_before": lambda: compare("{備|そな}えがないと…", RED, y=870),   # 上中央の説明文 (y 215-535) を避けて左下へ
    "t05_after": lambda: compare("{備|そな}えがあると！", GREEN, y=870),
    "t06_quiz": lambda: big("クイズで土木を学べる！", y=282, size=80),   # 選択肢 (下半分) と暗い HUD (y<200) の間
    "t07_race": lambda: badge("{重機|じゅうき}レース"),
    "t07_pipe": lambda: badge("{下水道管|げすいどうかん}そうじ", x=20, y=15),   # 2P のロボット視点なので左上の「1P」表示を隠す
    "t07_bridge": lambda: badge("橋の{点検|てんけん}"),
    "t08_players": lambda: big("1～4人で遊べる！", y=445, size=76),   # 「プレイ設定」の札と人数・CPU の枠の間
    "t08_cpu": lambda: big("人の遊び方を学んだCPUも{参戦|さんせん}！", size=76, cx=1150),   # ナレーション n08 と同じ言い方。左下の「○Pのばん」を避ける
    "t09_matome": lambda: big("遊んで、学んで、町をつくろう！", size=80, cx=1150),   # 左下の「3Pのばん」を避ける
    "t10_end": lambda: logo_only(y=500, lw=1500),
}

if __name__ == "__main__":
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    for k, fn in ITEMS.items():
        fn().save(os.path.join(out, k + ".png"))
    print(len(ITEMS), "telops ->", out)
