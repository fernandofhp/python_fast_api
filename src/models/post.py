import sqlalchemy as sa
from src.database import metadata 


posts = sa.Table(
    "posts",    metadata,
    sa.Column("id", sa.Integer, primary_key=True, autoincrement=True),
    sa.Column("title", sa.String(255), nullable=False, unique=True),
    sa.Column("content", sa.Text, nullable=False), 
    sa.Column("published", sa.Boolean, default=False),
    sa.Column("created_at", sa.DateTime, nullable=True),
)

