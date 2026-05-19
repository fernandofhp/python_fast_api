from datetime import datetime, UTC
from pydantic import BaseModel

class PostOut(BaseModel):
    id: int | None = None
    title: str
    content: str
    created_at: datetime | None = None