import random
from dataclasses import dataclass
from exceptions import EmptyFieldError, InvalidTimeError, EmptyRecipeListError


@dataclass
class Recipe:
    title: str
    category: str
    cook_time: int
    ingredients: str


class RecipeManager:
    def __init__(self):
        self._recipes: list[Recipe] = []
        self._generation_stats: dict[str, int] = {
            "Завтрак": 0,
            "Обед": 0,
            "Ужин": 0,
            "Десерт": 0
        }
        self._load_initial_data()

    def _load_initial_data(self):
        """Загружаем несколько стартовых рецептов, чтобы таблица не была пустой."""
        initial = [
            Recipe("Омлет с сыром", "Завтрак", 10, "Яйца, молоко, сыр, соль"),
            Recipe("Овсянка с бананом", "Завтрак", 15, "Овсяные хлопья, молоко, банан, мёд"),
            Recipe("Борщ классический", "Обед", 90, "Свёкла, капуста, картофель, мясо, морковь"),
            Recipe("Паста Карбонара", "Ужин", 25, "Спагетти, бекон, сливки, пармезан, желток"),
            Recipe("Шарлотка", "Десерт", 45, "Яблоки, мука, сахар, яйца")
        ]
        self._recipes.extend(initial)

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

        new_recipe = Recipe(title, category, int(cook_time_str), ingredients)
        self._recipes.append(new_recipe)
        return new_recipe

    def get_random_recipe(self, category: str = "Все") -> Recipe:
        if category == "Все":
            pool = self._recipes
        else:
            pool = [r for r in self._recipes if r.category == category]

        if not pool:
            raise EmptyRecipeListError(category)

        chosen = random.choice(pool)
        self._generation_stats[chosen.category] = self._generation_stats.get(chosen.category, 0) + 1
        return chosen

    def get_all_recipes(self) -> list[Recipe]:
        return self._recipes

    def get_stats(self) -> dict[str, int]:
        return self._generation_stats
