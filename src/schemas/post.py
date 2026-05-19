from datetime import datetime, UTC
from pydantic import BaseModel

class PostIn(BaseModel):
    id: int | None = None
    title: str
    content: str
    created_at: datetime | None = None
    published: bool = False

class PostUpdateIn(BaseModel):
    title: str | None = None
    content: str | None = None
    published: bool | None = None
    created_at: datetime | None = None