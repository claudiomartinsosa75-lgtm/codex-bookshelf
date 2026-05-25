param(
  [switch]$Demo,
  [switch]$NoDemo,
  [int]$Port = 8765
)

$ErrorActionPreference = "Stop"

$pluginRoot = Split-Path -Parent $PSScriptRoot
$repoRoot = Split-Path -Parent (Split-Path -Parent $pluginRoot)
$bridge = Join-Path $repoRoot "tools\bookshelf_bridge.py"
$firstStart = Join-Path $repoRoot "tools\first_start.py"
$config = Join-Path $repoRoot "codex-bookshelf.config.json"
$logs = Join-Path $repoRoot "logs"
$log = Join-Path $logs "bookshelf-plugin-launch.log"

if (-not (Test-Path -LiteralPath $bridge)) {
  throw "Could not find Codex Bookshelf repo root from plugin script."
}

function Resolve-Python {
  $commands = @("python", "python3", "py")
  foreach ($command in $commands) {
    $resolved = Get-Command $command -ErrorAction SilentlyContinue
    if ($resolved) {
      return $resolved.Source
    }
  }
  throw "Python was not found on PATH. Install Python 3.11+ or run: python tools\bookshelf_bridge.py --build --open"
}

$python = Resolve-Python
New-Item -ItemType Directory -Path $logs -Force | Out-Null

if (-not (Test-Path -LiteralPath $config) -and (Test-Path -LiteralPath $firstStart)) {
  & $python $firstStart --yes | Out-Null
}

$arguments = @("`"$bridge`"", "--build", "--open", "--port", "$Port")
if ($Demo -and -not $NoDemo) {
  $arguments += "--demo"
}
$argumentLine = $arguments -join " "

"$(Get-Date -Format o) launching: $python $argumentLine" | Add-Content -LiteralPath $log

Push-Location $repoRoot
try {
  $launchPs1 = Join-Path $logs "launch-bookshelf-$Port.ps1"
  $bridgeArgs = "--build --open --port $Port"
  if ($Demo -and -not $NoDemo) {
    $bridgeArgs += " --demo"
  }
  $psContent = @(
    '$ErrorActionPreference = "Stop"',
    "Set-Location -LiteralPath '$($repoRoot.Replace("'", "''"))'",
    "& '$($python.Replace("'", "''"))' '$($bridge.Replace("'", "''"))' $bridgeArgs"
  )
  Set-Content -LiteralPath $launchPs1 -Value $psContent -Encoding ASCII
  $cmdLine = "start `"`" /min powershell.exe -NoProfile -ExecutionPolicy Bypass -File `"$launchPs1`""
  & cmd.exe /c $cmdLine
}
finally {
  Pop-Location
}

Write-Output "Codex Bookshelf is opening from $repoRoot. If it does not appear, run: python tools\bookshelf_bridge.py --build --open"
