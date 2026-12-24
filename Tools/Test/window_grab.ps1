# Grabs one process's window every -Every seconds (PrintWindow: works while it is behind other windows). 2026-12-23
param([int]$GamePid,[string]$Out,[double]$Every=0.7,[int]$Secs=55,[int]$Width=800)
Add-Type -AssemblyName System.Drawing
Add-Type @"
using System;using System.Runtime.InteropServices;
public class WG{[DllImport("user32.dll")]public static extern bool PrintWindow(IntPtr h,IntPtr dc,uint f);
[DllImport("user32.dll")]public static extern bool GetClientRect(IntPtr h,out R r);public struct R{public int l,t,r,b;}}
"@
New-Item -ItemType Directory -Force $Out | Out-Null
$t0=Get-Date; $n=0
while(((Get-Date)-$t0).TotalSeconds -lt $Secs){
  $p=Get-Process -Id $GamePid -ErrorAction SilentlyContinue; if(-not $p){"ended";break}
  $h=$p.MainWindowHandle
  if($h -ne 0){$r=New-Object WG+R; [void][WG]::GetClientRect($h,[ref]$r)
    if($r.r -gt 100){$b=New-Object Drawing.Bitmap $r.r,$r.b; $g=[Drawing.Graphics]::FromImage($b); $dc=$g.GetHdc(); [void][WG]::PrintWindow($h,$dc,3); $g.ReleaseHdc($dc)
      $s=New-Object Drawing.Bitmap $b,$Width,([int]($Width*$r.b/$r.r)); $s.Save(("{0}\g_{1:HHmmss_f}.jpg" -f $Out,(Get-Date)),[Drawing.Imaging.ImageFormat]::Jpeg); $g.Dispose();$b.Dispose();$s.Dispose();$n++}}
  Start-Sleep -Milliseconds ([int]($Every*1000))}
"$n shots"
