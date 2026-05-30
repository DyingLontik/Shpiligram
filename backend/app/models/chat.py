from sqlalchemy import Column
from sqlalchemy import Integer
from sqlalchemy import DateTime

from datetime import datetime

from app.database import Base


class Chat(Base):
    __tablename__ = "chats"

    id = Column(Integer, primary_key=True)

    created_at = Column(
        DateTime,
        default=datetime.utcnow
    )