param(
  [string]$CodexHome = "$env:USERPROFILE\.codex",
  [string]$MarketplaceName = "codex-bookshelf-local"
)

$ErrorActionPreference = "Stop"

$repoRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$pluginSource = Join-Path $repoRoot "plugins\codex-bookshelf"
$marketplaceRoot = Join-Path $CodexHome "plugins\codex-bookshelf-marketplace"
$pluginsRoot = Join-Path $marketplaceRoot "plugins"
$pluginTarget = Join-Path $pluginsRoot "codex-bookshelf"
$agentsMarketplace = Join-Path $marketplaceRoot ".agents\plugins\marketplace.json"
$marketplaceJson = Join-Path $marketplaceRoot "marketplace.json"
$configPath = Join-Path $CodexHome "config.toml"

if (-not (Test-Path -LiteralPath (Join-Path $pluginSource ".codex-plugin\plugin.json"))) {
  throw "Run this installer from the Codex Bookshelf repository root."
}

New-Item -ItemType Directory -Path $pluginsRoot -Force | Out-Null
New-Item -ItemType Directory -Path (Split-Path -Parent $agentsMarketplace) -Force | Out-Null

if (Test-Path -LiteralPath $pluginTarget) {
  $stamp = Get-Date -Format "yyyyMMdd-HHmmss"
  Copy-Item -LiteralPath $pluginTarget -Destination "$pluginTarget.bak-$stamp" -Recurse -Force
}

robocopy $pluginSource $pluginTarget /MIR /NFL /NDL /NJH /NJS /NP | Out-Null
if ($LASTEXITCODE -ge 8) {
  throw "robocopy failed with exit code $LASTEXITCODE"
}

$bookshelfPlugin = [ordered]@{
  name = "codex-bookshelf"
  source = [ordered]@{
    source = "local"
    path = "./plugins/codex-bookshelf"
  }
  policy = [ordered]@{
    installation = "AVAILABLE"
    authentication = "ON_INSTALL"
  }
  category = "Productivity"
}

$marketplace = [ordered]@{
  name = $MarketplaceName
  interface = [ordered]@{
    displayName = "Codex Bookshelf"
  }
  plugins = @($bookshelfPlugin)
}

$marketplace | ConvertTo-Json -Depth 8 | Set-Content -LiteralPath $marketplaceJson -Encoding UTF8
$marketplace | ConvertTo-Json -Depth 8 | Set-Content -LiteralPath $agentsMarketplace -Encoding UTF8

New-Item -ItemType Directory -Path $CodexHome -Force | Out-Null
if (-not (Test-Path -LiteralPath $configPath)) {
  New-Item -ItemType File -Path $configPath -Force | Out-Null
}

$config = Get-Content -LiteralPath $configPath -Raw
$source = "\\?\$marketplaceRoot"
$now = (Get-Date).ToUniversalTime().ToString("yyyy-MM-ddTHH:mm:ssZ")

if ($config -notmatch "(?m)^\[marketplaces\.$([regex]::Escape($MarketplaceName))\]") {
  $config = $config.TrimEnd() + @"

[marketplaces.$MarketplaceName]
last_updated = "$now"
source_type = "local"
source = '$source'

[plugins."codex-bookshelf@$MarketplaceName"]
enabled = true

"@
}
else {
  $config = $config -replace "(?s)(\[marketplaces\.$([regex]::Escape($MarketplaceName))\]\s*last_updated\s*=\s*)`"[^`"]+`"", "`$1`"$now`""
  $config = $config -replace "(?s)(\[marketplaces\.$([regex]::Escape($MarketplaceName))\].*?source\s*=\s*)'[^']+'", "`$1'$source'"
  if ($config -notmatch "\[plugins\.`"codex-bookshelf@$([regex]::Escape($MarketplaceName))`"\]") {
    $config = $config.TrimEnd() + @"

[plugins."codex-bookshelf@$MarketplaceName"]
enabled = true

"@
  }
}

Set-Content -LiteralPath $configPath -Value $config -Encoding UTF8

Write-Output "Codex Bookshelf installed into Codex local marketplace."
Write-Output "Marketplace: $MarketplaceName"
Write-Output "Path: $marketplaceRoot"
Write-Output "Restart Codex Desktop, then check Complementos > Codex Bookshelf."
