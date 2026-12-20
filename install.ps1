$ErrorActionPreference = "Stop"

$ScriptDir = $PSScriptRoot
$PluginName = "antigravity-gemini-chan-universe"
$TargetDir = Join-Path $env:USERPROFILE ".gemini\config\plugins\$PluginName"

New-Item -ItemType Directory -Force -Path $TargetDir | Out-Null
foreach ($sub in @("assets", "themes")) {
    $dest = Join-Path $TargetDir $sub
    if (Test-Path $dest) {
        Remove-Item -Recurse -Force $dest
    }
    Copy-Item -Recurse (Join-Path $ScriptDir $sub) $dest
}

Copy-Item -Force (Join-Path $ScriptDir "plugin.json") (Join-Path $TargetDir "plugin.json")
foreach ($doc in @("README.md", "LICENSE")) {
    $src = Join-Path $ScriptDir $doc
    if (Test-Path $src) {
        Copy-Item -Force $src (Join-Path $TargetDir $doc)
    }
}

Write-Host "Installed $PluginName to $TargetDir"
Write-Host "Next steps in Antigravity:"
Write-Host "  1. Open Customizations / Plugins -> Gemini-Chan Universe -> Themes."
Write-Host "  2. Click Apply on any of the 5 presets."
Write-Host "  3. Open New chat or a conversation to preview Home, Chat, and chatColumn wallpapers."
Write-Host "  4. Switch presets or revert to Default anytime under Settings > Appearance > Preset."
Write-Host "  5. If the UI cache has not surfaced the plugin yet, refresh or restart Antigravity."
