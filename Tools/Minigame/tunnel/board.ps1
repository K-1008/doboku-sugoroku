param($Tag,$Extra,$Secs)
$r="C:\Users\kinosita\Documents\Unreal Projects\doboroku_dev"; $o="$r\Saved\ChatRoles\minigame4\shots\$Tag"; New-Item -ItemType Directory -Force $o | Out-Null
$p=Start-Process "C:\Program Files\Epic Games\UE_5.8\Engine\Binaries\Win64\UnrealEditor.exe" -ArgumentList "`"$r\doboroku_dev.uproject`" -game -windowed -ResX=1366 -ResY=768 -ForceRes -nosplash -nosound -DoborokuAssumeFocus -DisableAllScreenMessages -DoborokuAutoPlay=1 -DoborokuAutoPlayModes=seven -DoborokuFirstMinigame=3 $Extra -abslog=`"$o\run.log`"" -PassThru
do { Start-Sleep -Milliseconds 400; $p.Refresh() } until ($p.MainWindowHandle -ne 0 -or $p.HasExited); Start-Sleep 5
$ff=(Get-ChildItem "$env:LOCALAPPDATA\Microsoft\WinGet\Packages\Gyan.FFmpeg*\ffmpeg*\bin\ffmpeg.exe").FullName
$f=Start-Process $ff -ArgumentList "-y -hide_banner -loglevel error -f lavfi -i `"gfxcapture=hwnd=$($p.MainWindowHandle.ToInt64()):capture_cursor=0:max_framerate=10,hwdownload,format=bgra,fps=2`" -t $Secs -c:v libx264 -preset veryfast -crf 20 -pix_fmt yuv420p -vf scale=1280:-2 `"$o\rec.mkv`"" -PassThru -WindowStyle Hidden
$t=0; do { Start-Sleep 2; $t+=2; $p.Refresh() } until ($p.HasExited -or $t -ge $Secs)
if(-not $p.HasExited){ Stop-Process -Id $p.Id -Force }
Start-Sleep 2; if(-not $f.HasExited){ Stop-Process -Id $f.Id -Force -EA SilentlyContinue }
"$Tag ended after $t s"
