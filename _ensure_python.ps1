param(
  [string]$BaseDir = $PSScriptRoot
)
$ErrorActionPreference = 'Stop'

$arch = 'amd64'
if (($env:PROCESSOR_ARCHITECTURE -eq 'ARM64') -or ($env:PROCESSOR_ARCHITEW6432 -eq 'ARM64')) {
  $arch = 'arm64'
}

$dest = if ($env:LOCALAPPDATA) { Join-Path $env:LOCALAPPDATA 'WorkBuddyArmor\python-embed' } else { Join-Path $BaseDir '_runtime\python-embed' }
try {
  New-Item -ItemType Directory -Force -Path $dest | Out-Null
} catch {
  $dest = Join-Path $BaseDir '_runtime\python-embed'
  New-Item -ItemType Directory -Force -Path $dest | Out-Null
}

$pyExe = Join-Path $dest 'python.exe'
if (Test-Path $pyExe) {
  & $pyExe -c "import sys, json, urllib.request; sys.exit(0 if sys.version_info >= (3, 9) else 1)" 2>$null
  if ($LASTEXITCODE -eq 0) {
    Write-Output $pyExe
    exit 0
  }
}

$urls = @(
  "https://registry.npmmirror.com/-/binary/python/3.13.5/python-3.13.5-embed-$arch.zip",
  "https://mirrors.huaweicloud.com/python/3.13.5/python-3.13.5-embed-$arch.zip",
  "https://www.python.org/ftp/python/3.13.5/python-3.13.5-embed-$arch.zip"
)

$id = [guid]::NewGuid().ToString('N')
$zip = Join-Path $env:TEMP "wb_py_embed_$id.zip"
$stage = Join-Path $env:TEMP "wb_py_stage_$id"
$downloaded = $false

foreach ($u in $urls) {
  try {
    if (Get-Command curl.exe -ErrorAction SilentlyContinue) {
      & curl.exe -sL --fail --max-time 60 -o $zip $u
      if ($LASTEXITCODE -ne 0) { throw "curl exit $LASTEXITCODE" }
    } else {
      Invoke-WebRequest -Uri $u -OutFile $zip -TimeoutSec 60 -UseBasicParsing
    }
    if ((Test-Path $zip) -and ((Get-Item $zip).Length -gt 5000000)) {
      $downloaded = $true
      break
    }
  } catch {
    if (Test-Path $zip) { Remove-Item $zip -Force -ErrorAction SilentlyContinue }
  }
}

if (-not $downloaded) {
  exit 2
}

try {
  Expand-Archive -Path $zip -DestinationPath $stage -Force
  Copy-Item -Path (Join-Path $stage '*') -Destination $dest -Recurse -Force
} finally {
  if (Test-Path $zip) { Remove-Item $zip -Force -ErrorAction SilentlyContinue }
  if (Test-Path $stage) { Remove-Item $stage -Recurse -Force -ErrorAction SilentlyContinue }
}

if (-not (Test-Path $pyExe)) {
  exit 3
}
& $pyExe -c "import sys, json, urllib.request; sys.exit(0 if sys.version_info >= (3, 9) else 1)" 2>$null
if ($LASTEXITCODE -ne 0) {
  exit 4
}
Write-Output $pyExe
exit 0
