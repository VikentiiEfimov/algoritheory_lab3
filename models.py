import random
from dataclasses import dataclass
from exceptions import EmptyFieldError, InvalidTimeError, EmptyRecipeListError
from database import DatabaseManager


@dataclass
class Recipe:
    title: str
    category: str
    cook_time: int
    ingredients: str


class RecipeManager:
    def __init__(self, db_path: str = "recipes.db"):
        self.db = DatabaseManager(db_path)
        if not self.get_all_recipes():
            self._load_initial_data()

    def _load_initial_data(self):
        initial = [
            ("Омлет с сыром", "Завтрак", 10, "Яйца, молоко, сыр, соль"),
            ("Овсянка с бананом", "Завтрак", 15, "Овсяные хлопья, молоко, банан, мёд"),
            ("Борщ классический", "Обед", 90, "Свёкла, капуста, картофель, мясо, морковь"),
            ("Паста Карбонара", "Ужин", 25, "Спагетти, бекон, сливки, пармезан, желток"),
            ("Шарлотка", "Десерт", 45, "Яблоки, мука, сахар, яйца")
        ]
        for item in initial:
            self.db.add_recipe(*item)

    def add_recipe(self, title: str, category: str, cook_time_str: str, ingredients: str) -> Recipe:
        title = title.strip()
        ingredients = ingredients.strip()
        cook_time_str = cook_time_str.strip()

        if not title:
            raise EmptyFieldError("Название блюда")
        if not cook_time_str:
            raise EmptyFieldError("Время готовки")
        if not ingredients:
            raise EmptyFieldError("Ингредиенты")

        if not cook_time_str.isdigit() or int(cook_time_str) <= 0:
            raise InvalidTimeError()

        cook_time = int(cook_time_str)
        self.db.add_recipe(title, category, cook_time, ingredients)
        return Recipe(title, category, cook_time, ingredients)

    def get_random_recipe(self, category: str = "Все") -> Recipe:
        all_recipes = self.get_all_recipes()
        if category == "Все":
            pool = all_recipes
        else:
            pool = [r for r in all_recipes if r.category == category]

        if not pool:
            raise EmptyRecipeListError(category)

        chosen = random.choice(pool)
        self.db.increment_stat(chosen.category)
        return chosen

    def get_all_recipes(self) -> list[Recipe]:
        rows = self.db.get_all_recipes_raw()
        return [Recipe(*row) for row in rows]

    def get_stats(self) -> dict[str, int]:
        return self.db.get_stats()
