$ErrorActionPreference = "Stop"
$Prefix = if ($env:BUCK_PREFIX) { $env:BUCK_PREFIX } else { Join-Path $env:LOCALAPPDATA "buck" }
Remove-Item -Force -ErrorAction SilentlyContinue (Join-Path $Prefix "bck.exe")
Write-Host "buck-tui launcher removed."
Write-Host "Session/configuration data was not removed."
