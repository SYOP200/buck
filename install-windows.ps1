$ErrorActionPreference = "Stop"

if ($env:BUCK_ACCEPT_TERMS -ne "yes") {
    Write-Host "Terms of Use: https://github.com/SYOP200/buck/blob/main/TERMS.md"
    Write-Host "You must not use buck for illegal activities."
    Write-Host "SYOP200 and contributors are not responsible for damages or misuse."
    $Answer = Read-Host 'Type "I AGREE" to continue'
    if ($Answer -ne "I AGREE") { throw "Installation cancelled. Review the terms and rerun." }
}

$Prefix = if ($env:BUCK_PREFIX) { $env:BUCK_PREFIX } else { Join-Path $env:LOCALAPPDATA "buck" }
New-Item -ItemType Directory -Force -Path $Prefix | Out-Null

Write-Host "buck-tui"
$Repo = if ($env:BUCK_REPO) { $env:BUCK_REPO } else { "SYOP200/buck" }
$Arch = if ([Runtime.InteropServices.RuntimeInformation]::OSArchitecture -eq "Arm64") { "arm64" } else { "x86_64" }
$Asset = "buck-tui-windows-$Arch.exe"
$Url = "https://github.com/$Repo/releases/latest/download/$Asset"
$Target = Join-Path $Prefix "bck.exe"

try {
    Invoke-WebRequest -UseBasicParsing -Uri $Url -OutFile $Target
} catch {
    if (-not (Get-Command python -ErrorAction SilentlyContinue)) {
        throw "No release asset was available and Python was not found."
    }
    python -m pip install --user --upgrade buck-tui
    $Target = Join-Path ([Environment]::GetFolderPath("ApplicationData")) "Python\Scripts\bck.exe"
}

Write-Host "buck-tui installed."
Write-Host "Run: bck"
