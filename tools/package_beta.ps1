param(
  [string]$Version = "0.1.0-beta.1",
  [string]$OutputDir = "dist"
)

$ErrorActionPreference = "Stop"

$repoRoot = Split-Path -Parent $PSScriptRoot
$repoRootFull = (Resolve-Path -LiteralPath $repoRoot).Path.TrimEnd("\")
$packageName = "codex-bookshelf-$Version"
$stagingRoot = Join-Path $repoRoot $OutputDir
$stagingDir = Join-Path $stagingRoot $packageName
$zipPath = Join-Path $stagingRoot "$packageName.zip"

$excludeDirs = @(
  ".git",
  ".venv",
  "__pycache__",
  "bookshelf-output",
  "data",
  "dist",
  "exports",
  "library",
  "logs"
)

$excludeFiles = @(
  ".env",
  "codex-bookshelf.config.json",
  "*.local.json",
  "*.sqlite",
  "*.sqlite-shm",
  "*.sqlite-wal"
)

function Test-ExcludedRelativePath {
  param([string]$RelativePath, [bool]$IsDirectory)

  $parts = $RelativePath -split "[\\/]+"
  foreach ($part in $parts) {
    if ($excludeDirs -contains $part) {
      return $true
    }
  }

  if (-not $IsDirectory) {
    $name = Split-Path -Leaf $RelativePath
    foreach ($pattern in $excludeFiles) {
      if ($name -like $pattern) {
        return $true
      }
    }
  }

  return $false
}

function Get-RelativePathCompat {
  param([string]$BasePath, [string]$FullPath)

  $resolved = (Resolve-Path -LiteralPath $FullPath).Path
  if ($resolved.StartsWith($BasePath, [StringComparison]::OrdinalIgnoreCase)) {
    return $resolved.Substring($BasePath.Length).TrimStart("\", "/")
  }
  return Split-Path -Leaf $resolved
}

New-Item -ItemType Directory -Path $stagingRoot -Force | Out-Null
if (Test-Path -LiteralPath $stagingDir) {
  Remove-Item -LiteralPath $stagingDir -Recurse -Force
}
if (Test-Path -LiteralPath $zipPath) {
  Remove-Item -LiteralPath $zipPath -Force
}
New-Item -ItemType Directory -Path $stagingDir -Force | Out-Null

Get-ChildItem -LiteralPath $repoRoot -Force | ForEach-Object {
  $relative = $_.Name
  if (Test-ExcludedRelativePath -RelativePath $relative -IsDirectory $_.PSIsContainer) {
    return
  }

  if ($_.PSIsContainer) {
    Get-ChildItem -LiteralPath $_.FullName -Recurse -Force | ForEach-Object {
      $childRelative = Get-RelativePathCompat -BasePath $repoRootFull -FullPath $_.FullName
      if (Test-ExcludedRelativePath -RelativePath $childRelative -IsDirectory $_.PSIsContainer) {
        return
      }

      $target = Join-Path $stagingDir $childRelative
      if ($_.PSIsContainer) {
        New-Item -ItemType Directory -Path $target -Force | Out-Null
      }
      else {
        New-Item -ItemType Directory -Path (Split-Path -Parent $target) -Force | Out-Null
        Copy-Item -LiteralPath $_.FullName -Destination $target -Force
      }
    }
  }
  else {
    Copy-Item -LiteralPath $_.FullName -Destination (Join-Path $stagingDir $relative) -Force
  }
}

Compress-Archive -LiteralPath $stagingDir -DestinationPath $zipPath -Force
Write-Output "Created beta package: $zipPath"
