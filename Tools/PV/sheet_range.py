# PV: クリップの指定区間を細かく並べる (2026-09-29)
#   python sheet_range.py out.png t0 t1 step clip1.mkv [clip2.mkv ...]
import os, subprocess, sys
from PIL import Image, ImageDraw
from sheet import FF

TW, TH = 160, 90


def main(out, t0, t1, step, clips):
    ts = []
    t = t0
    while t <= t1 + 1e-6:
        ts.append(round(t, 2))
        t += step
    sheet = Image.new("RGB", (TW * len(ts), (TH + 14) * len(clips)), "black")
    d = ImageDraw.Draw(sheet)
    for r, c in enumerate(clips):
        for i, t in enumerate(ts):
            f = os.path.join(os.path.dirname(out), "_f.png")
            subprocess.run([os.path.join(FF, "ffmpeg"), "-y", "-loglevel", "error", "-ss", f"{t:.2f}", "-i", c,
                            "-frames:v", "1", "-vf", f"scale={TW}:{TH}", f])
            if os.path.exists(f):
                sheet.paste(Image.open(f), (i * TW, r * (TH + 14) + 14))
                os.remove(f)
            d.text((i * TW + 2, r * (TH + 14) + 1), f"{os.path.basename(c)[:14]} {t}", fill="yellow")
    sheet.save(out)


if __name__ == "__main__":
    main(sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]), sys.argv[5:])
