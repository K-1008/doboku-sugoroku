# plays the prototype by itself in its own window and grabs it: run.ps1 <tag> <secs> <every> [extra switches]
param([string]$Tag="td",[int]$Secs=70,[double]$Every=1.0,[string]$Extra="-TunnelAuto",[int]$RX=1920,[int]$RY=1080,[int]$W=1280)
$root="C:\Users\kinosita\Documents\Unreal Projects\doboroku_dev"; $out="$root\Saved\ChatRoles\minigame4\shots\$Tag"
New-Item -ItemType Directory -Force $out | Out-Null; Remove-Item "$out\*.jpg" -EA SilentlyContinue
$a="`"$root\doboroku_dev.uproject`" /Game/Prototype/TunnelDig/Lvl_TunnelDig -game -windowed -ResX=$RX -ResY=$RY -ForceRes -nosound -nosplash -DoborokuAssumeFocus $Extra -abslog=`"$out\run.log`""
$p=Start-Process "C:\Program Files\Epic Games\UE_5.8\Engine\Binaries\Win64\UnrealEditor.exe" -ArgumentList $a -PassThru
& "$root\Tools\Test\window_grab.ps1" -GamePid $p.Id -Out $out -Every $Every -Secs $Secs -Width $W
Stop-Process -Id $p.Id -Force -EA SilentlyContinue
