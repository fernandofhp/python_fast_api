from fastapi import Depends, HTTPException, Request, status
from fastapi.security import HTTPBearer
from pydantic import BaseModel
import time
import jwt
from uuid import uuid4
from typing import Annotated

from sqlalchemy import schema

SECRET = "SUA_NOVA_CHAVE_GERADA_COM_32_OU_MAIS_CHARS_DFRXYZ1234567890"  # Substitua por uma chave segura e secreta
ALGORITHM = "HS256"

class AccessToken(BaseModel):
    iss: str
    sub: int
    aud: str
    exp: float
    iat: float
    nbf: float
    jti: str

class JWTToken(BaseModel):
    access_token: AccessToken

def sign_jwt(user_id: int) -> JWTToken:
    now = time.time()   
    payload = {
        "iss": "projeto-fastapi.com.br",
        "sub": str(user_id),
        "aud": "projeto-fastapi",
        "exp": int(now + (60 * 60)), # 60 minutos
        "iat": int(now),
        "nbf": int(now),
        "jti": uuid4().hex
    }       
    token = jwt.encode(payload, SECRET, algorithm=ALGORITHM)    
    return {"access_token": token}


async def decode_jwt(token: str) -> AccessToken | None:
    try:
        decoded_token = jwt.decode(token, SECRET, audience="projeto-fastapi", algorithms=[ALGORITHM])
        _token = JWTToken.model_validate({"access_token": decoded_token})
        return _token if _token.access_token.exp >= time.time() else None
    except Exception as e:
        print(f"Erro no Decode: {e}") # Debug para você ver o erro real no console
        return None
        
class JWTBearer(HTTPBearer):
    def __init__(self, auto_error: bool = True):
        super(JWTBearer, self).__init__(auto_error=auto_error)
   
    async def __call__(self, request: Request) -> JWTToken:
        authorization = request.headers.get("Authorization", "")
        scheme, _, credentials = authorization.partition(" ")

        if credentials:
            if not scheme == "Bearer":
                raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid authentication scheme.")

            payload = await decode_jwt(credentials)
            if not payload:
                raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="TOKEN INVÁLIDO OU EXPIRADO.")
            return payload
        else:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid authorization code.")
    
async def get_current_user(token: Annotated[AccessToken, Depends(JWTBearer())]):
    return {"user_id": token.access_token.sub} 

def login_required(current_user: Annotated[dict[str, int], Depends(get_current_user)]):
    if not current_user:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="ACESSO NEGADO. USUÁRIO NÃO AUTENTICADO.")
    return get_current_user