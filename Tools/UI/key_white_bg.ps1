# Cut a plain white background out of an AI-generated character PNG (no Python imaging libs needed).
# Flood fill from the image border through near-white pixels; reached pixels get alpha from their distance to white
# (soft anti-aliased edge). White areas enclosed by the character's dark outline (helmet, paper) are kept.
# Then crop to the alpha bounding box + margin.
#   powershell -ExecutionPolicy Bypass -File key_white_bg.ps1 in.png out.png
param([string]$In, [string]$Out, [int]$Connect = 228, [int]$FullWhite = 248, [int]$Margin = 12)
Add-Type -ReferencedAssemblies System.Drawing -TypeDefinition @"
using System; using System.Collections.Generic; using System.Drawing; using System.Drawing.Imaging;
using System.Runtime.InteropServices;
public static class KeyWhite {
  public static void Run(string src, string dst, int connect, int full, int margin) {
    Bitmap b0 = new Bitmap(src);
    Bitmap b = new Bitmap(b0.Width, b0.Height, PixelFormat.Format32bppArgb);
    using (Graphics g = Graphics.FromImage(b)) g.DrawImage(b0, 0, 0, b0.Width, b0.Height);
    b0.Dispose();
    int w = b.Width, h = b.Height;
    BitmapData d = b.LockBits(new Rectangle(0,0,w,h), ImageLockMode.ReadWrite, PixelFormat.Format32bppArgb);
    byte[] px = new byte[w*h*4]; Marshal.Copy(d.Scan0, px, 0, px.Length);
    bool[] seen = new bool[w*h]; Queue<int> q = new Queue<int>();
    Func<int,int> minc = i => Math.Min(px[i*4], Math.Min(px[i*4+1], px[i*4+2]));
    for (int x = 0; x < w; x++) { q.Enqueue(x); q.Enqueue((h-1)*w + x); }
    for (int y = 0; y < h; y++) { q.Enqueue(y*w); q.Enqueue(y*w + w-1); }
    while (q.Count > 0) {
      int i = q.Dequeue(); if (seen[i]) continue;
      if (minc(i) < connect) continue;
      seen[i] = true;
      int x = i % w, y = i / w;
      if (x > 0) q.Enqueue(i-1); if (x < w-1) q.Enqueue(i+1);
      if (y > 0) q.Enqueue(i-w); if (y < h-1) q.Enqueue(i+w);
    }
    int minx = w, miny = h, maxx = -1, maxy = -1;
    for (int i = 0; i < w*h; i++) {
      int a = 255;
      if (seen[i]) { double f = (double)(full - minc(i)) / (full - connect); a = (int)(255 * Math.Max(0, Math.Min(1, f))); }
      else {
        // pixels next to the background but not reached: keep them opaque
      }
      px[i*4+3] = (byte)a;
      if (a == 0) { px[i*4] = px[i*4+1] = px[i*4+2] = 0; }
      else { int x = i % w, y = i / w; if (x < minx) minx = x; if (x > maxx) maxx = x; if (y < miny) miny = y; if (y > maxy) maxy = y; }
    }
    Marshal.Copy(px, 0, d.Scan0, px.Length); b.UnlockBits(d);
    minx = Math.Max(0, minx - margin); miny = Math.Max(0, miny - margin);
    maxx = Math.Min(w-1, maxx + margin); maxy = Math.Min(h-1, maxy + margin);
    Bitmap c = b.Clone(new Rectangle(minx, miny, maxx-minx+1, maxy-miny+1), PixelFormat.Format32bppArgb);
    c.Save(dst, ImageFormat.Png);
    Console.WriteLine("size " + c.Width + "x" + c.Height + " crop " + minx + "," + miny);
  }
  public static void Preview(string src, string dst) {
    Bitmap s = new Bitmap(src); Bitmap o = new Bitmap(s.Width, s.Height);
    using (Graphics g = Graphics.FromImage(o)) { g.Clear(Color.FromArgb(40, 90, 60)); g.DrawImage(s, 0, 0, s.Width, s.Height); }
    o.Save(dst, ImageFormat.Png);
  }
}
"@
[KeyWhite]::Run($In, $Out, $Connect, $FullWhite, $Margin)
[KeyWhite]::Preview($Out, ($Out -replace '\.png$', '_preview.png'))
