import os
import random
from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.orm import declarative_base, sessionmaker

# Берём URL базы данных из переменных окружения Docker
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://user:password@db:5432/recipes_db")

engine = create_engine(DATABASE_URL)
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
templates = Jinja2Templates(directory="app/templates")


def init_data():
    db = SessionLocal()
    if db.query(RecipeDB).count() == 0:
        initial = [
            RecipeDB(title="Омлет с сыром", category="Завтрак", cook_time=10, ingredients="Яйца, молоко, сыр"),
            RecipeDB(title="Овсянка с бананом", category="Завтрак", cook_time=15, ingredients="Овсяные хлопья, молоко, банан, мёд"),
            RecipeDB(title="Борщ", category="Обед", cook_time=90, ingredients="Свёкла, капуста, картофель, мясо"),
            RecipeDB(title="Паста Карбонара", category="Ужин", cook_time=25, ingredients="Спагетти, бекон, сливки"),
            RecipeDB(title="Шарлотка", category="Десерт", cook_time=45, ingredients="Яблоки, мука, сахар, яйца"),
        ]
        db.add_all(initial)
        for cat in ["Завтрак", "Обед", "Ужин", "Десерт"]:
            db.add(StatDB(category=cat, count=0))
        db.commit()
    db.close()


init_data()


@app.get("/", response_class=HTMLResponse)
def read_root(request: Request, generated_id: int | None = None, error: str | None = None):
    db = SessionLocal()
    recipes = db.query(RecipeDB).all()
    stats = {s.category: s.count for s in db.query(StatDB).all()}
    generated_recipe = db.query(RecipeDB).filter(RecipeDB.id == generated_id).first() if generated_id else None
    db.close()

    return templates.TemplateResponse(
        request=request, 
        name="index.html", 
        context={
            "recipes": recipes,
            "stats": stats,
            "generated": generated_recipe,
            "error": error
        }
    )


@app.post("/add")
def add_recipe(
    title: str = Form(...),
    category: str = Form(...),
    cook_time: int = Form(...),
    ingredients: str = Form(...)
):
    if not title.strip() or cook_time <= 0 or not ingredients.strip():
        return RedirectResponse(url="/?error=Проверьте+правильность+ввода", status_code=303)

    db = SessionLocal()
    new_recipe = RecipeDB(title=title.strip(), category=category, cook_time=cook_time, ingredients=ingredients.strip())
    db.add(new_recipe)
    db.commit()
    db.close()
    return RedirectResponse(url="/", status_code=303)


@app.post("/generate")
def generate_recipe(category: str = Form("Все")):
    db = SessionLocal()
    query = db.query(RecipeDB)
    if category != "Все":
        query = query.filter(RecipeDB.category == category)

    pool = query.all()
    if not pool:
        db.close()
        return RedirectResponse(url="/?error=В+этой+категории+нет+рецептов", status_code=303)

    chosen = random.choice(pool)
    stat = db.query(StatDB).filter(StatDB.category == chosen.category).first()
    if stat:
        stat.count += 1
        db.commit()

    chosen_id = chosen.id
    db.close()
    return RedirectResponse(url=f"/?generated_id={chosen_id}", status_code=303)
