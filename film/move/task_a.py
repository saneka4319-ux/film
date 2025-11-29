from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from typing import List, Dict, Any

from models import Movietop

app = FastAPI()

app.mount("/static", StaticFiles(directory="static"), name="static")

movies_db: List[Dict[str, Any]] = [
    {"id": 1, "name": "Начало", "cost": 1000, "director": "Christopher Nolan"},
    {"id": 2, "name": "Матрица", "cost": 800, "director": "Lana Wachowski"},
    {"id": 3, "name": "Интерстеллар", "cost": 1200, "director": "Christopher Nolan"},
    {"id": 4, "name": "Криминальное чтиво", "cost": 500, "director": "Quentin Tarantino"},
    {"id": 5, "name": "Зеленая миля", "cost": 900, "director": "Frank Darabont"}, 
    {"id": 6, "name": "Бойцовский клуб", "cost": 600, "director": "David Fincher"},
    {"id": 7, "name": "Джанго освобожденный", "cost": 700, "director": "Quentin Tarantino"}, 
    {"id": 8, "name": "Гладиатор", "cost": 900, "director": "Ridley Scott"},
    {"id": 9, "name": "Титаник", "cost": 2000, "director": "James Cameron"},
    {"id": 10, "name": "Волк с Уолл-стрит", "cost": 1100, "director": "Martin Scorsese"}, 
]

@app.get("/study", response_class=HTMLResponse)
async def get_study_info():
    html_content = """
    <html>
        <head><title>Моя учеба</title></head>
        <body>
            <h1>Брянский государственный инженерно-технологический университет (БГИТУ)</h1>
            <h2>Город: Брянск</h2>
            <p>Студент: (Твое Имя)</p>
            <img src="/static/bgitu.webp" alt="Логотип БГИТУ" width="300">
        </body>
    </html>
    """
    return html_content

@app.get("/movietop/{name_film}", response_model=Movietop)
async def get_movie_by_name(name_film: str):
    for movie in movies_db:
        if movie["name"].lower() == name_film.lower():
            return movie
    
    raise HTTPException(status_code=404, detail="Фильм не найден")