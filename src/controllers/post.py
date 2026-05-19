from datetime import datetime, UTC
from fastapi import APIRouter, Response, status
from fastapi.params import Depends
from src.schemas.post import PostIn, PostUpdateIn
from src.views.post import PostOut
from src.models.post import posts
from src.database import database
from src.core.security import login_required

# Importação correta das funções soltas do service
from src.services.post import read_all, create, read, update, delete, count, get_by_id

router = APIRouter(prefix="/posts", dependencies=[Depends(login_required)]) #

@router.get("/", response_model=list[PostOut])
async def read_posts(response: Response, published: bool = True, limit: int = 10, skip: int = 0):
    return await read_all(published=published, limit=limit, skip=skip)

@router.post("/", status_code=status.HTTP_201_CREATED, response_model=PostOut)
async def create_post(post: PostIn):
    # 1. Chama o service e recebe o ID (ex: 6)
    new_id = await create(post_in=post)
    # 2. Mescla os dados enviados com o ID gerado para satisfazer o PostOut
    # Isso evita o erro 'Input should be a valid dictionary or object'
    post_dict = post.model_dump()
    post_dict["id"] = new_id
    # Se você gerou a data no service e quer que ela apareça na resposta:
    if post_dict.get("created_at") is None:
        post_dict["created_at"] = datetime.now()
    return post_dict
    # return await create(post_in=post)

@router.get("/{post_id}", response_model=PostOut)
async def read_post(post_id: int):
    # CORREÇÃO: Usando a função do Service
    return await read(id=post_id)

@router.patch("/{post_id}", response_model=PostOut)
async def update_post(post_id: int, post: PostUpdateIn):
    # CORREÇÃO: Removido o 'service.' e ajustado o nome do parâmetro para bater com o service (post_update_in)
    return await update(id=post_id, post_update_in=post)

@router.delete("/{post_id}", status_code=status.HTTP_204_NO_CONTENT, response_class=Response)
async def delete_post(post_id: int):
    # CORREÇÃO: Removido o 'service.'
    await delete(id=post_id)
    # Retorna uma Response vazia para fechar o status 204 sem corpo JSON
    return Response(status_code=status.HTTP_204_NO_CONTENT)


