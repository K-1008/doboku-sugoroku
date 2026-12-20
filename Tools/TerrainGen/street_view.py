import json, math
import pave_seams as P, street_graph as G, town_fill as T
d = P.load(); g = json.load(open("ground_left.json")); gz = T.ground_sampler(g)
S = G.load(); B, nb = G.graph(S)
x0, y0, x1, y1 = 3500, -24000, 50000, 24000
res = 100.0
W, H = int((x1 - x0) / res), int((y1 - y0) / res)
rgb = bytearray(W * H * 3)
for j in range(H):
    for i in range(W):
        z = gz(x0 + i * res, y0 + j * res)
        col = (20, 60, 140) if (z is None or z < -60) else (60, 110, 60)
        rgb[(j * W + i) * 3:(j * W + i) * 3 + 3] = bytes(col)
def paint(c5, col):
    P.RES = res
    R = P.Raster(x0, y0, x1, y1); R.w, R.h = W, H
    for k in R.cells(*c5):
        rgb[k * 3:k * 3 + 3] = bytes(col)
for c in d["cover"]:
    if c[2] > 3500: paint(c[2:7], (150, 150, 150))
for b in d["block"]:
    if b[1] > 3500 and not b[0].startswith(("Town_Tree", "Town_Bush", "Park_")): paint(b[1:6], (150, 100, 60))
for c in S: paint(c[2:7], (40, 40, 40))
for i in nb:
    if len(nb[i]) <= 1: paint((S[i][2], S[i][3], 0, 350, 350), (255, 40, 40))
for (x, y) in d["cells"]:
    if x > 3500: paint((x, y, 0, 250, 250), (255, 230, 0))
P.png("street_view.png", W, H, rgb)
