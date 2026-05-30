from fastapi import APIRouter
from fastapi import Depends
from fastapi import UploadFile
from fastapi import File

from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.models.message import Message
from app.models.friendship import Friendship
from app.models.chat_member import ChatMember
from app.services.auth import get_current_user

import os


router = APIRouter(
    prefix="/profile",
    tags=["Profile"]
)


@router.get("/me")
def get_profile(

    db: Session = Depends(get_db),

    current_user: User = Depends(get_current_user)

):

    messages_count = (
        db.query(Message)
        .filter(
            Message.sender_id == current_user.id
        )
        .count()
    )

    friends_count = (
        db.query(Friendship)
        .filter(
            Friendship.user_id == current_user.id,
            Friendship.status == "accepted"
        )
        .count()
    )

    chats_count = (
        db.query(ChatMember)
        .filter(
            ChatMember.user_id == current_user.id
        )
        .count()
    )

    return {

        "id": current_user.id,

        "username": current_user.username,

        "email": current_user.email,

        "avatar": current_user.avatar,

        "messages_count": messages_count,

        "friends_count": friends_count,

        "chats_count": chats_count
    }


@router.post("/avatar")
async def upload_avatar(

    file: UploadFile = File(...),

    db: Session = Depends(get_db),

    current_user: User = Depends(get_current_user)

):

    os.makedirs(
        "avatars",
        exist_ok=True
    )

    filename = (
        f"user_{current_user.id}.png"
    )

    filepath = os.path.join(
        "avatars",
        filename
    )

    content = await file.read()

    with open(
        filepath,
        "wb"
    ) as avatar_file:

        avatar_file.write(content)

    current_user.avatar = (
        f"http://127.0.0.1:8000/avatars/{filename}"
    )

    user = db.query(User).filter(
    User.id == current_user.id
    ).first()

    user.avatar = (
        f"http://127.0.0.1:8000/avatars/{filename}"
    )

    db.commit()

    db.refresh(user)

    return {
        "avatar": user.avatar
    }