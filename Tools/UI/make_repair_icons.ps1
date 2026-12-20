# Builds the repair / inspection icons (RepairIcons.cs). Input: exported facility icons (T_Icon_*.png, 368x168)
# in $Src. Output: SourceArt/UI/RepairIcons/T_Icon_Repair_*.png, T_Icon_Inspect.png and their _Disabled versions.
param([string]$Src)
$ErrorActionPreference = "Stop"
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$out = Join-Path $here "..\..\SourceArt\UI\RepairIcons"
New-Item -ItemType Directory -Force $out | Out-Null
Add-Type -Path (Join-Path $here "RepairIcons.cs") -ReferencedAssemblies System.Drawing
$k = [RepairIcons]::FitDisabled("$Src\T_Icon_Levee.png", "$Src\T_Icon_Levee_Disabled.png")
Write-Output ("disabled map R: {0:N3} {1:N3} {2:N1}" -f $k[2,0], $k[2,1], $k[2,2])
$map = @{ "Dam" = "T_Icon_Dam"; "UrbanFlood" = "T_Icon_Levee"; "Sewage" = "T_Icon_Floodgate"; "Landslide" = "T_Icon_RetainingWall"; "Bridge" = "T_Icon_Bridge"; "Building" = "T_Icon_BuildingRetrofit" }
foreach ($n in $map.Keys) {
    $dst = Join-Path $out "T_Icon_Repair_$n.png"
    [RepairIcons]::MakeRepair("$Src\$($map[$n]).png", $dst)
    [RepairIcons]::MakeDisabled($dst, (Join-Path $out "T_Icon_Repair_${n}_Disabled.png"), $k)
}
$dst = Join-Path $out "T_Icon_Inspect.png"
[RepairIcons]::MakeInspect("$Src\T_Icon_BuildingRetrofit.png", $dst)
[RepairIcons]::MakeDisabled($dst, (Join-Path $out "T_Icon_Inspect_Disabled.png"), $k)
Get-ChildItem $out | ForEach-Object { $_.Name }
