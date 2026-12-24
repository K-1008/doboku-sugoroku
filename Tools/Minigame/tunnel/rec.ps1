# plays the prototype in its own window and records only that window as a smooth film: rec.ps1 -Tag v4 -Secs 72 -Extra "-TunnelKeys=2"
param([string]$Tag="v",[int]$Secs=72,[string]$Extra="-TunnelKeys=2 -TunnelCPU=1",[int]$RX=1600,[int]$RY=900,[int]$W=1280)
$r="C:\Users\kinosita\Documents\Unreal Projects\doboroku_dev"; $o="$r\Saved\ChatRoles\minigame4\shots\$Tag"; New-Item -ItemType Directory -Force $o | Out-Null
$a="`"$r\doboroku_dev.uproject`" /Game/Prototype/TunnelDig/Lvl_TunnelDig -game -windowed -ResX=$RX -ResY=$RY -ForceRes -nosplash -nosound -DoborokuAssumeFocus -DisableAllScreenMessages $Extra -abslog=`"$o\run.log`""
$p=Start-Process "C:\Program Files\Epic Games\UE_5.8\Engine\Binaries\Win64\UnrealEditor.exe" -ArgumentList $a -PassThru
$n=0; do { Start-Sleep -Milliseconds 400; $p.Refresh(); $n++ } until ($p.MainWindowHandle -ne 0 -or $n -gt 60); Start-Sleep 5
$ff=(Get-ChildItem "$env:LOCALAPPDATA\Microsoft\WinGet\Packages\Gyan.FFmpeg*\ffmpeg*\bin\ffmpeg.exe").FullName
& $ff -y -hide_banner -loglevel error -f lavfi -i "gfxcapture=hwnd=$($p.MainWindowHandle.ToInt64()):capture_cursor=0:max_framerate=60,hwdownload,format=bgra,fps=30" -t $Secs -vf "scale=${W}:-2" -c:v libx264 -preset veryfast -crf 20 -pix_fmt yuv420p "$o\rec.mp4"
Stop-Process -Id $p.Id -Force -EA SilentlyContinue
Select-String -Path "$o\run.log" -Pattern "TunnelDig (speed|result:|sim)|Error: |Fatal|Accessed None" | Select-Object -First 14 | % { $_.Line.Substring(30,[Math]::Min(190,$_.Line.Length-30)) }
