from fastapi import APIRouter
from fastapi import Depends
from fastapi import HTTPException
from fastapi.security import OAuth2PasswordRequestForm

from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User

from app.schemas.user import UserCreate

from app.services.auth import hash_password
from app.services.auth import verify_password
from app.services.auth import create_access_token


router = APIRouter()


@router.post("/register")
def register(user: UserCreate, db: Session = Depends(get_db)):

    existing_email = db.query(User).filter(
        User.email == user.email
    ).first()

    if existing_email:
        raise HTTPException(
            status_code=400,
            detail="Пользователь с таким email уже существует"
        )

    existing_username = db.query(User).filter(
        User.username == user.username
    ).first()

    if existing_username:
        raise HTTPException(
            status_code=400,
            detail="Это имя пользователя уже занято"
        )

    new_user = User(
        username=user.username,
        email=user.email,
        password=hash_password(user.password)
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return {"message": "Пользователь создан"}


@router.post("/login")
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):

    existing_user = db.query(User).filter(
        User.username == form_data.username
    ).first()

    if not existing_user:
        raise HTTPException(
            status_code=400,
            detail="Неверное имя пользователя или пароль"
        )

    if not verify_password(form_data.password, existing_user.password):
        raise HTTPException(
            status_code=400,
            detail="Неверное имя пользователя или пароль"
        )

    access_token = create_access_token({
        "sub": existing_user.username,
        "user_id": existing_user.id
    })

    return {
        "access_token": access_token,
        "token_type": "bearer",
        "username": existing_user.username,
        "user_id": existing_user.id
    }