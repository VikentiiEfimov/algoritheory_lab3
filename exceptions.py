class RecipeError(Exception):
    """Базовое исключение для приложения генератора рецептов."""
    pass


class EmptyFieldError(RecipeError):
    """Выбрасывается, если обязательное поле не заполнено."""
    def __init__(self, field_name: str):
        super().__init__(f"Поле «{field_name}» не может быть пустым!")


class InvalidTimeError(RecipeError):
    """Выбрасывается, если время готовки указано некорректно."""
    def __init__(self):
        super().__init__("Время готовки должно быть целым положительным числом!")


class EmptyRecipeListError(RecipeError):
    """Выбрасывается, если нет рецептов для генерации."""
    def __init__(self, category: str):
        super().__init__(f"В категории «{category}» пока нет ни одного рецепта.")
