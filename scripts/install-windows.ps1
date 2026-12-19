$ErrorActionPreference = "Stop"

if ($env:BUCK_ACCEPT_TERMS -ne "yes") {
    Write-Host "Terms of Use: https://github.com/SYOP200/buck/blob/main/TERMS.md"
    Write-Host "You must not use buck for illegal activities."
    Write-Host "SYOP200 and contributors are not responsible for damages or misuse."
    Add-Type -AssemblyName PresentationFramework
    [xml]$Xaml = @"
<Window xmlns="http://schemas.microsoft.com/winfx/2006/xaml/presentation"
        xmlns:x="http://schemas.microsoft.com/winfx/2006/xaml"
        Title="buck Terms of Use" SizeToContent="WidthAndHeight" WindowStartupLocation="CenterScreen">
  <StackPanel Margin="20" Width="480">
    <TextBlock FontSize="18" FontWeight="Bold" Margin="0,0,0,10">buck Terms of Use</TextBlock>
    <TextBlock TextWrapping="Wrap">By installing buck-tui you agree not to use it for illegal activities. SYOP200 is not responsible for damages or misuse.</TextBlock>
    <CheckBox Name="Accept" Margin="0,16,0,16">I have read and accept the Terms of Use</CheckBox>
    <Button Name="Continue" IsEnabled="False" HorizontalAlignment="Right" Width="100">Continue</Button>
  </StackPanel>
</Window>
"@
    $Window = [Windows.Markup.XamlReader]::Load((New-Object System.Xml.XmlNodeReader $Xaml))
    $Accept = $Window.FindName("Accept")
    $Continue = $Window.FindName("Continue")
    $Accept.Add_Checked({ $Continue.IsEnabled = $true })
    $Accept.Add_Unchecked({ $Continue.IsEnabled = $false })
    $Continue.Add_Click({ $Window.DialogResult = $true; $Window.Close() })
    if ($Window.ShowDialog() -ne $true -or -not $Accept.IsChecked) { throw "Installation cancelled. Review the terms and rerun." }
}

$Prefix = if ($env:BUCK_PREFIX) { $env:BUCK_PREFIX } else { Join-Path $env:LOCALAPPDATA "buck" }
New-Item -ItemType Directory -Force -Path $Prefix | Out-Null

$DefaultModel = if ($env:BUCK_DEFAULT_MODEL) { $env:BUCK_DEFAULT_MODEL } else { "qwen3:8b" }
if (Get-Command ollama -ErrorAction SilentlyContinue) {
    Write-Host "Preparing local model $DefaultModel..."
    ollama pull $DefaultModel
} else {
    Write-Host "Ollama was not found. buck can use a compatible local or remote model later."
}

Write-Host "buck-tui"
$Repo = if ($env:BUCK_REPO) { $env:BUCK_REPO } else { "SYOP200/buck" }
$Arch = if ([Runtime.InteropServices.RuntimeInformation]::OSArchitecture -eq "Arm64") { "arm64" } else { "x86_64" }
$Asset = "buck-tui-windows-$Arch.exe"
$Target = Join-Path $Prefix "bck.exe"

try {
    $Release = Invoke-RestMethod -Uri "https://api.github.com/repos/$Repo/releases/latest" -Headers @{ Accept = "application/vnd.github+json" }
    $Binary = $Release.assets | Where-Object { $_.name -eq $Asset } | Select-Object -First 1
    $Checksum = $Release.assets | Where-Object { $_.name -eq "$Asset.sha256" } | Select-Object -First 1
    if (-not $Binary -or -not $Checksum) { throw "Release assets unavailable." }
    Invoke-WebRequest -UseBasicParsing -Uri $Binary.browser_download_url -OutFile $Target
    $ChecksumFile = Join-Path $Prefix "$Asset.sha256"
    Invoke-WebRequest -UseBasicParsing -Uri $Checksum.browser_download_url -OutFile $ChecksumFile
    $Expected = (Get-Content $ChecksumFile -Raw).Split()[0].ToLower()
    $Actual = (Get-FileHash $Target -Algorithm SHA256).Hash.ToLower()
    if ($Actual -ne $Expected) { throw "Checksum verification failed." }
} catch {
    if (-not (Get-Command python -ErrorAction SilentlyContinue)) {
        throw "No release asset was available and Python was not found."
    }
    python -m pip install --user --upgrade buck-tui
    $Target = Join-Path ([Environment]::GetFolderPath("ApplicationData")) "Python\Scripts\bck.exe"
}

Write-Host "buck-tui installed."
Write-Host "Run: bck"
