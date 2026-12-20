# PV 撮影用: UnrealEditor のウィンドウ一覧 / PIE ウィンドウを最前面へ (2026-09-29)
#   powershell -File win.ps1            -> 一覧 (hwnd, title, window rect, client rect)
#   powershell -File win.ps1 -Front     -> PIE ウィンドウ (タイトルに NetMode を含む) を最前面に
#   powershell -File win.ps1 -Front -Full   -> さらに、タイトルバー (Slate が描く 35 px) を画面の上に出して
#                                            ゲーム画面を 1920x1080 ちょうどにする
param([switch]$Front, [switch]$Full, [int]$Bar = 35, [string]$Match = "NetMode")   # PS 5.1 reads this file as ANSI, so match ASCII only
Add-Type @"
using System; using System.Text; using System.Runtime.InteropServices;
public class W {
  public delegate bool EnumProc(IntPtr h, IntPtr p);
  [DllImport("user32.dll")] public static extern bool EnumWindows(EnumProc f, IntPtr p);
  [DllImport("user32.dll")] public static extern int GetWindowText(IntPtr h, StringBuilder s, int n);
  [DllImport("user32.dll")] public static extern uint GetWindowThreadProcessId(IntPtr h, out uint pid);
  [DllImport("user32.dll")] public static extern bool IsWindowVisible(IntPtr h);
  [StructLayout(LayoutKind.Sequential)] public struct RECT { public int L, T, R, B; }
  [StructLayout(LayoutKind.Sequential)] public struct POINT { public int X, Y; }
  [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out RECT r);
  [DllImport("user32.dll")] public static extern bool GetClientRect(IntPtr h, out RECT r);
  [DllImport("user32.dll")] public static extern bool ClientToScreen(IntPtr h, ref POINT p);
  [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
  [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h, int c);
  [DllImport("user32.dll")] public static extern bool SetWindowPos(IntPtr h, IntPtr a, int x, int y, int cx, int cy, uint f);
  [DllImport("user32.dll")] public static extern void keybd_event(byte k, byte s, uint f, UIntPtr e);
}
"@
$ids = (Get-Process UnrealEditor).Id
$list = New-Object System.Collections.ArrayList
[W]::EnumWindows({ param($h, $p)
  $pid2 = 0; [void][W]::GetWindowThreadProcessId($h, [ref]$pid2)
  if ($ids -contains $pid2 -and [W]::IsWindowVisible($h)) {
    $sb = New-Object System.Text.StringBuilder 256; [void][W]::GetWindowText($h, $sb, 256)
    if ($sb.Length -gt 0) { [void]$list.Add(@{h = $h; t = $sb.ToString() }) }
  }
  return $true }, [IntPtr]::Zero) | Out-Null
foreach ($e in $list) {
  $r = New-Object W+RECT; [void][W]::GetWindowRect($e.h, [ref]$r)
  $c = New-Object W+RECT; [void][W]::GetClientRect($e.h, [ref]$c)
  $pt = New-Object W+POINT; [void][W]::ClientToScreen($e.h, [ref]$pt)
  "{0} | {1} | win={2},{3},{4},{5} | client@{6},{7} {8}x{9}" -f $e.h, $e.t, $r.L, $r.T, $r.R, $r.B, $pt.X, $pt.Y, $c.R, $c.B
  if ($Front -and $e.t -match $Match) {
    [W]::keybd_event(0x12, 0, 0, [UIntPtr]::Zero); [W]::keybd_event(0x12, 0, 2, [UIntPtr]::Zero)   # Alt tap: allows SetForegroundWindow
    [void][W]::ShowWindow($e.h, 9)
    if ($Full) { [void][W]::SetWindowPos($e.h, [IntPtr](-1), 0, -$Bar, 1920, 1080 + $Bar, 0x0040) }   # TOPMOST, move+size
    else { [void][W]::SetWindowPos($e.h, [IntPtr](-1), 0, 0, 0, 0, 0x0003) }   # HWND_TOPMOST, keep pos/size
    [void][W]::SetForegroundWindow($e.h)
    "FRONT $($e.t)"
  }
}
