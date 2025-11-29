import uuid
from datetime import datetime, timedelta
from typing import Dict, Any, List

from fastapi import FastAPI, HTTPException, Form, Cookie, Depends
from fastapi.responses import HTMLResponse, RedirectResponse
from pydantic import BaseModel

ACTIVE_SESSIONS: Dict[str, Dict[str, Any]] = {}
SESSION_LIFETIME_MINUTES = 2
SESSION_TOKEN_NAME = "session_token"

VALID_USERS = {"user": "pass"}
USER_PROFILE = {"username": "user", "role": "admin", "details": "Тестовый пользователь"}

movies_db: List[Dict[str, Any]] = [
    {"id": 1, "name": "Начало", "cost": 1000, "director": "Christopher Nolan", "is_favorite": True},
    {"id": 2, "name": "Матрица", "cost": 800, "director": "Lana Wachowski", "is_favorite": True},
    {"id": 3, "name": "Интерстеллар", "cost": 1200, "director": "Christopher Nolan", "is_favorite": False},
    {"id": 4, "name": "Криминальное чтиво", "cost": 500, "director": "Quentin Tarantino", "is_favorite": True},
    {"id": 5, "name": "Зеленая миля", "cost": 900, "director": "Frank Darabont", "is_favorite": False},
    {"id": 6, "name": "Бойцовский клуб", "cost": 600, "director": "David Fincher", "is_favorite": False},
    {"id": 7, "name": "Джанго освобожденный", "cost": 700, "director": "Quentin Tarantino", "is_favorite": True},
    {"id": 8, "name": "Гладиатор", "cost": 900, "director": "Ridley Scott", "is_favorite": False},
    {"id": 9, "name": "Титаник", "cost": 2000, "director": "James Cameron", "is_favorite": True},
    {"id": 10, "name": "Волк с Уолл-стрит", "cost": 1100, "director": "Martin Scorsese", "is_favorite": False},
]

class AuthDetails(BaseModel):
    user_token: str
    auth_time_utc: str
    current_server_time_utc: str
    session_expires_utc: str

class UserProfileResponse(BaseModel):
    username: str
    role: str
    details: str
    authorization_details: AuthDetails
    all_films: List[Dict[str, Any]]

app = FastAPI()

def authenticate_session(session_token: str = Cookie(None)):

    if not session_token or session_token not in ACTIVE_SESSIONS:
        raise HTTPException(status_code=401, detail={"message": "Unauthorized"})

    session_data = ACTIVE_SESSIONS[session_token]

    if session_data["expiry"] < datetime.now():
        del ACTIVE_SESSIONS[session_token]
        raise HTTPException(status_code=401, detail={"message": "Unauthorized"})

    new_expiry = datetime.now() + timedelta(minutes=SESSION_LIFETIME_MINUTES)
    ACTIVE_SESSIONS[session_token]["expiry"] = new_expiry

    return session_data

@app.get("/login", response_class=HTMLResponse)
async def login_form():
    return """
    <html>
        <head><title>Login</title></head>
        <body>
            <h2>Вход в систему</h2>
            <form action="/login" method="post">
                <label>Username: <input type="text" name="username" required></label><br><br>
                <label>Password: <input type="password" name="password" required></label><br><br>
                <button type="submit">Войти</button>
            </form>
            <p>Тестовые данные: <strong>user</strong> / <strong>pass</strong></p>
        </body>
    </html>
    """

@app.post("/login")
async def login(username: str = Form(...), password: str = Form(...)):

    if VALID_USERS.get(username) != password:
        raise HTTPException(status_code=401, detail="Unauthorized: Invalid credentials.")

    session_token = str(uuid.uuid4())
    expiry_time = datetime.now() + timedelta(minutes=SESSION_LIFETIME_MINUTES)

    ACTIVE_SESSIONS[session_token] = {
        "session_token": session_token,
        "username": username,
        "auth_time": datetime.now(),
        "expiry": expiry_time
    }

    max_age_seconds = SESSION_LIFETIME_MINUTES * 60

    response = RedirectResponse(url="/user", status_code=303)

    response.set_cookie(
        key=SESSION_TOKEN_NAME,
        value=session_token,
        httponly=True,
        secure=False,
        max_age=max_age_seconds
    )

    return response

@app.get("/user", response_model=UserProfileResponse)
async def get_user_profile(session_data: dict = Depends(authenticate_session)):

    auth_details_data = AuthDetails(
        user_token=session_data["session_token"],
        auth_time_utc=session_data["auth_time"].isoformat(),
        current_server_time_utc=datetime.now().isoformat(),
        session_expires_utc=ACTIVE_SESSIONS[session_data["session_token"]]["expiry"].isoformat()
    )

    final_response = UserProfileResponse(
        username=USER_PROFILE["username"],
        role=USER_PROFILE["role"],
        details=USER_PROFILE["details"],
        authorization_details=auth_details_data,
        all_films=movies_db
    )

    return final_response