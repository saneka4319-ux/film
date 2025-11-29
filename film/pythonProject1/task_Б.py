import os
import uuid
import aiofiles
from typing import List, Dict, Any

from fastapi import FastAPI, Form, UploadFile, File, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, RedirectResponse


# --- БАЗА ДАННЫХ ФИЛЬМОВ (Окончательная версия) ---
movies_db: List[Dict[str, Any]] = [
    {"id": 1, "name": "Начало", "cost": 1000, "director": "Christopher Nolan", "is_favorite": True, "cover_path": None, "desc_path": None},
    {"id": 2, "name": "Матрица", "cost": 800, "director": "Lana Wachowski", "is_favorite": True, "cover_path": None, "desc_path": None},
    {"id": 3, "name": "Интерстеллар", "cost": 1200, "director": "Christopher Nolan", "is_favorite": False, "cover_path": None, "desc_path": None},
    {"id": 4, "name": "Криминальное чтиво", "cost": 500, "director": "Quentin Tarantino", "is_favorite": True, "cover_path": None, "desc_path": None},
    {"id": 5, "name": "Зеленая миля", "cost": 900, "director": "Frank Darabont", "is_favorite": False, "cover_path": None, "desc_path": None},
    {"id": 6, "name": "Бойцовский клуб", "cost": 600, "director": "David Fincher", "is_favorite": False, "cover_path": None, "desc_path": None},
    {"id": 7, "name": "Джанго освобожденный", "cost": 700, "director": "Quentin Tarantino", "is_favorite": True, "cover_path": None, "desc_path": None},
    {"id": 8, "name": "Гладиатор", "cost": 900, "director": "Ridley Scott", "is_favorite": False, "cover_path": None, "desc_path": None},
    {"id": 9, "name": "Титаник", "cost": 2000, "director": "James Cameron", "is_favorite": True, "cover_path": None, "desc_path": None},
    {"id": 10, "name": "Волк с Уолл-стрит", "cost": 1100, "director": "Martin Scorsese", "is_favorite": False, "cover_path": None, "desc_path": None},
]
next_id = 11

app = FastAPI()

# Создание папок для статических файлов и обложек
if not os.path.exists("static"):
    os.makedirs("static")
if not os.path.exists("static/covers"):
    os.makedirs("static/covers")

app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/movies", response_class=HTMLResponse)
async def list_all_films():
    html_content = """
    <html>
    <head><title>Список всех фильмов</title></head>
    <body>
        <h1>Список всех фильмов</h1>
        <ul>
    """
    for film in movies_db:
        html_content += f"""
        <li>
            <strong>ID {film['id']}:</strong> 
            <a href="/film/{film['id']}">{film['name']}</a> 
            (Режиссер: {film['director']})
        </li>
        """
    html_content += """
        </ul>
        <hr>
        <p><a href="/add_film">➡️ Добавить новый фильм</a></p>
    </body>
    </html>
    """
    return html_content

@app.get("/add_film", response_class=HTMLResponse)
async def get_add_film_form():
    return """
    <html>
        <head><title>Добавить фильм</title></head>
        <body>
            <form action="/add_film" method="post" enctype="multipart/form-data">
                <h2>Добавление нового фильма</h2>
                <div><label>Название фильма:</label><input type="text" name="name" required></div>
                <div><label>Режиссер:</label><input type="text" name="director" required></div>
                <div><label>Бюджет (млн. $):</label><input type="number" name="cost" required></div>
                <div>
                    <label>
                        <input type="checkbox" name="is_favorite" value="True">
                        Это любимый фильм?
                    </label>
                </div>
                <hr>
                <div><label>Обложка фильма (фото):</label><input type="file" name="cover_file" accept="image/*" required></div>
                <div><label>Описание фильма (текстовый файл):</label><input type="file" name="description_file" accept=".txt"></div>
                
                <button type="submit">Добавить фильм</button>
            </form>
            <p><a href="/movies">Вернуться к списку</a></p>
        </body>
    </html>
    """

@app.post("/add_film")
async def create_film(
    name: str = Form(...),
    director: str = Form(...),
    cost: int = Form(...),
    is_favorite: str = Form(None),
    cover_file: UploadFile = File(...),
    description_file: UploadFile = File(...),
):
    global next_id

    cover_extension = cover_file.filename.split(".")[-1]
    cover_filename = f"{uuid.uuid4()}.{cover_extension}"
    cover_path = f"static/covers/{cover_filename}"

    async with aiofiles.open(cover_path, 'wb') as out_file:
        await out_file.write(await cover_file.read())

    desc_filename = f"{uuid.uuid4()}.txt"
    desc_path = f"static/covers/{desc_filename}"

    async with aiofiles.open(desc_path, 'wb') as out_file:
        await out_file.write(await description_file.read())

    new_film = {
        "id": next_id,
        "name": name,
        "director": director,
        "cost": cost,
        "is_favorite": is_favorite == "True",
        "cover_path": cover_path,
        "desc_path": desc_path,
    }
    movies_db.append(new_film)
    next_id += 1

    return RedirectResponse(f"/film/{new_film['id']}", status_code=303)

@app.get("/film/{film_id}", response_class=HTMLResponse)
async def view_film(film_id: int):
    film = next((f for f in movies_db if f["id"] == film_id), None)

    if not film:
        raise HTTPException(status_code=404, detail="Фильм не найден")

    description = "Описание не найдено или файл пуст."
    try:
        # Улучшенная обработка исключений (для PyCharm)
        async with aiofiles.open(film["desc_path"], mode="r", encoding="utf-8") as f:
            description = await f.read()
    except (FileNotFoundError, IOError, UnicodeDecodeError):
        pass

    cover_url = film["cover_path"].replace("static/", "/static/") if film["cover_path"] else ""
    favorite_status = "Да (⭐)" if film["is_favorite"] else "Нет (—)"

    return f"""
    <html>
        <head><title>{film['name']}</title></head>
        <body>
            <h1>{film['name']}</h1>
            <p><strong>Режиссер:</strong> {film['director']}</p>
            <p><strong>Бюджет:</strong> ${film['cost']} млн.</p>
            <p><strong>Любимый фильм:</strong> {favorite_status}</p>
            <hr>
            
            <h2>Обложка</h2>
            <img src="{cover_url}" alt="Обложка фильма" width="300">
            
            <h2>Описание фильма</h2>
            <pre>{description}</pre>
            
            <p><a href="/movies">Вернуться к списку фильмов</a></p>
        </body>
    </html>
    """