# Crop a region of a PNG and scale it up, for inspecting pixel positions.
# usage: crop.ps1 <src> <dst> <x> <y> <w> <h> [scale] [gridStep]
param([string]$src, [string]$dst, [int]$x, [int]$y, [int]$w, [int]$h, [int]$scale = 2, [int]$grid = 0)
Add-Type -AssemblyName System.Drawing
$img = [System.Drawing.Bitmap]::FromFile($src)
$out = New-Object System.Drawing.Bitmap ($w * $scale), ($h * $scale)
$g = [System.Drawing.Graphics]::FromImage($out)
$g.InterpolationMode = [System.Drawing.Drawing2D.InterpolationMode]::NearestNeighbor
$g.DrawImage($img, (New-Object System.Drawing.Rectangle 0, 0, ($w * $scale), ($h * $scale)), (New-Object System.Drawing.Rectangle $x, $y, $w, $h), [System.Drawing.GraphicsUnit]::Pixel)
if ($grid -gt 0) {
    $pen = New-Object System.Drawing.Pen ([System.Drawing.Color]::FromArgb(160, 255, 0, 255)), 1
    $font = New-Object System.Drawing.Font "Arial", 9
    $firstX = [int]([Math]::Ceiling($x / $grid) * $grid)
    for ($gx = $firstX; $gx -lt $x + $w; $gx += $grid) {
        $px = ($gx - $x) * $scale; $g.DrawLine($pen, $px, 0, $px, $h * $scale)
        $g.DrawString("$gx", $font, [System.Drawing.Brushes]::Magenta, $px + 1, 0)
    }
    $firstY = [int]([Math]::Ceiling($y / $grid) * $grid)
    for ($gy = $firstY; $gy -lt $y + $h; $gy += $grid) {
        $py = ($gy - $y) * $scale; $g.DrawLine($pen, 0, $py, $w * $scale, $py)
        $g.DrawString("$gy", $font, [System.Drawing.Brushes]::Magenta, 0, $py + 1)
    }
}
$out.Save($dst, [System.Drawing.Imaging.ImageFormat]::Png)
$g.Dispose(); $out.Dispose(); $img.Dispose()
