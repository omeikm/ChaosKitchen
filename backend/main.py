from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pathlib import Path
from fastapi.staticfiles import StaticFiles
from api.routes.game import router as game_router
from api.routes.pool import router as pool_router
from api.routes.pedia import router as pedia_router

app = FastAPI(
    title="Chaos Kitchen API",
    description="Backend API for Chaos Kitchen",
    version="0.1.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "https://omeikm.github.io",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=[
        "*",
        "ngrok-skip-browser-warning",
    ],
)

DISH_IMAGE_DIRECTORY = (
    Path(__file__).resolve().parent
    / "assets"
    / "dishes"
)

DISH_IMAGE_DIRECTORY.mkdir(parents=True, exist_ok=True)

app.mount(
    "/assets/dishes",
    StaticFiles(directory=DISH_IMAGE_DIRECTORY),
    name="dish-images",
)

app.include_router(game_router)
app.include_router(pool_router)
app.include_router(pedia_router)

@app.get("/")
def root():
    return {
        "message": "Welcome to Chaos Kitchen!",
        "status": "running"
    }


@app.get("/health")
def health_check():
    return {"status": "healthy"}
