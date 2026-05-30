from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.database import Base
from app.database import engine

from app.models.user import User
from app.models.chat import Chat
from app.models.message import Message
from app.models.chat_member import ChatMember
from app.models.friendship import Friendship

from app.routers.auth import router as auth_router
from app.routers.chat import router as chat_router
from app.routers.friends import router as friends_router
from app.routers import profile


Base.metadata.create_all(bind=engine)

app = FastAPI()


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(auth_router)
app.include_router(chat_router)
app.include_router(friends_router)
app.include_router(profile.router)

app.mount(
    "/avatars",
    StaticFiles(directory="avatars"),
    name="avatars"
)