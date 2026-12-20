"""Draw road_ends.json over the carriageways and water (2026-09-25). Host python. -> road_ends_map.png
North is up, east is right. Grey = carriageway, dark grey = hidden paved roads, blue = water, green = land,
brown = land above +150, red = open end (with its number and a stub pointing where the road was heading).

    python road_ends_map.py [x0 y0 x1 y1 res]
"""
import json
import math
import os
import sys

import pave_seams as P
import road_ends as R
import town_fill as T

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = {  # 3x5 digits
    "0": "111101101101111", "1": "010110010010111", "2": "111001111100111", "3": "111001111001111",
    "4": "101101111001001", "5": "111100111001111", "6": "111100111101111", "7": "111001001001001",
    "8": "111101111101111", "9": "111101111001111"}


def main(x0=-48000, y0=-30000, x1=51000, y1=30000, res=100):
    g = json.load(open(os.path.join(HERE, "ground_all.json")))
    gz = T.ground_sampler(g)
    pieces = json.load(open(os.path.join(HERE, "road_ends_dump.json")))
    ends = json.load(open(os.path.join(HERE, "road_ends.json")))
    W, H = int((x1 - x0) / res), int((y1 - y0) / res)
    img = bytearray(W * H * 3)

    def put(i, j, c):
        if 0 <= i < W and 0 <= j < H:
            k = (j * W + i) * 3                      # pave_seams.png writes the last row first: north up
            img[k:k + 3] = bytes(c)

    for j in range(H):
        for i in range(W):
            z = gz(x0 + (i + 0.5) * res, y0 + (j + 0.5) * res)
            put(i, j, (40, 70, 140) if z is None or z < -150 else ((120, 95, 60) if z > 150 else (60, 110, 60)))
    for p in pieces:
        col = (80, 80, 80) if p[8] else (190, 190, 190)
        cx, cy, yaw, hx, hy = p[2], p[3], p[4], p[5], p[6]
        r = math.radians(yaw)
        ext = abs(math.cos(r)) * hx + abs(math.sin(r)) * hy, abs(math.sin(r)) * hx + abs(math.cos(r)) * hy
        for j in range(int((cy - ext[1] - y0) / res), int((cy + ext[1] - y0) / res) + 1):
            for i in range(int((cx - ext[0] - x0) / res), int((cx + ext[0] - x0) / res) + 1):
                if R.inside(p, x0 + (i + 0.5) * res, y0 + (j + 0.5) * res, 0):
                    put(i, j, col)
    for n, e in enumerate(ends):
        i, j = int((e["x"] - x0) / res), int((e["y"] - y0) / res)
        for s in range(0, 1500, res):
            put(int((e["x"] + e["dir"][0] * s - x0) / res), int((e["y"] + e["dir"][1] * s - y0) / res), (255, 60, 60))
        for di in range(-2, 3):
            for dj in range(-2, 3):
                put(i + di, j + dj, (255, 0, 0))
        for d, ch in enumerate(str(n)):
            glyph = FONT[ch]
            for gy in range(5):
                for gx in range(3):
                    if glyph[gy * 3 + gx] == "1":
                        for sx in range(2):
                            for sy in range(2):
                                put(i + 4 + d * 8 + gx * 2 + sx, j + 12 - gy * 2 - sy, (255, 255, 0))
    P.png(os.path.join(HERE, "road_ends_map.png"), W, H, img)
    for n, e in enumerate(ends):
        print(n, e["label"], e["x"], e["y"])


if __name__ == "__main__":
    a = [int(float(v)) for v in sys.argv[1:]]
    main(*a) if a else main()
