from fastapi import APIRouter
from fastapi import Depends
from fastapi import HTTPException

from sqlalchemy.orm import Session

from app.database import get_db

from app.models.user import User
from app.models.friendship import Friendship
from app.models.chat import Chat
from app.models.chat_member import ChatMember

from app.services.auth import get_current_user


router = APIRouter(
    prefix="/friends",
    tags=["Friends"]
)


@router.post("/add/{username}")
def add_friend(
    username: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    friend = db.query(User).filter(
        User.username == username
    ).first()

    if not friend:
        raise HTTPException(
            status_code=404,
            detail="Пользователь не найден"
        )

    if friend.id == current_user.id:
        raise HTTPException(
            status_code=400,
            detail="Нельзя добавить себя в друзья"
        )

    # Проверяем нет ли уже записи в любом направлении
    existing = db.query(Friendship).filter(
        Friendship.user_id == current_user.id,
        Friendship.friend_id == friend.id
    ).first()

    if existing:
        if existing.status == "accepted":
            raise HTTPException(status_code=400, detail="Уже в друзьях")
        elif existing.status == "pending":
            raise HTTPException(status_code=400, detail="Запрос уже отправлен")

    # Проверяем не отправил ли он нам запрос — тогда сразу принимаем
    reverse = db.query(Friendship).filter(
        Friendship.user_id == friend.id,
        Friendship.friend_id == current_user.id,
        Friendship.status == "pending"
    ).first()

    if reverse:
        # Принять встречный запрос
        reverse.status = "accepted"
        mirror = Friendship(
            user_id=current_user.id,
            friend_id=friend.id,
            status="accepted"
        )
        db.add(mirror)
        db.commit()
        _create_chat(db, current_user.id, friend.id)
        return {"message": "Запрос принят, вы теперь друзья"}

    # Отправляем запрос дружбы
    request = Friendship(
        user_id=current_user.id,
        friend_id=friend.id,
        status="pending"
    )
    db.add(request)
    db.commit()

    return {"message": "Запрос на дружбу отправлен"}


@router.post("/accept/{user_id}")
def accept_friend(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    request = db.query(Friendship).filter(
        Friendship.user_id == user_id,
        Friendship.friend_id == current_user.id,
        Friendship.status == "pending"
    ).first()

    if not request:
        raise HTTPException(status_code=404, detail="Запрос не найден")

    request.status = "accepted"

    mirror = Friendship(
        user_id=current_user.id,
        friend_id=user_id,
        status="accepted"
    )
    db.add(mirror)
    db.commit()

    _create_chat(db, current_user.id, user_id)

    return {"message": "Запрос принят"}


@router.post("/decline/{user_id}")
def decline_friend(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    request = db.query(Friendship).filter(
        Friendship.user_id == user_id,
        Friendship.friend_id == current_user.id,
        Friendship.status == "pending"
    ).first()

    if not request:
        raise HTTPException(status_code=404, detail="Запрос не найден")

    request.status = "declined"
    db.commit()

    return {"message": "Запрос отклонён"}


@router.get("/requests")
def get_incoming_requests(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Входящие запросы дружбы."""
    requests = db.query(Friendship).filter(
        Friendship.friend_id == current_user.id,
        Friendship.status == "pending"
    ).all()

    result = []
    for req in requests:
        sender = db.query(User).filter(User.id == req.user_id).first()
        if sender:
            result.append({
                "id": sender.id,
                "username": sender.username,
                "avatar": sender.avatar
            })

    return result


@router.get("/")
def get_friends(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    friendships = db.query(Friendship).filter(
        Friendship.user_id == current_user.id,
        Friendship.status == "accepted"
    ).all()

    result = []

    for friendship in friendships:
        friend = db.query(User).filter(
            User.id == friendship.friend_id
        ).first()

        if friend:
            result.append({
                "id": friend.id,
                "username": friend.username,
                "avatar": friend.avatar
            })

    return result


@router.delete("/remove/{user_id}")
def remove_friend(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    db.query(Friendship).filter(
        Friendship.user_id == current_user.id,
        Friendship.friend_id == user_id
    ).delete()

    db.query(Friendship).filter(
        Friendship.user_id == user_id,
        Friendship.friend_id == current_user.id
    ).delete()

    db.commit()
    return {"message": "Друг удалён"}


def _create_chat(db: Session, user1_id: int, user2_id: int):
    """Создать личный чат между двумя пользователями, если его ещё нет."""
    # Найти общие чаты
    chats_u1 = {m.chat_id for m in db.query(ChatMember).filter(ChatMember.user_id == user1_id).all()}
    chats_u2 = {m.chat_id for m in db.query(ChatMember).filter(ChatMember.user_id == user2_id).all()}
    common = chats_u1 & chats_u2

    if common:
        return  # чат уже есть

    chat = Chat()
    db.add(chat)
    db.commit()
    db.refresh(chat)

    db.add(ChatMember(chat_id=chat.id, user_id=user1_id))
    db.add(ChatMember(chat_id=chat.id, user_id=user2_id))
    db.commit()