# Package doboroku_dev for Windows (exe). ASCII only (PowerShell 5.1 reads BOM-less files as ANSI).
# Usage: powershell -ExecutionPolicy Bypass -File Tools\Package\package_game.ps1 [-Config Shipping|Development]
# Output: <project>\Packaged\Windows\doboroku_dev.exe   Log: <project>\Saved\Package\package_log.txt
# The running editor can stay open: -nocompileeditor skips the editor build and the cook runs as its own process.
# It cooks the saved .uasset files, so save the editor's work first.
# -SkipCook: reuse Saved/Cooked (the cook "fails" when the editor is open only because the MCP plugin cannot bind port 8000;
#            the cook itself finishes - check for "LogCook: Display: Done!" in the log, then re-run with -SkipCook).
# -OutDir <absolute path>: archive there instead of <project>\<OutName>
param([string]$Config = "Shipping", [switch]$SkipCook, [string]$OutName = "Packaged", [string]$OutDir = "")

$proj   = (Resolve-Path "$PSScriptRoot\..\..").Path
$upj    = Join-Path $proj "doboroku_dev.uproject"
$uat    = "C:\Program Files\Epic Games\UE_5.8\Engine\Build\BatchFiles\RunUAT.bat"
$outDir = if ($OutDir) { $OutDir } else { Join-Path $proj $OutName }
$logDir = Join-Path $proj "Saved\Package"
New-Item -ItemType Directory -Force $logDir | Out-Null
$log = Join-Path $logDir "package_log.txt"

# Only the 6 game maps (the asset packs' demo maps are not cooked).
$maps = @(
  "/Game/Maps/Doboroku_Main",
  "/Game/Maps/L_Result",
  "/Game/Prototype/RaceSwap/Lvl_RaceSwap",
  "/Game/MiniGames/PipeCleaner/Next/Lvl_PipeCleaner_Next",
  "/Game/MiniGames/BridgeInspection/Next/Lvl_BridgeInspection_Next",
  "/Game/Prototype/TunnelDig/Lvl_TunnelDig"
) -join "+"

$uatArgs = @(
  "BuildCookRun", "-project=$upj", "-noP4", "-platform=Win64", "-clientconfig=$Config",
  "-build", $(if ($SkipCook) { "-skipcook" } else { "-cook" }), "-map=$maps", "-stage", "-pak", "-iostore", "-prereqs",
  "-archive", "-archivedirectory=$outDir", "-nocompileeditor", "-unattended", "-utf8output"
)
"START $(Get-Date -Format s) config=$Config skipcook=$SkipCook" | Out-File $log -Encoding utf8
& $uat @uatArgs 2>&1 | Out-File $log -Append -Encoding utf8
$code = $LASTEXITCODE
"EXIT $code $(Get-Date -Format s)" | Out-File $log -Append -Encoding utf8
# Cook "failed" only because the open editor holds MCP port 8000: the cook finished, so stage/pak/archive now.
if ($code -eq 25 -and -not $SkipCook) {
  $done = Select-String -Path $log -Pattern "LogCook: Display: Done!" -Quiet
  $errs = @(Select-String -Path $log -Pattern "Failure - (\d+) error" | ForEach-Object { [int]$_.Matches[0].Groups[1].Value })
  if ($done -and $errs.Count -gt 0 -and $errs[-1] -eq 1 -and (Select-String -Path $log -Pattern "HttpListener unable to bind" -Quiet)) {
    "RETRY with -skipcook (only error was the MCP port bind)" | Out-File $log -Append -Encoding utf8
    $uatArgs = $uatArgs | ForEach-Object { if ($_ -eq "-cook") { "-skipcook" } else { $_ } }
    & $uat @uatArgs 2>&1 | Out-File $log -Append -Encoding utf8
    $code = $LASTEXITCODE
    "EXIT $code $(Get-Date -Format s)" | Out-File $log -Append -Encoding utf8
  }
}
# UE 5.8 no longer stages a prerequisites installer: ship the VC++ runtime installer next to the exe.
if ($code -eq 0) {
  $redist = Join-Path $outDir "Windows\Redist"
  New-Item -ItemType Directory -Force $redist | Out-Null
  Copy-Item "C:\Program Files\Epic Games\UE_5.8\Engine\Extras\Redist\en-us\vc_redist.x64.exe" $redist -Force
}
exit $code
