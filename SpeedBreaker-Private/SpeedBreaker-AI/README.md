# SpeedBreaker AI
 
**Private Windows package:** Start with WINDOWS.md. The prebuilt app runs locally with Python 3.12. Public deployment is paused.

Speed Breaker Detection Under Varying Environmental Conditions Using Deep Learning  
Daffodil International University · Computer Science and Engineering  
Sowrov Ray and Jannatul Bushra · Supervisor Md. Hefzul Hossain Papon · Co-supervisor Md. Jahidul Alam

This application is an academic research prototype for image-based speed breaker detection. It is not a certified autonomous driving or road safety system.

The React website and FastAPI metadata endpoints run without a model. Prediction requires a validated E4 artifact. See docs/ASSET_AUDIT.md, docs/MODEL_VALIDATION.md and docs/DEPLOYMENT_GUIDE.md before use.

## Windows PowerShell

Install Python 3.12 with the py launcher and Node 24 with npm. Run from the extracted source root. Use a fresh virtual environment. These commands target Windows and have been exercised only through their Linux equivalents.

~~~powershell
Copy-Item .env.example frontend\.env.local
.\run.ps1 setup
.\run.ps1 test
.\run.ps1 build
~~~

For private reconstruction, put the original attention.py, yolo11s_cbam_neck.yaml and yolo11s_v4_cbam_neck_state_dict.pt directly inside research_assets. Use the original trusted test.zip in the project root.

~~~powershell
Expand-Archive .\test.zip -DestinationPath .\research_assets\test
.\run.ps1 graph
.\run.ps1 restore
.\run.ps1 export
.\run.ps1 validate
.\run.ps1 evaluate
~~~

Stop on any failure. Restart the backend after validation. In separate terminals from the project root run

~~~powershell
$env:CORS_ORIGINS='http://localhost:5173'
.\run.ps1 api
~~~

~~~powershell
.\run.ps1 web
~~~

Open http://localhost:5173. Vite proxies same-origin requests to port 7860. The browser smoke test expects the test images and both servers. It chooses online or offline checks using model readiness.

~~~powershell
Invoke-RestMethod http://127.0.0.1:7860/health
.\run.ps1 browser
~~~

## API

GET /health returns ready. GET /api/model describes the E4 input. GET /api/research/metrics returns report-supplied statistics. POST /api/predict accepts multipart file and confidence (0–1, default 0.25). Send Content-Length. The response includes xyxy pixels in the EXIF-oriented image, per-box confidence, CPU session milliseconds and an annotated JPEG data URL. Uploads use framework-managed temporary storage and are closed after each request. A busy worker returns 429. Offline prediction returns 503.

To restore from the two original binary pieces on Windows, place them in research_assets and run this before the graph step. This command uses the supplied 001 and 002 numbering.

~~~powershell
Push-Location research_assets
cmd.exe /c "copy /b yolo11s_v4_cbam_neck_state_dict.pt.part001+yolo11s_v4_cbam_neck_state_dict.pt.part002 yolo11s_v4_cbam_neck_state_dict.pt"
Get-FileHash .\yolo11s_v4_cbam_neck_state_dict.pt
Pop-Location
~~~

Compare against docs/ASSET_AUDIT.md. The optional evaluate step uses Ultralytics on the test split and writes research_assets/metrics.json. Its evaluation thresholds differ from the interactive app defaults.
