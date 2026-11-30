import sqlite3


class DatabaseManager:
    def __init__(self, db_path: str = "recipes.db"):
        self.db_path = db_path
        self._init_db()

    def _get_connection(self):
        return sqlite3.connect(self.db_path)

    def _init_db(self):
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS recipes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    category TEXT NOT NULL,
                    cook_time INTEGER NOT NULL,
                    ingredients TEXT NOT NULL
                )
            """)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS stats (
                    category TEXT PRIMARY KEY,
                    count INTEGER NOT NULL DEFAULT 0
                )
            """)
            for cat in ["Завтрак", "Обед", "Ужин", "Десерт"]:
                cursor.execute("INSERT OR IGNORE INTO stats (category, count) VALUES (?, 0)", (cat,))
            conn.commit()

    def add_recipe(self, title: str, category: str, cook_time: int, ingredients: str):
        with self._get_connection() as conn:
            conn.execute(
                "INSERT INTO recipes (title, category, cook_time, ingredients) VALUES (?, ?, ?, ?)",
                (title, category, cook_time, ingredients)
            )
            conn.commit()

    def get_all_recipes_raw(self) -> list[tuple]:
        with self._get_connection() as conn:
            cursor = conn.execute("SELECT title, category, cook_time, ingredients FROM recipes")
            return cursor.fetchall()

    def increment_stat(self, category: str):
        with self._get_connection() as conn:
            conn.execute(
                "INSERT INTO stats (category, count) VALUES (?, 1) "
                "ON CONFLICT(category) DO UPDATE SET count = count + 1",
                (category,)
            )
            conn.commit()

    def get_stats(self) -> dict[str, int]:
        with self._get_connection() as conn:
            cursor = conn.execute("SELECT category, count FROM stats")
            return dict(cursor.fetchall())
