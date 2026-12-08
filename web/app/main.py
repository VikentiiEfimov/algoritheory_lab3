import os
import random
from pathlib import Path
from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.orm import declarative_base, sessionmaker

# PostgreSQL в Docker; SQLite — при локальном запуске
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./recipes.db")

# Если запрошен PostgreSQL, но psycopg не установлен — падаем на SQLite
if DATABASE_URL.startswith("postgresql"):
    try:
        import psycopg  # noqa: F401
    except ImportError:
        print("[WARN] psycopg not installed, falling back to SQLite")
        DATABASE_URL = "sqlite:///./recipes.db"

connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
engine = create_engine(DATABASE_URL, connect_args=connect_args)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


# Модель таблицы рецептов
class RecipeDB(Base):
    __tablename__ = "recipes"
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    category = Column(String, nullable=False)
    cook_time = Column(Integer, nullable=False)
    ingredients = Column(String, nullable=False)


# Модель таблицы статистики
class StatDB(Base):
    __tablename__ = "stats"
    category = Column(String, primary_key=True)
    count = Column(Integer, default=0)


# Создаём таблицы при старте
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Генератор случайных рецептов (Web)")

BASE_DIR = Path(__file__).resolve().parent
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))

CATEGORIES = ["Завтрак", "Обед", "Ужин", "Десерт"]


def init_data():
    db = SessionLocal()
    try:
        if db.query(RecipeDB).count() == 0:
            db.add_all([
                RecipeDB(title="Омлет с сыром", category="Завтрак", cook_time=10, ingredients="Яйца, молоко, сыр"),
                RecipeDB(title="Овсянка с бананом", category="Завтрак", cook_time=15, ingredients="Овсяные хлопья, молоко, банан, мёд"),
                RecipeDB(title="Борщ классический", category="Обед", cook_time=90, ingredients="Свёкла, капуста, картофель, мясо"),
                RecipeDB(title="Паста Карбонара", category="Ужин", cook_time=25, ingredients="Спагетти, бекон, сливки, пармезан, желток"),
                RecipeDB(title="Шарлотка", category="Десерт", cook_time=45, ingredients="Яблоки, мука, сахар, яйца"),
            ])
        for cat in CATEGORIES:
            if not db.query(StatDB).filter(StatDB.category == cat).first():
                db.add(StatDB(category=cat, count=0))
        db.commit()
    finally:
        db.close()


init_data()


@app.get("/", response_class=HTMLResponse)
def read_root(request: Request, generated_id: int | None = None, error: str | None = None):
    db = SessionLocal()
    try:
        recipes = db.query(RecipeDB).all()
        stats = {s.category: s.count for s in db.query(StatDB).all()}
        for cat in CATEGORIES:
            stats.setdefault(cat, 0)
        generated = db.query(RecipeDB).filter(RecipeDB.id == generated_id).first() if generated_id else None
    finally:
        db.close()

    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={"recipes": recipes, "stats": stats, "generated": generated,
                 "error": error, "categories": CATEGORIES},
    )


@app.post("/add")
def add_recipe(title: str = Form(...), category: str = Form(...),
               cook_time: int = Form(...), ingredients: str = Form(...)):
    title, ingredients = title.strip(), ingredients.strip()
    if not title or cook_time <= 0 or not ingredients:
        return RedirectResponse(url="/?error=Проверьте+правильность+ввода#add", status_code=303)

    db = SessionLocal()
    try:
        db.add(RecipeDB(title=title, category=category, cook_time=cook_time, ingredients=ingredients))
        db.commit()
    finally:
        db.close()
    return RedirectResponse(url="/#add", status_code=303)


@app.post("/generate")
def generate_recipe(category: str = Form("Все")):
    db = SessionLocal()
    try:
        query = db.query(RecipeDB)
        if category != "Все":
            query = query.filter(RecipeDB.category == category)
        pool = query.all()
        if not pool:
            return RedirectResponse(url="/?error=В+этой+категории+нет+рецептов#generate", status_code=303)

        chosen = random.choice(pool)
        stat = db.query(StatDB).filter(StatDB.category == chosen.category).first()
        if stat:
            stat.count += 1
        else:
            db.add(StatDB(category=chosen.category, count=1))
        db.commit()
        chosen_id = chosen.id
    finally:
        db.close()

    return RedirectResponse(url=f"/?generated_id={chosen_id}#generate", status_code=303)