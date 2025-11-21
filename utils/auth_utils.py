from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlmodel import Session, select
from database.database import get_session
from models.auth_models import User
from passlib.context import CryptContext
from jose import JWTError, jwt
from datetime import datetime, timedelta, timezone
import os

# Configuración - USAR UNA CLAVE FIJA
SECRET_KEY = "mi-clave-secreta-super-segura-para-tareapp-2025"  # Clave fija
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 1440  # 24 horas para testing

# Usar SOLO argon2 - NO más problemas de longitud
pwd_context = CryptContext(schemes=["argon2"], deprecated="auto")
security = HTTPBearer()

def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password):
    # Con argon2 no hay límites de longitud - ¡PROBLEMA RESUELTO!
    return pwd_context.hash(password)

def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    print(f"Token creado para: {data.get('sub')}")  # Debug
    return encoded_jwt

def verify_token(token: str):
    try:
        print(f"Verificando token con SECRET_KEY: {SECRET_KEY}")  # Debug
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except JWTError as e:
        print(f"Error decodificando token: {e}")
        return None

async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    session: Session = Depends(get_session)
):
    token = credentials.credentials
    print(f"Token recibido: {token}")
    
    payload = verify_token(token)
    if not payload:
        print("Token inválido o expirado")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token inválido o expirado"
        )
    
    email = payload.get("sub")
    print(f"Email del token: {email}")
    
    if not email:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token inválido"
        )
    
    user = session.exec(select(User).where(User.email == email)).first()
    if not user:
        print("Usuario no encontrado")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Usuario no encontrado"
        )
    
    if not user.is_active:
        print("Usuario no activo")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Usuario no activo"
        )
    
    print(f"Usuario autenticado: {user.email}")
    return user

# Función simulada para enviar emails
def send_email(to: str, subject: str, body: str):
    print(f"Email enviado a {to}:")
    print(f"Asunto: {subject}")
    print(f"Cuerpo: {body}")