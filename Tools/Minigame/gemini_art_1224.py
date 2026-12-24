"""Seven Gemini pictures from the user (2026-12-24) -> SourceArt/UI/Race1224: two seamless floors + normals, plate, 4 icons, flag mark, fence, arrow board.
python gemini_art_1224.py <folder with the uploads>"""
import sys, os, glob
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
U = sys.argv[1]; O = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../SourceArt/UI/Race1224'); os.makedirs(O, exist_ok=True)
L = lambda k: Image.open(glob.glob(os.path.join(U, k + '-image.jpg'))[0]).convert('RGB')
ID = dict(arrow='d422930b', fence='1259c872', plate='06a67d11', mark='476433ba', road='b69731b0', icons='ac8cc612', snow='143e3165')
def save(im, n): im.save(os.path.join(O, n + '.png')); print(n, im.size, im.mode)


def floor(k, name, boost, nstr):
    """the picture is a 2 x 2 repeat already: take one repeat and cross-fade 128 px over the joint"""
    a = np.asarray(L(ID[k]), float); n, b = 1024, 128
    q = a[256:256 + n + b, 256:256 + n + b]
    w = np.linspace(0, 1, b)
    x = q[:, :n].copy(); x[:, :b] = q[:, n:n + b] * (1 - w)[None, :, None] + q[:, :b] * w[None, :, None]
    y = x[:n].copy(); y[:b] = x[n:n + b] * (1 - w)[:, None, None] + x[:b] * w[:, None, None]
    m = y.mean((0, 1)); y = np.clip(m + (y - m) * boost, 0, 255)
    save(Image.fromarray(y.round().astype('uint8')), 'T_' + name)
    h = y.mean(2); h = sum(np.roll(np.roll(h, i, 0), j, 1) for i in (-1, 0, 1) for j in (-1, 0, 1)) / 9
    gx, gy = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * nstr, (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * nstr
    v = np.dstack([-gx, gy * -1, np.ones_like(h)]); v /= np.linalg.norm(v, axis=2, keepdims=True)
    save(Image.fromarray(((v * .5 + .5) * 255).round().astype('uint8')), 'T_' + name + '_N')


def cut(im, tol=26):
    """white paper around the picture -> alpha, softened by one pixel"""
    im = im.copy(); w, h = im.size; mark = (255, 0, 255)
    for p in ((0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)): ImageDraw.floodfill(im, p, mark, thresh=tol)
    bg = (np.asarray(im) == mark).all(2)
    al = Image.fromarray((~bg * 255).astype('uint8')).filter(ImageFilter.MinFilter(5)).filter(ImageFilter.GaussianBlur(1.2))
    return al


def with_alpha(im, al):
    o = im.convert('RGBA'); o.putalpha(al); return o.crop(al.point(lambda v: 255 if v > 128 else 0).getbbox())


floor('road', 'RaceRoad', 1.25, 0.10)
floor('snow', 'RaceSnowRoad', 1.7, 0.05)

ic = L(ID['icons']); al = cut(ic); h = 1024
for n, (x, y) in dict(Mud=(0, 0), Gravel=(1, 0), Asphalt=(0, 1), Snow=(1, 1)).items():
    b = (x * h, y * h, x * h + h, y * h + h); save(with_alpha(ic.crop(b), al.crop(b)).resize((256, 256), Image.LANCZOS), 'T_RaceIcon_' + n)

pl = L(ID['plate']); q = with_alpha(pl, cut(pl)); W, H = q.size; print('plate', W, H)
a = np.asarray(q).astype(int); row = a[int(H * .075), :, :3].sum(1); d = row[W // 4:3 * W // 4] - row[W // 4:3 * W // 4].mean()
per = max(range(100, 260), key=lambda s: (d[s:] * d[:-s]).sum() / (len(d) - s)); print('stripe period', per)
want = H * 1600 / 300; k = round((want - W) / per); c = W // 2
out = Image.new('RGBA', (W + k * per, H)); out.paste(q.crop((0, 0, c, H)), (0, 0))
for i in range(k): out.paste(q.crop((c, 0, c + per, H)), (c + i * per, 0))
out.paste(q.crop((c, 0, W, H)), (c + k * per, 0))
save(out.resize((2048, 384), Image.LANCZOS), 'T_RacePlate')
s = out.copy(); dr = ImageDraw.Draw(s); wv = s.size[0]; yel = s.getpixel((wv // 2, H // 2))
for x0, x1 in ((.018, .135), (1 - .135, 1 - .018)): dr.rectangle([int(W * x0) if x0 < .5 else wv - int(W * (1 - x0)), int(H * .27), int(W * x1) if x0 < .5 else wv - int(W * (1 - x1)), int(H * .73)], fill=yel)
save(s.resize((2048, 384), Image.LANCZOS), 'T_RacePlateSign')

mk = L(ID['mark']).convert('L'); b = mk.point(lambda v: 255 if v > 90 else 0).getbbox(); r = max(b[2] - b[0], b[3] - b[1]); cx, cy = (b[0] + b[2]) // 2, (b[1] + b[3]) // 2; r = int(r * .56)
mk = mk.crop((cx - r, cy - r, cx + r, cy + r)).resize((512, 512), Image.LANCZOS)
# only the helmet: with the crossed tools below, a flag far away looked like a skull and crossbones
hl = mk.crop((120, 16, 392, 226)).resize((490, 378), Image.LANCZOS); mk = Image.new('L', (512, 512), 0); mk.paste(hl, (11, 62)); save(mk, 'T_RaceFlagMark')

f = L(ID['fence']); w = f.size[0] / 2000; f = f.crop((int(125 * w), int(28 * w), int(1875 * w), int(1306 * w))); fw, fh = f.size
g = np.asarray(f, int); y0, y1 = int(68 * w), int(80 * w); al = np.full((fh, fw), 255, 'uint8')
sat = g.max(2) - g.min(2); top = g[:int(14 * w)].min(2) > 232; al[:int(14 * w)][top] = 0
gap = (g[y0 - 2:y1 + 2].min(2) > 236); al[y0 - 2:y1 + 2][gap] = 0
o = f.convert('RGBA'); o.putalpha(Image.fromarray(al)); save(o.resize((1024, 768), Image.LANCZOS), 'T_TownFence')
ar = L(ID['arrow']); save(with_alpha(ar, cut(ar, 40)).resize((512, 512), Image.LANCZOS), 'T_TownArrow')
