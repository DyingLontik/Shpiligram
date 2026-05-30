from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from fastapi import Depends, HTTPException, Query

from sqlalchemy.orm import Session

from app.database import get_db, SessionLocal
from app.models.message import Message
from app.models.user import User
from app.models.chat_member import ChatMember
from app.services.auth import get_current_user, SECRET_KEY, ALGORITHM

from jose import jwt, JWTError


router = APIRouter(prefix="/chats", tags=["Chats"])

connections: dict[int, list[WebSocket]] = {}


@router.get("/")
def get_chats(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    memberships = db.query(ChatMember).filter(
        ChatMember.user_id == current_user.id
    ).all()

    result = []
    for membership in memberships:
        members = db.query(ChatMember).filter(
            ChatMember.chat_id == membership.chat_id
        ).all()

        other_user = None
        for member in members:
            if member.user_id != current_user.id:
                other_user = db.query(User).filter(
                    User.id == member.user_id
                ).first()

        if other_user:
            result.append({
                "chat_id": membership.chat_id,
                "username": other_user.username,
                "avatar": other_user.avatar
            })


    return result


@router.get("/{chat_id}/messages")
def get_messages(
    chat_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    membership = db.query(ChatMember).filter(
        ChatMember.chat_id == chat_id,
        ChatMember.user_id == current_user.id
    ).first()

    if not membership:
        raise HTTPException(status_code=403, detail="Вы не состоите в этом чате")

    messages = db.query(Message).filter(
        Message.chat_id == chat_id
    ).order_by(Message.created_at).all()

    result = []
    for message in messages:
        sender = db.query(User).filter(User.id == message.sender_id).first()
        result.append({
            "id": message.id,
            "text": message.text,
            "username": sender.username if sender else "Unknown"
        })

    return result


@router.websocket("/ws/{chat_id}")
async def websocket_endpoint(
    websocket: WebSocket,
    chat_id: int,
    token: str = Query(...)
):
    # --- авторизация ---
    db = SessionLocal()
    current_user = None
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id = payload.get("user_id")
        if user_id:
            current_user = db.query(User).filter(User.id == user_id).first()
    except JWTError:
        pass

    if not current_user:
        await websocket.close(code=4001)
        db.close()
        return

    await websocket.accept()

    if chat_id not in connections:
        connections[chat_id] = []
    connections[chat_id].append(websocket)

    try:
        while True:
            data = await websocket.receive_text()

            # сохраняем в БД
            msg = Message(
                chat_id=chat_id,
                sender_id=current_user.id,
                text=data
            )
            db.add(msg)
            db.commit()

            dead = []
            for conn in list(connections.get(chat_id, [])):
                try:
                    await conn.send_json({
                        "message": data,
                        "username": current_user.username
                    })
                except Exception:
                    dead.append(conn)

            for conn in dead:
                try:
                    connections[chat_id].remove(conn)
                except ValueError:
                    pass

    except WebSocketDisconnect:
        pass  # штатное отключение — просто выходим

    except Exception as e:
        print(f"WebSocket неожиданная ошибка: {e}")

    finally:
        try:
            connections[chat_id].remove(websocket)
        except (ValueError, KeyError):
            pass
        db.close()