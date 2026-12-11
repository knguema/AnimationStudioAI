from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pathlib import Path
from ai_engine import check_connection

BASE_DIR = Path(__file__).resolve().parent

app = FastAPI(title="Animation Studio AI")

app.mount(
    "/static",
    StaticFiles(directory=BASE_DIR / "static"),
    name="static"
)

templates = Jinja2Templates(
    directory=BASE_DIR / "templates"
)


@app.get("/")
async def home(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="index.html"
    )


@app.get("/api/status")
def status():
    connected = check_connection()

    return {
        "backend": "online",
        "ai_engine": "connected" if connected else "not_connected",
        "version": "1.0.0"
    }