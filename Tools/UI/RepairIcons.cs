// Repair / inspection icons for the disaster menu (2026-09-26). Run through make_repair_icons.ps1.
// Repair  = the related facility icon + an orange badge with a crossed wrench and hammer (bottom right).
// Inspect = the building icon's oval frame, interior blurred and lightened, a clipboard with checks + magnifier,
//           and a green check badge. Disabled versions use the per-channel linear map fitted on
//           T_Icon_Levee -> T_Icon_Levee_Disabled (d = a*lum + b*c + k), so they match the existing art.
using System;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.Drawing.Imaging;
using System.Runtime.InteropServices;

public static class RepairIcons
{
    static byte[] Read(Bitmap b) {
        var d = b.LockBits(new Rectangle(0, 0, b.Width, b.Height), ImageLockMode.ReadOnly, PixelFormat.Format32bppArgb);
        var a = new byte[d.Stride * b.Height]; Marshal.Copy(d.Scan0, a, 0, a.Length); b.UnlockBits(d); return a;
    }
    static void Write(Bitmap b, byte[] a) {
        var d = b.LockBits(new Rectangle(0, 0, b.Width, b.Height), ImageLockMode.WriteOnly, PixelFormat.Format32bppArgb);
        Marshal.Copy(a, 0, d.Scan0, a.Length); b.UnlockBits(d);
    }
    static Bitmap Load(string p) { using (var t = new Bitmap(p)) { var b = new Bitmap(t.Width, t.Height, PixelFormat.Format32bppArgb); using (var g = Graphics.FromImage(b)) g.DrawImage(t, 0, 0, t.Width, t.Height); return b; } }

    // ---- disabled map ----
    public static double[,] FitDisabled(string normal, string disabled) {
        var n = Read(Load(normal)); var d = Read(Load(disabled));
        var coef = new double[3, 3];
        for (int ch = 0; ch < 3; ch++) {
            double[,] m = new double[3, 3]; double[] v = new double[3];
            for (int i = 0; i < n.Length; i += 4) {
                if (n[i + 3] < 250) continue;
                double lum = 0.114 * n[i] + 0.587 * n[i + 1] + 0.299 * n[i + 2];
                double[] x = { lum, n[i + ch], 1.0 };
                for (int r = 0; r < 3; r++) { v[r] += x[r] * d[i + ch]; for (int c = 0; c < 3; c++) m[r, c] += x[r] * x[c]; }
            }
            var s = Solve(m, v); for (int k = 0; k < 3; k++) coef[ch, k] = s[k];
        }
        return coef;
    }
    static double[] Solve(double[,] a, double[] b) {
        int n = 3; var m = new double[n, n + 1];
        for (int r = 0; r < n; r++) { for (int c = 0; c < n; c++) m[r, c] = a[r, c]; m[r, n] = b[r]; }
        for (int p = 0; p < n; p++) {
            int best = p; for (int r = p + 1; r < n; r++) if (Math.Abs(m[r, p]) > Math.Abs(m[best, p])) best = r;
            for (int c = 0; c <= n; c++) { var t = m[p, c]; m[p, c] = m[best, c]; m[best, c] = t; }
            for (int r = 0; r < n; r++) { if (r == p) continue; double f = m[r, p] / m[p, p]; for (int c = p; c <= n; c++) m[r, c] -= f * m[p, c]; }
        }
        return new[] { m[0, n] / m[0, 0], m[1, n] / m[1, 1], m[2, n] / m[2, 2] };
    }
    public static void MakeDisabled(string src, string dst, double[,] k) {
        var b = Load(src); var a = Read(b);
        for (int i = 0; i < a.Length; i += 4) {
            double lum = 0.114 * a[i] + 0.587 * a[i + 1] + 0.299 * a[i + 2];
            double[] o = new double[3];
            for (int ch = 0; ch < 3; ch++) o[ch] = k[ch, 0] * lum + k[ch, 1] * a[i + ch] + k[ch, 2];
            for (int ch = 0; ch < 3; ch++) a[i + ch] = (byte)Math.Max(0, Math.Min(255, Math.Round(o[ch])));
        }
        Write(b, a); b.Save(dst, ImageFormat.Png); b.Dispose();
    }

    // ---- drawing helpers ----
    static Color C(int r, int g, int b, int a = 255) { return Color.FromArgb(a, r, g, b); }
    static void Badge(Graphics g, float cx, float cy, float r, Color top, Color bottom) {
        g.FillEllipse(new SolidBrush(C(70, 40, 16)), cx - r - 5, cy - r - 5, 2 * r + 10, 2 * r + 10);
        g.FillEllipse(Brushes.White, cx - r - 2, cy - r - 2, 2 * r + 4, 2 * r + 4);
        using (var br = new LinearGradientBrush(new RectangleF(cx - r, cy - r, 2 * r, 2 * r), top, bottom, 90f))
            g.FillEllipse(br, cx + 2 - r, cy + 2 - r, 2 * r - 4, 2 * r - 4);
        using (var hl = new SolidBrush(C(255, 255, 255, 70))) g.FillEllipse(hl, cx - r * 0.62f, cy - r * 0.8f, r * 1.1f, r * 0.55f);
    }
    static void Stroke(Graphics g, GraphicsPath p, float w, Color fill, Color edge) {
        using (var pe = new Pen(edge, w + 6) { StartCap = LineCap.Round, EndCap = LineCap.Round, LineJoin = LineJoin.Round }) g.DrawPath(pe, p);
        using (var pf = new Pen(fill, w) { StartCap = LineCap.Round, EndCap = LineCap.Round, LineJoin = LineJoin.Round }) g.DrawPath(pf, p);
    }
    static void Tools(Graphics g, float cx, float cy, float s) {
        var edge = C(92, 50, 18);
        // hammer (behind): handle + head, rotated -40 deg
        var st = g.Save(); g.TranslateTransform(cx, cy); g.RotateTransform(-40); g.ScaleTransform(s, s);
        using (var p = new GraphicsPath()) { p.AddLine(0, 26, 0, -10); Stroke(g, p, 8, C(214, 150, 84), edge); }
        using (var head = new GraphicsPath()) {
            head.AddRectangle(new RectangleF(-17, -24, 34, 13));
            using (var pe = new Pen(edge, 5) { LineJoin = LineJoin.Round }) g.DrawPath(pe, head);
            using (var hb = new LinearGradientBrush(new RectangleF(-17, -24, 34, 13), C(236, 240, 244), C(150, 160, 172), 90f)) g.FillPath(hb, head);
        }
        g.Restore(st);
        // wrench (front): handle + open ring, rotated +40 deg
        st = g.Save(); g.TranslateTransform(cx, cy); g.RotateTransform(40); g.ScaleTransform(s, s);
        using (var p = new GraphicsPath()) { p.AddLine(0, 27, 0, -6); p.StartFigure(); p.AddArc(-10, -30, 20, 20, -50, 280); Stroke(g, p, 8, C(232, 236, 240), edge); }
        g.Restore(st);
    }
    static void Check(Graphics g, float cx, float cy, float s, Color fill, Color edge, float w) {
        using (var p = new GraphicsPath()) {
            p.AddLines(new[] { new PointF(cx - 0.55f * s, cy), new PointF(cx - 0.15f * s, cy + 0.4f * s), new PointF(cx + 0.6f * s, cy - 0.45f * s) });
            Stroke(g, p, w, fill, edge);
        }
    }

    public static void MakeRepair(string src, string dst) {
        var b = Load(src);
        using (var g = Graphics.FromImage(b)) {
            g.SmoothingMode = SmoothingMode.AntiAlias; g.PixelOffsetMode = PixelOffsetMode.HighQuality;
            Badge(g, 312, 116, 40, C(255, 190, 64), C(236, 110, 20));
            Tools(g, 312, 118, 1.15f);
        }
        b.Save(dst, ImageFormat.Png); b.Dispose();
    }

    public static void MakeInspect(string frameSrc, string dst) {
        var b = Load(frameSrc); int W = b.Width, H = b.Height; var a = Read(b);
        // interior = opaque pixels at least R px away from any transparent pixel (keeps the cream frame ring)
        const int R = 9; var op = new bool[W * H];
        for (int i = 0; i < W * H; i++) op[i] = a[i * 4 + 3] > 200;
        var rowMin = new bool[W * H]; var inside = new bool[W * H];
        for (int y = 0; y < H; y++) for (int x = 0; x < W; x++) { bool ok = true; for (int k = -R; k <= R && ok; k++) { int xx = x + k; if (xx < 0 || xx >= W || !op[y * W + xx]) ok = false; } rowMin[y * W + x] = ok; }
        for (int y = 0; y < H; y++) for (int x = 0; x < W; x++) { bool ok = true; for (int k = -R; k <= R && ok; k++) { int yy = y + k; if (yy < 0 || yy >= H || !rowMin[yy * W + x]) ok = false; } inside[y * W + x] = ok; }
        // repaint the interior as a clean pastel sky + two soft hills (a blur of the old scene left a blotchy band)
        for (int y = 0; y < H; y++) for (int x = 0; x < W; x++) {
            int i = y * W + x; if (!inside[i]) continue;
            double t = y / (double)H;
            double r = 178 + 60 * t, g = 222 + 26 * t, bl = 250 - 4 * t;                         // sky
            double h1 = 112 - 16 * Math.Sin((x + 30) / 70.0), h2 = 128 - 12 * Math.Sin((x + 140) / 55.0);
            if (y > h1) { r = 176; g = 222; bl = 150; }                                             // far hill
            if (y > h2) { r = 150; g = 206; bl = 118; }                                             // near hill
            a[i * 4] = (byte)bl; a[i * 4 + 1] = (byte)g; a[i * 4 + 2] = (byte)r;
        }
        Write(b, a);
        using (var g = Graphics.FromImage(b)) {
            g.SmoothingMode = SmoothingMode.AntiAlias; g.PixelOffsetMode = PixelOffsetMode.HighQuality;
            var edge = C(78, 48, 22);
            // clipboard
            var board = RoundRect(new RectangleF(118, 30, 104, 118), 11);
            using (var pe = new Pen(edge, 5)) g.DrawPath(pe, board);
            using (var bb = new LinearGradientBrush(new RectangleF(118, 30, 104, 118), C(214, 146, 76), C(170, 104, 48), 90f)) g.FillPath(bb, board);
            var paper = RoundRect(new RectangleF(127, 44, 86, 96), 6);
            g.FillPath(new SolidBrush(C(255, 252, 240)), paper);
            var clip = RoundRect(new RectangleF(149, 22, 42, 20), 7);
            using (var pe = new Pen(edge, 4)) g.DrawPath(pe, clip);
            using (var cb = new LinearGradientBrush(new RectangleF(149, 22, 42, 20), C(230, 234, 238), C(150, 158, 168), 90f)) g.FillPath(cb, clip);
            for (int r = 0; r < 3; r++) {
                float y = 64 + r * 26;
                g.FillRectangle(new SolidBrush(C(255, 255, 255)), 135, y - 8, 16, 16);
                using (var pe = new Pen(C(120, 110, 96), 2.5f)) g.DrawRectangle(pe, 135, y - 8, 16, 16);
                Check(g, 144, y - 1, 14, C(60, 190, 70), C(20, 90, 30), 4.5f);
                using (var pl = new Pen(C(190, 180, 164), 5) { StartCap = LineCap.Round, EndCap = LineCap.Round }) g.DrawLine(pl, 161, y, 202, y);
            }
            // magnifier over the clipboard's lower right
            float mx = 222, my = 104, mr = 23;
            using (var pe = new Pen(edge, 16) { StartCap = LineCap.Round, EndCap = LineCap.Round }) g.DrawLine(pe, mx + 16, my + 16, mx + 34, my + 34);
            using (var ph = new Pen(C(60, 90, 150), 10) { StartCap = LineCap.Round, EndCap = LineCap.Round }) g.DrawLine(ph, mx + 16, my + 16, mx + 34, my + 34);
            g.FillEllipse(new SolidBrush(C(200, 236, 255, 150)), mx - mr, my - mr, 2 * mr, 2 * mr);
            using (var pe = new Pen(edge, 14)) g.DrawEllipse(pe, mx - mr, my - mr, 2 * mr, 2 * mr);
            using (var pr = new Pen(C(70, 110, 175), 9)) g.DrawEllipse(pr, mx - mr, my - mr, 2 * mr, 2 * mr);
            using (var gl = new Pen(C(255, 255, 255, 200), 4) { StartCap = LineCap.Round, EndCap = LineCap.Round }) g.DrawArc(gl, mx - mr + 9, my - mr + 9, 2 * mr - 18, 2 * mr - 18, 200, 70);
            // green check badge
            Badge(g, 300, 62, 30, C(120, 220, 110), C(40, 160, 60));
            Check(g, 301, 64, 26, Color.White, C(20, 90, 30), 7);
        }
        b.Save(dst, ImageFormat.Png); b.Dispose();
    }
    static GraphicsPath RoundRect(RectangleF r, float rad) {
        var p = new GraphicsPath(); float d = rad * 2;
        p.AddArc(r.X, r.Y, d, d, 180, 90); p.AddArc(r.Right - d, r.Y, d, d, 270, 90);
        p.AddArc(r.Right - d, r.Bottom - d, d, d, 0, 90); p.AddArc(r.X, r.Bottom - d, d, d, 90, 90); p.CloseFigure(); return p;
    }
    static double[] BoxBlur(double[] s, int W, int H, int r, bool horiz) {
        var o = new double[s.Length];
        for (int y = 0; y < H; y++) for (int x = 0; x < W; x++) for (int c = 0; c < 3; c++) {
            double sum = 0; int n = 0;
            for (int k = -r; k <= r; k++) {
                int xx = horiz ? x + k : x, yy = horiz ? y : y + k;
                if (xx < 0 || yy < 0 || xx >= W || yy >= H) continue;
                sum += s[(yy * W + xx) * 3 + c]; n++;
            }
            o[(y * W + x) * 3 + c] = sum / n;
        }
        return o;
    }
}
