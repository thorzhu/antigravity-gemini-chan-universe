param(
    [switch]$Uninstall,
    [string]$Ref = $(if ($env:GEMINI_THEME_REF) { $env:GEMINI_THEME_REF } else { "main" })
)

$ErrorActionPreference = "Stop"

$RepoSlug = "thorzhu/antigravity-gemini-chan-universe"
$PluginName = "antigravity-gemini-chan-universe"
$UserHome = if ($env:USERPROFILE) { $env:USERPROFILE } else { [Environment]::GetFolderPath("UserProfile") }
$TargetDir = Join-Path $UserHome ".gemini\config\plugins\$PluginName"

if ($Uninstall) {
    if (Test-Path $TargetDir) {
        Remove-Item -Recurse -Force $TargetDir
        Write-Host "Uninstalled $PluginName ($TargetDir removed)."
    } else {
        Write-Host "$PluginName is not installed at $TargetDir."
    }
    Write-Host "If this theme is currently active, switch back to Default under Settings > Appearance > Preset."
    return
}

function Test-ValidPluginSource {
    param([string]$Dir)
    if ([string]::IsNullOrWhiteSpace($Dir)) { return $false }
    return (
        (Test-Path (Join-Path $Dir "plugin.json") -PathType Leaf) -and
        (Test-Path (Join-Path $Dir "assets") -PathType Container) -and
        (Test-Path (Join-Path $Dir "themes") -PathType Container)
    )
}

$ScriptDir = $PSScriptRoot
$TmpDir = $null

try {
    $SrcDir = $null
    if (Test-ValidPluginSource $ScriptDir) {
        $SrcDir = $ScriptDir
        Write-Host "Local repository detected. Installing to $TargetDir ..."
    } else {
        [Net.ServicePointManager]::SecurityProtocol = [Net.ServicePointManager]::SecurityProtocol -bor [Net.SecurityProtocolType]::Tls12
        $TmpDir = Join-Path ([IO.Path]::GetTempPath()) ("antigravity-gemini-chan-" + [guid]::NewGuid().ToString("N"))
        $ZipPath = Join-Path $TmpDir "theme.zip"
        $ExtractDir = Join-Path $TmpDir "extract"
        New-Item -ItemType Directory -Force -Path $ExtractDir | Out-Null

        $ZipUrl = "https://github.com/$RepoSlug/archive/$Ref.zip"
        Write-Host "Downloading $RepoSlug ($Ref) from GitHub ..."

        $Downloaded = $false
        for ($attempt = 1; $attempt -le 3; $attempt++) {
            try {
                Invoke-WebRequest -Uri $ZipUrl -OutFile $ZipPath -UseBasicParsing
                $Downloaded = $true
                break
            } catch {
                if ($attempt -eq 3) { throw }
                Start-Sleep -Seconds 2
            }
        }
        if (-not $Downloaded) {
            throw "Download failed. Check your network or download the ZIP from GitHub manually."
        }

        Expand-Archive -Path $ZipPath -DestinationPath $ExtractDir -Force
        $FirstDir = Get-ChildItem -Path $ExtractDir -Directory | Select-Object -First 1
        if ($null -eq $FirstDir -or -not (Test-ValidPluginSource $FirstDir.FullName)) {
            throw "Downloaded archive is incomplete (missing plugin.json, assets/, or themes/). Aborted without modifying existing install."
        }
        $SrcDir = $FirstDir.FullName
    }

    $OldVersion = $null
    $OldManifest = Join-Path $TargetDir "plugin.json"
    if (Test-Path $OldManifest -PathType Leaf) {
        try {
            $OldVersion = (Get-Content -Raw -Path $OldManifest | ConvertFrom-Json).version
        } catch {
            $OldVersion = $null
        }
    }
    $NewVersion = $null
    try {
        $NewVersion = (Get-Content -Raw -Path (Join-Path $SrcDir "plugin.json") | ConvertFrom-Json).version
    } catch {
        $NewVersion = $null
    }

    New-Item -ItemType Directory -Force -Path $TargetDir | Out-Null
    $DestAssets = Join-Path $TargetDir "assets"
    if (Test-Path $DestAssets) {
        Remove-Item -Recurse -Force $DestAssets
    }
    New-Item -ItemType Directory -Force -Path $DestAssets | Out-Null
    Get-ChildItem -Path (Join-Path $SrcDir "assets") -File |
        Where-Object { $_.Extension -eq ".svg" -or $_.Extension -eq ".webp" } |
        ForEach-Object { Copy-Item -Force $_.FullName (Join-Path $DestAssets $_.Name) }

    $DestThemes = Join-Path $TargetDir "themes"
    if (Test-Path $DestThemes) {
        Remove-Item -Recurse -Force $DestThemes
    }
    Copy-Item -Recurse (Join-Path $SrcDir "themes") $DestThemes

    Copy-Item -Force (Join-Path $SrcDir "plugin.json") (Join-Path $TargetDir "plugin.json")
    foreach ($doc in @("README.md", "LICENSE", "ASSETS-LICENSE.md")) {
        $src = Join-Path $SrcDir $doc
        if (Test-Path $src) {
            Copy-Item -Force $src (Join-Path $TargetDir $doc)
        }
    }

    Write-Host ""
    if ($OldVersion -and $NewVersion) {
        Write-Host "Updated $PluginName from v$OldVersion to v$NewVersion at $TargetDir"
    } elseif ($NewVersion) {
        Write-Host "Installed $PluginName v$NewVersion to $TargetDir"
    } else {
        Write-Host "Installed $PluginName to $TargetDir"
    }
    Write-Host "Next steps in Antigravity:"
    Write-Host "  1. Open Customizations / Plugins -> Gemini-Chan Universe -> Themes."
    Write-Host "  2. Click Apply on any of the 20 dynamic presets. Pick Coastal Glass Conservatory with Color mode = System for automatic Light/Dark switching."
    Write-Host "  3. Open New chat to preview the Home wallpaper. Switch or revert to Default under Settings > Appearance > Preset."
    Write-Host "Tip: Refresh or restart Antigravity if the plugin does not appear immediately."
} finally {
    if ($TmpDir -and (Test-Path $TmpDir)) {
        Remove-Item -Recurse -Force $TmpDir
    }
}
