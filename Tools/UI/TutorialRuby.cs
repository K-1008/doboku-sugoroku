// Image editor used to add furigana to the baked-in text of T_TutorialPanel (the game start explanation).
// Loaded from tutorial_ruby.ps1 with Add-Type. All coordinates passed in are ORIGINAL image pixels;
// the canvas is the original upscaled by S so new text is drawn at 2x and stays sharp.
using System;
using System.Collections.Generic;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.Drawing.Imaging;
using System.Drawing.Text;
using System.Runtime.InteropServices;
using System.Text.RegularExpressions;

public class TutorialRuby
{
    public const int S = 2;
    public Bitmap Canvas;
    int W, H;
    int[] Px;   // ARGB, row-major
    public string FontName = "BIZ UDPGothic";

    public TutorialRuby(string src)
    {
        using (var img = new Bitmap(src))
        {
            W = img.Width * S; H = img.Height * S;
            Canvas = new Bitmap(W, H, PixelFormat.Format32bppArgb);
            using (var g = Graphics.FromImage(Canvas))
            {
                g.InterpolationMode = InterpolationMode.HighQualityBicubic;
                g.PixelOffsetMode = PixelOffsetMode.HighQuality;
                g.DrawImage(img, new Rectangle(0, 0, W, H));
            }
        }
        Pull();
    }

    void Pull()
    {
        var d = Canvas.LockBits(new Rectangle(0, 0, W, H), ImageLockMode.ReadOnly, PixelFormat.Format32bppArgb);
        Px = new int[W * H]; Marshal.Copy(d.Scan0, Px, 0, Px.Length); Canvas.UnlockBits(d);
    }
    void Push()
    {
        var d = Canvas.LockBits(new Rectangle(0, 0, W, H), ImageLockMode.WriteOnly, PixelFormat.Format32bppArgb);
        Marshal.Copy(Px, 0, d.Scan0, Px.Length); Canvas.UnlockBits(d);
    }

    static void Rgb(int c, out float r, out float g, out float b) { r = (c >> 16) & 255; g = (c >> 8) & 255; b = c & 255; }
    static int Pack(float r, float g, float b)
    {
        return unchecked((int)0xFF000000) | ((int)Clamp(r) << 16) | ((int)Clamp(g) << 8) | (int)Clamp(b);
    }
    static float Clamp(float v) { return v < 0 ? 0 : v > 255 ? 255 : v; }

    // Background of a rectangle, per row: mean of a few columns at the left and right edges, lerped across.
    float[,] Background(int x0, int y0, int x1, int y1)
    {
        int w = x1 - x0, h = y1 - y0;
        var bg = new float[h, 6];
        for (int j = 0; j < h; j++)
        {
            float lr = 0, lg = 0, lb = 0, rr = 0, rg = 0, rb = 0;
            for (int k = 0; k < 3; k++)
            {
                float r, g, b;
                Rgb(Px[(y0 + j) * W + x0 + k], out r, out g, out b); lr += r; lg += g; lb += b;
                Rgb(Px[(y0 + j) * W + x1 - 1 - k], out r, out g, out b); rr += r; rg += g; rb += b;
            }
            bg[j, 0] = lr / 3; bg[j, 1] = lg / 3; bg[j, 2] = lb / 3; bg[j, 3] = rr / 3; bg[j, 4] = rg / 3; bg[j, 5] = rb / 3;
        }
        return bg;
    }

    void BgAt(float[,] bg, int j, float t, out float r, out float g, out float b)
    {
        r = bg[j, 0] + (bg[j, 3] - bg[j, 0]) * t;
        g = bg[j, 1] + (bg[j, 4] - bg[j, 1]) * t;
        b = bg[j, 2] + (bg[j, 5] - bg[j, 2]) * t;
    }

    /// Shrinks the "ink" inside a rect (original coords) around its horizontal centre.
    /// anchor: "top" keeps the top edge at newEdge, "bottom" keeps the bottom edge at newEdge.
    public void Shrink(int ox0, int oy0, int ox1, int oy1, float scale, string anchor, int newEdge)
    {
        int x0 = ox0 * S, y0 = oy0 * S, x1 = ox1 * S, y1 = oy1 * S, w = x1 - x0, h = y1 - y0;
        var bg = Background(x0, y0, x1, y1);
        var src = new int[w * h]; var alpha = new float[w * h];
        for (int j = 0; j < h; j++)
            for (int i = 0; i < w; i++)
            {
                int c = Px[(y0 + j) * W + x0 + i]; src[j * w + i] = c;
                float r, g, b, br, bgg, bb; Rgb(c, out r, out g, out b); BgAt(bg, j, (float)i / (w - 1), out br, out bgg, out bb);
                float d = Math.Abs(r - br) + Math.Abs(g - bgg) + Math.Abs(b - bb);
                alpha[j * w + i] = Math.Min(1f, Math.Max(0f, (d - 18f) / 60f));
            }
        // clear to background
        for (int j = 0; j < h; j++)
            for (int i = 0; i < w; i++)
            {
                float r, g, b; BgAt(bg, j, (float)i / (w - 1), out r, out g, out b); Px[(y0 + j) * W + x0 + i] = Pack(r, g, b);
            }
        int nh = (int)Math.Round(h * scale), nw = (int)Math.Round(w * scale);
        int ny0 = anchor == "top" ? newEdge * S : newEdge * S - nh;
        int nx0 = x0 + (w - nw) / 2;
        for (int j = 0; j < nh; j++)
        {
            int dy = ny0 + j; if (dy < 0 || dy >= H) continue;
            for (int i = 0; i < nw; i++)
            {
                int dx = nx0 + i;
                float sx = (i + 0.5f) / scale - 0.5f, sy = (j + 0.5f) / scale - 0.5f;
                int ix = (int)Math.Floor(sx), iy = (int)Math.Floor(sy); float fx = sx - ix, fy = sy - iy;
                float ar = 0, ag = 0, ab = 0, aa = 0;
                for (int q = 0; q < 4; q++)
                {
                    int xx = Math.Min(w - 1, Math.Max(0, ix + (q & 1))), yy = Math.Min(h - 1, Math.Max(0, iy + (q >> 1)));
                    float wt = ((q & 1) == 1 ? fx : 1 - fx) * ((q >> 1) == 1 ? fy : 1 - fy);
                    float a = alpha[yy * w + xx] * wt; float r, g, b; Rgb(src[yy * w + xx], out r, out g, out b);
                    ar += r * a; ag += g * a; ab += b * a; aa += a;
                }
                if (aa <= 0.001f) continue;
                float or_, og, ob; Rgb(Px[dy * W + dx], out or_, out og, out ob);
                float cr = ar / aa, cg = ag / aa, cb = ab / aa;
                Px[dy * W + dx] = Pack(or_ + (cr - or_) * aa, og + (cg - og) * aa, ob + (cb - ob) * aa);
            }
        }
        Push();
    }

    /// Moves a horizontal band (original coords) by dy; the uncovered strip is left as is.
    public void MoveBand(int ox0, int oy0, int ox1, int oy1, int ody)
    {
        int x0 = ox0 * S, y0 = oy0 * S, x1 = ox1 * S, y1 = oy1 * S, dy = ody * S, w = x1 - x0;
        var band = new int[w * (y1 - y0)];
        for (int j = y0; j < y1; j++) Array.Copy(Px, j * W + x0, band, (j - y0) * w, w);
        for (int j = y0; j < y1; j++) Array.Copy(band, (j - y0) * w, Px, (j + dy) * W + x0, w);
        Push();
    }

    /// Fills a rect with its own edge background (per-row lerp), i.e. erases what is inside.
    public void Erase(int ox0, int oy0, int ox1, int oy1)
    {
        int x0 = ox0 * S, y0 = oy0 * S, x1 = ox1 * S, y1 = oy1 * S, w = x1 - x0, h = y1 - y0;
        var bg = Background(x0, y0, x1, y1);
        for (int j = 0; j < h; j++)
            for (int i = 0; i < w; i++)
            {
                float r, g, b; BgAt(bg, j, (float)i / (w - 1), out r, out g, out b); Px[(y0 + j) * W + x0 + i] = Pack(r, g, b);
            }
        Push();
    }

    // ---------------------------------------------------------------- text
    Font MakeFont(float px) { return new Font(FontName, px, FontStyle.Bold, GraphicsUnit.Pixel); }

    // Tight glyph-box offset and height of a CJK ideograph at this pixel size.
    void Metrics(float px, out float top, out float height)
    {
        using (var p = new GraphicsPath())
        using (var ff = new FontFamily(FontName))
        {
            p.AddString("国", ff, (int)FontStyle.Bold, px, new PointF(0, 0), StringFormat.GenericTypographic);
            var b = p.GetBounds(); top = b.Top; height = b.Height;
        }
    }

    float Advance(Graphics g, string s, float px)
    {
        if (s.Length == 0) return 0;
        using (var f = MakeFont(px))
        {
            var fmt = (StringFormat)StringFormat.GenericTypographic.Clone();
            fmt.FormatFlags |= StringFormatFlags.MeasureTrailingSpaces;
            return g.MeasureString(s, f, 100000, fmt).Width;
        }
    }

    void Glyphs(Graphics g, string s, float x, float glyphTop, float px, Color fill, Color stroke, float strokeW)
    {
        if (s.Length == 0) return;
        float top, hh; Metrics(px, out top, out hh);
        using (var p = new GraphicsPath())
        using (var ff = new FontFamily(FontName))
        {
            p.AddString(s, ff, (int)FontStyle.Bold, px, new PointF(x, glyphTop - top), StringFormat.GenericTypographic);
            if (strokeW > 0)
                using (var pen = new Pen(stroke, strokeW * 2) { LineJoin = LineJoin.Round }) g.DrawPath(pen, p);
            using (var br = new SolidBrush(fill)) g.FillPath(br, p);
        }
    }

    Graphics G()
    {
        var g = Graphics.FromImage(Canvas);
        g.SmoothingMode = SmoothingMode.AntiAlias; g.TextRenderingHint = TextRenderingHint.AntiAliasGridFit;
        g.PixelOffsetMode = PixelOffsetMode.HighQuality;
        return g;
    }

    /// Draws furigana centred on cx (original coords) with its glyph box bottom at bottom.
    public void Ruby(float cx, float bottom, string kana, float px, Color fill, Color stroke, float strokeW)
    {
        using (var g = G())
        {
            float top, hh; Metrics(px * S, out top, out hh);
            float w = Advance(g, kana, px * S);
            Glyphs(g, kana, cx * S - w / 2, bottom * S - hh, px * S, fill, stroke, strokeW * S);
        }
        Pull();
    }

    /// Draws one line of text with [漢字:よみ] ruby markup, centred on cx. glyphTop is the top of the base glyphs.
    public void Line(float cx, float glyphTop, string markup, float px, float rubyPx, float rubyGap, Color fill, Color stroke, float strokeW)
    {
        var parts = new List<string[]>();
        int pos = 0;
        foreach (Match m in Regex.Matches(markup, @"\[([^:\]]+):([^\]]+)\]"))
        {
            if (m.Index > pos) parts.Add(new[] { markup.Substring(pos, m.Index - pos), "" });
            parts.Add(new[] { m.Groups[1].Value, m.Groups[2].Value });
            pos = m.Index + m.Length;
        }
        if (pos < markup.Length) parts.Add(new[] { markup.Substring(pos), "" });
        using (var g = G())
        {
            float P = px * S, RP = rubyPx * S;
            var widths = new List<float>(); float total = 0;
            foreach (var p in parts)
            {
                float bw = Advance(g, p[0], P), rw = p[1].Length > 0 ? Advance(g, p[1], RP) : 0;
                // ruby may overhang the neighbouring kana by up to half a ruby character on each side
                float w = Math.Max(bw, rw - Math.Min(Math.Max(0, rw - bw), RP)); widths.Add(w); total += w;
            }
            float x = cx * S - total / 2, top = glyphTop * S;
            float rt, rh; Metrics(RP, out rt, out rh);
            for (int k = 0; k < parts.Count; k++)
            {
                var p = parts[k]; float w = widths[k];
                float bw = Advance(g, p[0], P);
                Glyphs(g, p[0], x + (w - bw) / 2, top, P, fill, stroke, strokeW * S);
                if (p[1].Length > 0)
                {
                    float rw = Advance(g, p[1], RP);
                    Glyphs(g, p[1], x + (w - rw) / 2, top - rubyGap * S - rh, RP, fill, stroke, strokeW * S * 0.7f);
                }
                x += w;
            }
        }
        Pull();
    }

    public void Save(string dst) { Canvas.Save(dst, ImageFormat.Png); }
}
