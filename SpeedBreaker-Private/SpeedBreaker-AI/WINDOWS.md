# Private Windows quick start

1. Download the **private complete package** and extract the whole ZIP to a short path such as C:\SpeedBreaker. Keep it out of public repositories and shared folders. The source-only archive omits the models and build.
2. Install Python 3.12 x64 with the Python launcher from python.org. Open PowerShell in the extracted folder containing Start-Windows.ps1.
3. Run the following commands.

~~~powershell
py -3.12 --version
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\Start-Windows.ps1
~~~

This execution policy applies only to that process. Review the script first. If your organization blocks scripts, use the manual commands below. Internet is needed for the initial package installation. The bundled build needs no Node.js, GPU, training packages or provider account.

4. After startup, open http://127.0.0.1:7860/health and check that ready is true. Visit http://127.0.0.1:7860/detect to upload a road photo. Stop with Ctrl+C. Repeat the launcher command to restart.
5. If ONNX Runtime fails to import on Windows, install Microsoft's x64 Visual C++ 2015–2022 Redistributable. If port 7860 is busy, close the previous instance.

## Manual setup

~~~powershell
py -3.12 -m venv .runtime
.\.runtime\Scripts\python.exe -m pip install -r backend\requirements.txt
.\.runtime\Scripts\python.exe local.py
~~~

The ONNX export and validation record belong in backend/models. The original .pt, YAML and attention.py belong in research_assets. These private files are bundled only in the complete copy. The test dataset and report stay separate. See README.md for optional developer tooling.
