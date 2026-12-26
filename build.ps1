# 打包工位钓鱼为单文件 EXE。需要 PowerShell 与 uv（或工程内 .tools/uv）。
# 用法：pwsh -File build.ps1 [-SkipDeps]
param([switch]$SkipDeps)

$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

$uv = Join-Path $PSScriptRoot ".tools\uv\uv.exe"
if (!(Test-Path $uv)) { $uv = "uv" }

if (!(Test-Path ".venv")) {
    & $uv venv --managed-python --python 3.12 .venv
}
if (!$SkipDeps) {
    & $uv pip install --python .\.venv\Scripts\python.exe -r requirements.txt
    & $uv pip install --python .\.venv\Scripts\python.exe pyinstaller
}

.\.venv\Scripts\python.exe -m unittest discover -s tests -t . -v
if ($LASTEXITCODE -ne 0) { throw "Tests failed; build cancelled" }

.\.venv\Scripts\python.exe -m PyInstaller --noconfirm --onefile --windowed `
    --name MoyuFishing app.pyw

Write-Host "Artifact: dist\MoyuFishing.exe"
Get-FileHash dist\MoyuFishing.exe -Algorithm SHA256
