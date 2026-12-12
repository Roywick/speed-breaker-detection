"""Loopback-only launcher for the prebuilt private Windows package."""

from pathlib import Path
import sys
import uvicorn
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

root = Path(__file__).resolve().parent
dist = root / "frontend/dist"
sys.path.insert(0, str(root / "backend"))
import os

for key in ("RENDER", "HF_REPO_ID", "HF_REVISION", "HF_TOKEN"):
    os.environ.pop(key, None)
from app.main import app

if not (dist / "index.html").is_file():
    raise SystemExit("Build the frontend first with npm --prefix frontend run build")
app.mount("/assets", StaticFiles(directory=dist / "assets"))


@app.get("/road.svg")
def road():
    return FileResponse(dist / "road.svg")


@app.get("/")
@app.get("/detect")
@app.get("/research")
@app.get("/about")
def page():
    return FileResponse(dist / "index.html")


if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=7860)
