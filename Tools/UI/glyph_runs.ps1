# Print the column runs (and row extent) of "ink" pixels inside a rectangle.
# ink = pixels far from the given background colour. usage: glyph_runs.ps1 <src> x y w h bgR bgG bgB [tol] [minGap]
param([string]$src, [int]$x, [int]$y, [int]$w, [int]$h, [int]$bR, [int]$bG, [int]$bB, [int]$tol = 90, [int]$gap = 2)
Add-Type -AssemblyName System.Drawing
$img = [System.Drawing.Bitmap]::FromFile($src)
$cols = New-Object int[] $w
$rowMin = 99999; $rowMax = -1
for ($i = 0; $i -lt $w; $i++) {
    for ($j = 0; $j -lt $h; $j++) {
        $c = $img.GetPixel($x + $i, $y + $j)
        $d = [Math]::Abs($c.R - $bR) + [Math]::Abs($c.G - $bG) + [Math]::Abs($c.B - $bB)
        if ($d -gt $tol) { $cols[$i]++; if ($y + $j -lt $rowMin) { $rowMin = $y + $j }; if ($y + $j -gt $rowMax) { $rowMax = $y + $j } }
    }
}
$runs = @(); $start = -1; $blank = 0
for ($i = 0; $i -lt $w; $i++) {
    if ($cols[$i] -gt 0) { if ($start -lt 0) { $start = $i }; $blank = 0; $last = $i }
    elseif ($start -ge 0) { $blank++; if ($blank -gt $gap) { $runs += "$($x+$start)-$($x+$last)"; $start = -1 } }
}
if ($start -ge 0) { $runs += "$($x+$start)-$($x+$last)" }
"rows $rowMin-$rowMax"
$runs -join " "
$img.Dispose()
