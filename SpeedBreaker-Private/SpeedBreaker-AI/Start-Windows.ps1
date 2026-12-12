$ErrorActionPreference='Stop'
Set-Location $PSScriptRoot
$py=Join-Path $PSScriptRoot '.runtime\Scripts\python.exe'
if (!(Test-Path 'backend\models\e4.onnx')) { throw 'Use the private package containing the verified E4 model.' }
if ((Get-FileHash 'backend\models\e4.onnx' -Algorithm SHA256).Hash -ne '53033e167ebe3a85b2df301a3d1d44ebd945a04cd0b43da63527dfec4f76e155') { throw 'Model checksum failed.' }
if (!(Test-Path $py)) {
    py -3.12 -m venv .runtime
    if ($LASTEXITCODE -ne 0) { throw 'Install Python 3.12 x64 with the Windows launcher.' }
}
if (!(Test-Path '.runtime\installed')) {
    & $py -m pip install -r backend\requirements.txt
    if ($LASTEXITCODE -ne 0) { throw 'Dependency setup failed.' }
    New-Item '.runtime\installed' -ItemType File | Out-Null
}
Write-Host 'When startup completes, open http://127.0.0.1:7860/detect . Press Ctrl+C to stop.'
& $py local.py
