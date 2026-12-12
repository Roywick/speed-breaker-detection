param([ValidateSet('setup','graph','restore','export','validate','evaluate','api','web','test','build','browser')]$Task='setup')
$ErrorActionPreference='Stop'
Set-Location $PSScriptRoot
$py=Join-Path $PSScriptRoot '.venv\Scripts\python.exe'
function Invoke-Checked { $program=$args[0]; $params=$args[1..($args.Length-1)]; & $program @params
    if ($LASTEXITCODE -ne 0) { throw "Command failed: $args" }
}
switch ($Task) {
 setup {
    Invoke-Checked py -3.12 -m venv .venv
    Invoke-Checked $py -m pip install torch==2.8.0 torchvision==0.23.0 --index-url https://download.pytorch.org/whl/cpu
    Invoke-Checked $py -m pip install -r backend/requirements-dev.txt playwright
    Invoke-Checked $py -m playwright install chromium
    Invoke-Checked npm.cmd --prefix frontend ci
 }
 graph {Invoke-Checked $py backend/scripts/reconstruct.py --graph}
 restore {Invoke-Checked $py backend/scripts/reconstruct.py}
 export {Invoke-Checked $py backend/scripts/export.py}
 validate {Invoke-Checked $py backend/scripts/validate.py}
 evaluate {Invoke-Checked $py backend/scripts/evaluate.py}
 api {Set-Location backend; Invoke-Checked $py -m uvicorn app.main:app --port 7860}
 web {Invoke-Checked npm.cmd --prefix frontend run dev}
 test {Set-Location backend; Invoke-Checked $py -m pytest -q}
 browser {Set-Location frontend; Invoke-Checked $py check.py}
 build {Invoke-Checked npm.cmd --prefix frontend run build}
}
