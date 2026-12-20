# PV: 録画クリップの確認用コンタクトシート (2026-09-29)
#   python sheet.py out.png clip1.mkv [clip2.mkv ...]   -> 各クリップから等間隔に 5 枚、1 行 1 クリップ
import glob, os, subprocess, sys, tempfile
from PIL import Image, ImageDraw

FF = glob.glob(os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\WinGet\Packages\Gyan.FFmpeg*\ffmpeg-*\bin"))[0]
N, TW, TH = 5, 256, 144


def dur(p):
    return float(subprocess.check_output([os.path.join(FF, "ffprobe"), "-v", "error", "-show_entries", "format=duration",
                                          "-of", "csv=p=0", p]).strip())


def main(out, clips):
    sheet = Image.new("RGB", (TW * N, (TH + 16) * len(clips)), "black")
    d = ImageDraw.Draw(sheet)
    tmp = tempfile.mkdtemp()
    for r, c in enumerate(clips):
        L = dur(c)
        for i in range(N):
            t = L * (i + 0.5) / N
            f = os.path.join(tmp, f"{r}_{i}.png")
            subprocess.run([os.path.join(FF, "ffmpeg"), "-y", "-loglevel", "error", "-ss", f"{t:.2f}", "-i", c,
                            "-frames:v", "1", "-vf", f"scale={TW}:{TH}", f])
            if os.path.exists(f):
                sheet.paste(Image.open(f), (i * TW, r * (TH + 16) + 16))
            d.text((i * TW + 2, r * (TH + 16) + 2), f"{os.path.basename(c)} {t:.1f}/{L:.1f}s", fill="yellow")
    sheet.save(out)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:])
