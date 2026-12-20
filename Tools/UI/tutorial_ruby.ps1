# Adds furigana to Docs/説明UI/説明文UI.png (the game start explanation, T_TutorialPanel) and writes a 2x PNG.
# Rule: every word with a kanji taught in grade 4+ (or not taught in elementary school) gets a reading over the
# whole word. Stylised lines are shrunk to make room above; plain text is erased and redrawn.
# usage: powershell -ExecutionPolicy Bypass -File tutorial_ruby.ps1 <src.png> <dst.png>
param([string]$src, [string]$dst)
$ErrorActionPreference = "Stop"
Add-Type -AssemblyName System.Drawing
Add-Type -Path (Join-Path $PSScriptRoot "TutorialRuby.cs") -ReferencedAssemblies System.Drawing

$t = New-Object TutorialRuby $src
function C($r, $g, $b) { [System.Drawing.Color]::FromArgb(255, $r, $g, $b) }
$none = C 0 0 0
$navy = C 20 38 130
$ink = C 20 20 22
$red = C 228 22 30
$hdrOutline = C 18 28 70
$wood = C 70 35 12

# ---- subtitle banner: サイコロを振って、みんなで安全で便利な街をつくろう!
$t.Shrink(300, 232, 1234, 278, 0.74, "bottom", 278)
$cx = (300 + 1234) / 2.0
foreach ($r in @(@(515, "ふ"), @(924.5, "べんり"), @(1019, "まち"))) {
    $t.Ruby($cx + ($r[0] - $cx) * 0.74, 243, $r[1], 12, $navy, $none, 0)
}

# ---- card headers
# 1: サイコロを振って / マスを進もう!  (ruby on line 1)
$t.Shrink(190, 305, 478, 352, 0.82, "bottom", 352)
$cx = (190 + 478) / 2.0
$t.Ruby($cx + (385 - $cx) * 0.82, 313, "ふ", 13, (C 255 255 255), $hdrOutline, 1.6)
# 2: 止まったマスの / イベントに挑戦!  (ruby on line 2)
$t.Shrink(657, 305, 946, 352, 0.82, "top", 303)
$t.Shrink(657, 352, 946, 400, 0.82, "bottom", 401)
$cx = (657 + 946) / 2.0
$t.Ruby($cx + (880 - $cx) * 0.82, 360, "ちょうせん", 13, (C 255 255 255), $hdrOutline, 1.6)
# 3: まちづくりポイントを / 集めて勝利を目指そう!  (ruby on line 2)
$t.Shrink(1118, 305, 1464, 352, 0.82, "top", 303)
$t.Shrink(1118, 352, 1464, 400, 0.82, "bottom", 401)
$cx = (1118 + 1464) / 2.0
$t.Ruby($cx + (1252 - $cx) * 0.82, 360, "しょうり", 13, (C 255 255 255), $hdrOutline, 1.6)

# ---- tiles: shrink icon, lift the label pill, add pill ruby, redraw the caption with ruby
$cols = @(@(552, 680), @(699, 830), @(848, 979))
$rows = @(
    @{ icon0 = 417; icon1 = 478; pill0 = 478; pill1 = 504; bottom = 534 },
    @{ icon0 = 552; icon1 = 612; pill0 = 612; pill1 = 640; bottom = 668 })
$pillRuby = @{ "0,0" = "けんせつ"; "0,1" = "ぼうさい"; "1,0" = "しきん"; "1,2" = "さいがい" }
$captions = @{
    "0,0" = @("[街:まち]をつくる", $ink); "0,1" = @("[街:まち]を守る", $ink); "0,2" = @("[知識:ちしき]で[挑戦:ちょうせん]", $navy)
    "1,0" = @("コインを[獲得:かくとく]", $ink); "1,1" = @("みんなで[対戦:たいせん]", $ink); "1,2" = @("[街:まち]に[試練:しれん]が発生", $ink) }
$lift = 5
for ($ri = 0; $ri -lt 2; $ri++) {
    $row = $rows[$ri]
    for ($ci = 0; $ci -lt 3; $ci++) {
        $x0 = $cols[$ci][0]; $x1 = $cols[$ci][1]; $cx = ($x0 + $x1) / 2.0
        $t.Shrink($x0, $row.icon0, $x1, $row.icon1, 0.72, "top", $row.icon0 + 2)
        $t.MoveBand($x0, $row.pill0, $x1, $row.pill1, -$lift)
        $t.Erase($x0, $row.pill1 - $lift, $x1, $row.bottom)
        $key = "$ri,$ci"
        if ($pillRuby.ContainsKey($key)) { $t.Ruby($cx, $row.pill0 - $lift - 1, $pillRuby[$key], 11, $ink, $none, 0) }
        $cap = $captions[$key]
        $t.Line($cx, $row.pill1 - $lift + 12, $cap[0], 17, 9.5, 1.8, $cap[1], $cap[1], 0.25)
    }
}

# ---- body box 2 (応) and box 3
$t.Erase(552, 690, 982, 798)
$t.Line(767, 718, "止まったマスに[応:おう]じて、", 21, 11, 1, $navy, $navy, 0.25)
$t.Line(767, 758, "さまざまなイベントが発生します。", 21, 11, 1, $navy, $navy, 0.25)
$t.Erase(1022, 682, 1466, 799)
$y = 698
$lines = @(
    @("[建設:けんせつ]や[防災:ぼうさい]、クイズやミニゲームで", $navy),
    @("まちづくりポイントやこうじコインを[獲得:かくとく]！", $navy),
    @("ゲーム[終了:しゅうりょう]時に、まちづくりポイントが", $red),
    @("[最:もっと]も高いプレイヤーの[勝利:しょうり]です！", $red))
foreach ($l in $lines) { $t.Line(1244, $y, $l[0], 18, 9, 1, $l[1], $l[1], 0.25); $y += 28 }

# ---- footer: 目指せ! みんなでつくる 安全で便利な未来のまち!
$t.Ruby(871.5, 849, "べんり", 14, (C 255 255 255), $wood, 1.6)
$t.Ruby(1025.5, 849, "みらい", 14, (C 255 255 255), $wood, 1.6)

$t.Save($dst)
"saved $dst"
