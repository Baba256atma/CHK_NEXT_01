import os
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.sessions import SessionMiddleware

from app.models.chakra import Chakra, ChakraField
from app.services.chakra_service import ChakraService
from app.services.chat_service import ChatService
from app.services.user_store import UserStore
from app.services.user_service import UserService
from app.routers import chakra_router, chat_router, user_router


def build_initial_field() -> ChakraField:
    """Seed the chakra field with the 7 main chakras."""
    chakras = [
        Chakra(
            id="root_main",
            chakra_id="root",
            name="Root Chakra",
            shape="sphere",
            position=(0.0, -9.0, 0.0),
            color="#ff0000",
            radius=0.24,
            sparkles=True,
            sparkle_intensity=1.1,
        ),
        Chakra(
            id="sacral_main",
            chakra_id="sacral",
            name="Sacral Chakra",
            shape="sphere",
            position=(0.0, -6.0, 0.0),
            color="#ff7f00",
            radius=0.24,
            sparkles=True,
            sparkle_intensity=1.1,
        ),
        Chakra(
            id="solar_plexus_main",
            chakra_id="solar_plexus",
            name="Solar Plexus Chakra",
            shape="sphere",
            position=(0.0, -3.0, 0.0),
            color="#ffff00",
            radius=0.24,
            sparkles=True,
            sparkle_intensity=1.1,
        ),
        Chakra(
            id="heart_main",
            chakra_id="heart",
            name="Heart Chakra",
            shape="sphere",
            position=(0.0, 0.0, 0.0),
            color="#00ff99",
            radius=0.24,
            wobble=True,
            sparkles=True,
            sparkle_intensity=1.1,
        ),
        Chakra(
            id="throat_main",
            chakra_id="throat",
            name="Throat Chakra",
            shape="sphere",
            position=(0.0, 3.0, 0.0),
            color="#00aaff",
            radius=0.24,
            sparkles=True,
            sparkle_intensity=1.1,
        ),
        Chakra(
            id="third_eye_main",
            chakra_id="third_eye",
            name="Third Eye Chakra",
            shape="sphere",
            position=(0.0, 6.0, 0.0),
            color="#6666ff",
            radius=0.24,
            sparkles=True,
            sparkle_intensity=1.1,
        ),
        Chakra(
            id="crown_main",
            chakra_id="crown",
            name="Crown Chakra",
            shape="sphere",
            position=(0.0, 9.0, 0.0),
            color="#cc99ff",
            radius=0.24,
            sparkles=True,
            sparkle_intensity=1.1,
        ),
    ]
    return ChakraField(chakras)


# Services
field = build_initial_field()
chakra_service = ChakraService(field)
chat_service = ChatService()
data_dir = Path(__file__).resolve().parent / "data"
user_store = UserStore(data_dir / "users.json")
user_service = UserService(user_store)

# FastAPI app
app = FastAPI(
    title="Chakra Backend",
    description="Backend API for Chakra Visualization project",
    version="0.1.0",
)

# Session cookies (httpOnly)
SESSION_SECRET = os.getenv("SESSION_SECRET", "dev-change-me")
app.add_middleware(
    SessionMiddleware,
    secret_key=SESSION_SECRET,
    same_site="lax",
    https_only=False,  # set True in production with HTTPS
    max_age=60 * 60 * 6,  # 6 hours
)

# CORS
origins = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure routers
chakra_router.configure(chakra_service)
chat_router.configure(chat_service, chakra_service)

# Include routers
app.include_router(chakra_router.router)
app.include_router(chat_router.router)
app.include_router(user_router.router)


@app.get("/")
def read_root():
    return {
        "message": "Chakra backend is running 🌈",
        "docs": "/docs",
        "health": "/health",
    }


@app.get("/health")
def health():
    return {"status": "ok"}
