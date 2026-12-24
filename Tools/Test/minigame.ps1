# one minigame by itself with other project settings, recorded at 2 fps: minigame.ps1 -Tag s1 -Map /Game/... -Secs 90 -Set "Sewer:PlaySeconds=60,Sewer:Slimes=5"
param($Tag,$Map,$Secs=90,$Set="",$Extra="-DoborokuAutoPlayHumans=1",$RX=1280,$RY=720)
$r="C:\Users\kinosita\Documents\Unreal Projects\doboroku_dev"; $o="$r\Saved\ChatRoles\minigame4\shots\$Tag"; New-Item -ItemType Directory -Force $o | Out-Null
$ini=""; if($Set){ $ini="-ini:Game:"+(($Set -split "," | % { $a,$b=$_ -split ":",2; "[/Script/doboroku_dev.Doboroku$($a)Settings]:$b" }) -join ",") }
$p=Start-Process "C:\Program Files\Epic Games\UE_5.8\Engine\Binaries\Win64\UnrealEditor.exe" -PassThru -ArgumentList "`"$r\doboroku_dev.uproject`" $Map -game -windowed -ResX=$RX -ResY=$RY -ForceRes -nosplash -nosound -DoborokuAssumeFocus -DisableAllScreenMessages -DoborokuAutoPlay=1 $ini $Extra -abslog=`"$o\run.log`""
do { Start-Sleep -Milliseconds 400; $p.Refresh() } until ($p.MainWindowHandle -ne 0 -or $p.HasExited); Start-Sleep 4
$ff=(Get-ChildItem "$env:LOCALAPPDATA\Microsoft\WinGet\Packages\Gyan.FFmpeg*\ffmpeg*\bin\ffmpeg.exe").FullName
& $ff -y -hide_banner -loglevel error -f lavfi -i "gfxcapture=hwnd=$($p.MainWindowHandle.ToInt64()):capture_cursor=0:max_framerate=10,hwdownload,format=bgra,fps=2" -t $Secs -c:v libx264 -preset veryfast -crf 24 -pix_fmt yuv420p "$o\rec.mkv"
if(-not $p.HasExited){ Stop-Process -Id $p.Id -Force }
"$Tag done"
