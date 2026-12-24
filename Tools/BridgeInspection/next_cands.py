"""Places for the defects on the evening / night pictures of the bridge inspection (2026-12-23). Host python and editor.
    python Tools/BridgeInspection/next_cands.py [overlay.jpg]     # checks + 1000 draws per bridge
CANDS[art] = {"steel": [(x, y, size)], "conc": [...]}; design px on 1920x1080. All places of one bridge are at least
100 px apart from each other, so any draw works (y >= 310: the point text above the magnifier must stay off the score plates). The magnifier centre stays inside y 150..850. NEED = (steel, rebar, spalling, efflorescence).
"""
import math
import random
import sys


def _mir(ps):
    return ps + [(1920 - x, y, s) for x, y, s in ps]


CANDS = {
    1: {"steel": [(x, 372 + (6 if i % 2 else -6), 96) for i, x in enumerate((219, 380, 715, 879, 1039, 1202, 1536, 1700))],
        "conc": _mir([(52, 360, 92), (62, 500, 96), (120, 640, 76), (222, 580, 92), (207, 692, 84), (277, 766, 92), (350, 682, 88),
                      (445, 620, 80), (548, 570, 76), (655, 524, 70)])},
    # night picture 2 (1.2 x closer, 2026-12-23 afternoon); the places of the first one are in Saved/Backup_docs/bridge_art_20261223/Tools
    2: {"steel": [(x, 479, 94) for x in (208, 312, 431, 665, 783, 901, 1138, 1256, 1374, 1609, 1712)],
        "conc": _mir([(102, 330, 74), (102, 450, 76), (89, 594, 78), (89, 698, 90), (89, 800, 84),
                      (208, 612, 80), (208, 716, 90), (208, 818, 80)])},
}
NEED = {1: (3, 4, 4, 4), 2: (6, 4, 1, 4)}
POINTS = (8, 6, 6, 4)   # rebar, spalling, corrosion, efflorescence


def draw(art, rnd):
    s, c = CANDS[art]["steel"][:], CANDS[art]["conc"][:]
    rnd.shuffle(s)
    rnd.shuffle(c)
    n, r, p, e = NEED[art]
    return [(q, 2) for q in s[:n]] + [(q, t) for q, t in zip(c, [0] * r + [1] * p + [3] * e)]


def check(trials=1000):
    out = {}
    for art, d in CANDS.items():
        al = d["steel"] + d["conc"]
        md = min(math.dist(a[:2], b[:2]) for i, a in enumerate(al) for b in al[:i])
        rnd, ok, seen = random.Random(art), 0, set()
        for _ in range(trials):
            q = draw(art, rnd)
            dm = min(math.dist(a[0][:2], b[0][:2]) for i, a in enumerate(q) for b in q[:i])
            ok += len(q) == 15 and dm >= 100 and sum((8, 6, 6, 4)[t] for _, t in q) == 90 and all(
                a[2] / 2 <= a[0] + 6 and a[0] + a[2] / 2 <= 1926 and a[1] >= 310 and a[1] <= 850 for a, _ in q)
            seen.add(tuple(sorted(q)))
        out[art] = dict(steel=len(d["steel"]), conc=len(d["conc"]), min_dist=round(md, 1), ok="%d/%d" % (ok, trials), different=len(seen))
    return out


if __name__ == "__main__":
    print(check())
    if len(sys.argv) > 1:
        import os
        from PIL import Image, ImageDraw
        A = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "Saved", "ChatRoles", "bridge_art")
        sh = Image.new("RGB", (1920, 2160))
        for k, (art, f) in enumerate(((1, "T_BI_Background_EveningArch.png"), (2, "T_BI_Background_NightSuspension2.png"))):
            im = Image.open(os.path.join(A, f)).convert("RGB")
            d = ImageDraw.Draw(im)
            for kind, col in (("steel", (0, 220, 255)), ("conc", (255, 80, 0))):
                for x, y, s in CANDS[art][kind]:
                    d.rectangle([x - s / 2, y - s / 2, x + s / 2, y + s / 2], outline=col, width=3)
            sh.paste(im, (0, 1080 * k))
        sh.save(sys.argv[1], quality=88)
