from src.database import database, metadata, DATABASE_URL, engine
from contextlib import asynccontextmanager
from fastapi import FastAPI
from src.controllers.post import router as post_router
from src.controllers.auth import router as auth_router

@asynccontextmanager
async def lifespan(app: FastAPI):
    from .models.post import posts #noqa
    await database.connect()
    metadata.create_all(engine)
    import os
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    DATABASE_URL = f"sqlite:///{os.path.join(BASE_DIR, 'blog.db')}"
    yield
    await database.disconnect()



app = FastAPI(lifespan=lifespan)
app.include_router(post_router)
print("Registrando rotas de autenticação...")
app.include_router(auth_router)
print("Rotas registradas:", [route.path for route in auth_router.routes])


@app.get("/")
async def root():
    return {"message": "Ambiente configurado com sucesso!"}