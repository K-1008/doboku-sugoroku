# -*- coding: utf-8 -*-
"""
UEで撮ったスクリーンショットと、仕様書のモックを見比べるための画像を作る。

使い方:
  python compare_screenshot.py <スクリーンショット.png> <モック.png> [出力フォルダ]
出力:
  compare_side.png   … 左右に並べた画像
  compare_blend.png  … 半透明で重ねた画像（ずれている部品が二重に見える）
  compare_diff.png   … 差分（明るいところほど違う）
  標準出力に、差の大きい領域の座標（1920x1080基準）を表示する
必要: pip install pillow numpy
"""
import sys, os
import numpy as np
from PIL import Image, ImageChops, ImageOps

def main():
    if len(sys.argv) < 3:
        print(__doc__); return
    shot = Image.open(sys.argv[1]).convert("RGB").resize((1920, 1080), Image.LANCZOS)
    mock = Image.open(sys.argv[2]).convert("RGB").resize((1920, 1080), Image.LANCZOS)
    out = sys.argv[3] if len(sys.argv) > 3 else "."
    os.makedirs(out, exist_ok=True)
    side = Image.new("RGB", (3840, 1080)); side.paste(shot, (0, 0)); side.paste(mock, (1920, 0))
    side.save(os.path.join(out, "compare_side.png"))
    Image.blend(shot, mock, 0.5).save(os.path.join(out, "compare_blend.png"))
    diff = ImageOps.autocontrast(ImageChops.difference(shot, mock).convert("L"))
    diff.save(os.path.join(out, "compare_diff.png"))
    # 背景（マップ）は実機とモックで違うので、差分はUIの位置ずれの目安として使う
    d = np.array(diff) > 128
    h, w = d.shape; cell = 60
    hot = []
    for y in range(0, h, cell):
        for x in range(0, w, cell):
            r = d[y:y+cell, x:x+cell].mean()
            if r > 0.25: hot.append((round(r, 2), x, y))
    hot.sort(reverse=True)
    print("差の大きい領域（割合, x, y, 60x60単位）上位20:")
    for r, x, y in hot[:20]: print(f"  {r:.2f}  x={x}..{x+cell}  y={y}..{y+cell}")

if __name__ == "__main__":
    main()
