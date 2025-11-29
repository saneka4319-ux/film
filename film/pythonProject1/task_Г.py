from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel
import jwt
from datetime import datetime, timedelta
from typing import Optional

# Инициализация FastAPI приложения
app = FastAPI()


# Модели данных
class UserCredentials(BaseModel):
    username: str
    password: str


class Film(BaseModel):
    title: str
    director: str
    year: int


# Конфигурация JWT
SECRET_KEY = "your-secret-key-here-change-in-production"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

# Схема аутентификации
security = HTTPBearer()

# База данных пользователей для аутентификации
users_db = {
    "admin": "admin123",
    "user": "user123",
    "testuser": "testpass"
}


def authenticate_user(username: str, password: str) -> bool:
    """
    Аутентификация пользователя на основе предоставленных учетных данных
    """
    stored_password = users_db.get(username)
    if not stored_password:
        return False
    return stored_password == password


def create_jwt_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """
    Генерация JWT токена с указанным сроком действия
    """
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)

    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt


def verify_jwt_token(token: str) -> dict:
    """
    Проверка JWT токена
    """
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token has expired"
        )
    except jwt.InvalidTokenError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token"
        )


async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)) -> str:
    """
    Зависимость для проверки JWT токена в заголовке Authorization
    """
    token = credentials.credentials
    payload = verify_jwt_token(token)
    username: str = payload.get("sub")
    if username is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials"
        )
    return username


# 1. Конечная точка /login для аутентификации
@app.post("/login")
async def login(user_credentials: UserCredentials):
    """
    Конечная точка принимает POST запросы с JSON содержащим username и password
    Аутентифицирует пользователя и возвращает JWT токен при успешной аутентификации
    """
    # Аутентификация пользователя на основе предоставленных учетных данных
    if not authenticate_user(user_credentials.username, user_credentials.password):
        # 3. Возврат ошибки при неверных учетных данных
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # 2. Генерация JWT токена при валидных учетных данных
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_jwt_token(
        data={"sub": user_credentials.username},
        expires_delta=access_token_expires
    )

    return {
        "access_token": access_token,
        "token_type": "bearer",
        "expires_in": ACCESS_TOKEN_EXPIRE_MINUTES * 60
    }


# 4. Защищенная конечная точка /add_film
@app.post("/add_film")
async def add_film(film: Film, current_user: str = Depends(get_current_user)):
    """
    Защищенная конечная точка для добавления фильмов
    Требует аутентификации с использованием JWT токена в заголовке Authorization
    """
    # 5. Токен проверяется автоматически через зависимость get_current_user
    # Если токен валиден, разрешаем доступ

    # Здесь может быть логика сохранения фильма в базу данных
    return {
        "message": "Film added successfully",
        "film": {
            "title": film.title,
            "director": film.director,
            "year": film.year
        },
        "added_by": current_user
    }


# Дополнительная endpoint для проверки работы аутентификации
@app.get("/protected")
async def protected_route(current_user: str = Depends(get_current_user)):
    """
    Пример защищенного маршрута для тестирования
    """
    return {
        "message": f"Hello {current_user}, you have access to protected route!",
        "user": current_user
    }


if __name__ == "__main__":
    import uvicorn

    print("🚀 Starting FastAPI server with JWT authentication")
    print("📝 API Documentation: http://localhost:8000/docs")
    print("🔐 Protected endpoints: /add_film, /protected")
    print("🔑 Login endpoint: /login")
    print("📍 Server running on: http://localhost:8000")
    uvicorn.run(app, host="0.0.0.0", port=8000)