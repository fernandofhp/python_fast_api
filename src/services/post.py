from src.models.post import posts
from src.schemas.post import PostIn, PostUpdateIn
from src.database import database
from databases.interfaces import Record
from fastapi import HTTPException, status

async def read_all(published: bool, limit: int, skip: int = 0) -> list[Record]:
    query = posts.select().limit(limit).offset(skip)
    if published is not None:
        query = query.where(posts.c.published == published)
    return await database.fetch_all(query)

async def create(post_in: PostIn) -> int:
    # query = posts.insert().values(
    #     title=post_in.title,
    #     content=post_in.content,
    #     published=post_in.published,
    #     created_at=post_in.created_at,
    # )
    payload = post_in.model_dump()
    # Garantia de integridade para o campo de data
    if payload.get("created_at") is None:
        from datetime import datetime
        payload["created_at"] = datetime.now()
    query = posts.insert().values(**payload)
    return await database.execute(query)

async def read(id: int) -> Record:
    return await get_by_id(id)

async def update(id: int, post_update_in: PostUpdateIn) -> Record:
    total = await count(id)
    if not total:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Post not found")
    
    # CORREÇÃO: O model_dump() deve ser chamado no SCHEMA do Pydantic, não no model do banco
    data = post_update_in.model_dump(exclude_unset=True)
    
    query = posts.update().where(posts.c.id == id).values(**data)
    await database.execute(query)
    return await get_by_id(id)

# 5. DELETE (Já estava correto sem o self)
async def delete(id: int) -> None:
    query = posts.delete().where(posts.c.id == id)
    await database.execute(query)

# 6. COUNT (Removido self)
async def count(id: int) -> int:
    query = "SELECT COUNT(id) AS total FROM posts WHERE (id = :id)" # Garanta que a tabela é 'posts' ou 'post'
    result = await database.fetch_one(query, {"id": id})
    # O objeto Record do encode/databases é acessado como dicionário ou atributo
    return result["total"] if result else 0

# 7. GET BY ID (Removido self e os dunder '__' para permitir acesso simples)
async def get_by_id(id: int) -> Record:
    query = posts.select().where(posts.c.id == id)
    post = await database.fetch_one(query)
    if not post:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Post not found")
    return post