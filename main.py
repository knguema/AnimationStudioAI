from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel, Field
from pathlib import Path
from typing import Literal
from contextlib import asynccontextmanager

from ai_engine import check_connection
from database import init_db, create_video, get_videos

BASE_DIR = Path(__file__).resolve().parent

for folder in ["static", "outputs", "uploads"]:
    (BASE_DIR / folder).mkdir(exist_ok=True)


@asynccontextmanager
async def lifespan(app):
    init_db()
    yield


app = FastAPI(
    title="Animation Studio AI",
    version="1.1.0",
    lifespan=lifespan
)

app.mount(
    "/static",
    StaticFiles(directory=BASE_DIR / "static"),
    name="static"
)

templates = Jinja2Templates(
    directory=BASE_DIR / "templates"
)


class VideoRequest(BaseModel):
    prompt: str = Field(min_length=1, max_length=5000)
    style: Literal[
        "Anime",
        "Animación 3D",
        "Dibujos animados 2D",
        "Realista",
        "Cinematográfico"
    ]
    duration: Literal[5, 10, 15]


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
        "database": "online",
        "version": "1.1.0"
    }


@app.post("/api/generate", status_code=201)
def generate_video(data: VideoRequest):
    video_id = create_video(
        data.prompt,
        data.style,
        data.duration
    )

    return {
        "success": True,
        "video_id": video_id,
        "status": "pending",
        "message": "Solicitud guardada. Generacion pendiente."
    }


@app.get("/api/videos")
def videos():
    return get_videos()


from fastapi import HTTPException
from database import get_video


@app.get("/api/videos/{video_id}")
def video_details(video_id: int):
    video = get_video(video_id)

    if video is None:
        raise HTTPException(
            status_code=404,
            detail="Animacion no encontrada"
        )

    return video


app.mount(
    "/outputs",
    StaticFiles(directory=BASE_DIR / "outputs"),
    name="outputs"
)



from database import delete_video


@app.delete("/api/videos/{video_id}")
def remove_video(video_id: int):

    if get_video(video_id) is None:
        raise HTTPException(
            status_code=404,
            detail="Animacion no encontrada"
        )

    if not delete_video(video_id):
        raise HTTPException(
            status_code=409,
            detail="No se puede eliminar esta animacion"
        )

    return {"success": True, "video_id": video_id}



from database import retry_video


@app.post("/api/videos/{video_id}/retry")
def retry_animation(video_id: int):

    if get_video(video_id) is None:
        raise HTTPException(
            status_code=404,
            detail="Animacion no encontrada"
        )

    if not retry_video(video_id):
        raise HTTPException(
            status_code=409,
            detail="Solo se pueden reintentar animaciones fallidas"
        )

    return {"success": True, "status": "pending"}


@app.get("/api/stats")
def studio_stats():

    videos = get_videos()

    return {
        "total": len(videos),
        "pending": sum(v["status"] == "pending" for v in videos),
        "processing": sum(v["status"] == "processing" for v in videos),
        "completed": sum(v["status"] == "completed" for v in videos),
        "failed": sum(v["status"] == "failed" for v in videos)
    }

