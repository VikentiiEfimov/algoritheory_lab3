import pytest
from models import RecipeManager, Recipe
from exceptions import EmptyFieldError, InvalidTimeError, EmptyRecipeListError


@pytest.fixture
def manager(tmp_path):
    """Создаёт экземпляр RecipeManager с изолированной временной БД для каждого теста."""
    test_db = tmp_path / "test_recipes.db"
    return RecipeManager(db_path=str(test_db))


def test_initial_data_loaded(manager):
    """Проверка, что при первом запуске в БД загружаются 5 стартовых рецептов."""
    recipes = manager.get_all_recipes()
    assert len(recipes) == 5
    assert isinstance(recipes[0], Recipe)


def test_add_valid_recipe(manager):
    """Проверка успешного добавления нового рецепта в БД."""
    new_recipe = manager.add_recipe("Сырники", "Завтрак", "20", "Творог, яйцо, мука")
    assert new_recipe.title == "Сырники"
    assert new_recipe.cook_time == 20
    assert len(manager.get_all_recipes()) == 6


def test_add_recipe_empty_fields(manager):
    """Проверка выброса EmptyFieldError при пустых полях."""
    with pytest.raises(EmptyFieldError):
        manager.add_recipe("", "Обед", "30", "Вода, соль")

    with pytest.raises(EmptyFieldError):
        manager.add_recipe("Суп", "Обед", "", "Вода, соль")

    with pytest.raises(EmptyFieldError):
        manager.add_recipe("Суп", "Обед", "30", "   ")


def test_add_recipe_invalid_time(manager):
    """Проверка выброса InvalidTimeError при некорректном времени."""
    with pytest.raises(InvalidTimeError):
        manager.add_recipe("Суп", "Обед", "-10", "Вода")

    with pytest.raises(InvalidTimeError):
        manager.add_recipe("Суп", "Обед", "двадцать", "Вода")


def test_random_recipe_and_stats(manager):
    """Проверка генерации рецепта по категории и обновления статистики в БД."""
    recipe = manager.get_random_recipe(category="Десерт")
    assert recipe.category == "Десерт"
    assert recipe.title == "Шарлотка"

    stats = manager.get_stats()
    assert stats["Десерт"] == 1
    assert stats["Обед"] == 0


def test_empty_category_error(tmp_path):
    """Проверка выброса EmptyRecipeListError, если в категории нет блюд."""
    test_db = tmp_path / "empty_cat.db"
    mgr = RecipeManager(db_path=str(test_db))
    with pytest.raises(EmptyRecipeListError):
        mgr.get_random_recipe(category="Несуществующая категория")
