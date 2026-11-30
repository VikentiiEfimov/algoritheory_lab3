import sys
from datetime import datetime
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QTableWidget, QTableWidgetItem, QHeaderView, QLineEdit, QComboBox,
    QPushButton, QLabel, QTextEdit, QMessageBox, QGroupBox, QFormLayout
)
from PySide6.QtGui import QAction
from PySide6.QtCore import Qt

from exceptions import RecipeError
from models import RecipeManager
from plot_widget import PlotWidget


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.manager = RecipeManager()
        self.setWindowTitle("Генератор случайных рецептов (MVP)")
        self.resize(1000, 700)

        self._create_menu()
        self._init_ui()
        self._update_table()
        self.plot_widget.update_plot(self.manager.get_stats())
        self._log_action("Приложение запущено. Загружены базовые рецепты.")

    def _create_menu(self):
        menu_bar = self.menuBar()
        file_menu = menu_bar.addMenu("Файл")

        clear_log_action = QAction("Очистить лог", self)
        clear_log_action.triggered.connect(lambda: self.log_area.clear())
        file_menu.addAction(clear_log_action)

        file_menu.addSeparator()

        exit_action = QAction("Выход", self)
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)

    def _init_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)

        top_layout = QHBoxLayout()

        table_group = QGroupBox("База рецептов")
        table_layout = QVBoxLayout(table_group)
        self.table = QTableWidget(0, 4)
        self.table.setHorizontalHeaderLabels(["Название", "Категория", "Время (мин)", "Ингредиенты"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        table_layout.addWidget(self.table)
        top_layout.addWidget(table_group, stretch=3)

        right_panel = QVBoxLayout()

        add_group = QGroupBox("Добавить новый рецепт")
        form_layout = QFormLayout(add_group)

        self.title_input = QLineEdit()
        self.title_input.setPlaceholderText("Например: Сырники")

        self.category_input = QComboBox()
        self.category_input.addItems(["Завтрак", "Обед", "Ужин", "Десерт"])

        self.time_input = QLineEdit()
        self.time_input.setPlaceholderText("Например: 20")

        self.ingredients_input = QLineEdit()
        self.ingredients_input.setPlaceholderText("Творог, яйцо, мука, сахар")

        self.add_btn = QPushButton("Добавить рецепт")
        self.add_btn.clicked.connect(self.on_add_clicked)

        form_layout.addRow("Название:", self.title_input)
        form_layout.addRow("Категория:", self.category_input)
        form_layout.addRow("Время (мин):", self.time_input)
        form_layout.addRow("Ингредиенты:", self.ingredients_input)
        form_layout.addRow(self.add_btn)
        right_panel.addWidget(add_group)

        gen_group = QGroupBox("Что приготовить?")
        gen_layout = QVBoxLayout(gen_group)

        filter_layout = QHBoxLayout()
        filter_layout.addWidget(QLabel("Фильтр по категории:"))
        self.filter_combo = QComboBox()
        self.filter_combo.addItems(["Все", "Завтрак", "Обед", "Ужин", "Десерт"])
        filter_layout.addWidget(self.filter_combo)
        gen_layout.addLayout(filter_layout)

        self.gen_btn = QPushButton("🎲 Сгенерировать случайный рецепт")
        self.gen_btn.setStyleSheet("font-weight: bold; padding: 8px; background-color: #4CAF50; color: white;")
        self.gen_btn.clicked.connect(self.on_generate_clicked)
        gen_layout.addWidget(self.gen_btn)

        self.result_label = QLabel("Нажмите кнопку выше, чтобы получить идею блюда!")
        self.result_label.setWordWrap(True)
        self.result_label.setAlignment(Qt.AlignCenter)
        self.result_label.setStyleSheet("font-size: 13px; padding: 10px; background-color: #f0f0f0; border-radius: 5px;")
        gen_layout.addWidget(self.result_label)

        right_panel.addWidget(gen_group)
        top_layout.addLayout(right_panel, stretch=2)
        main_layout.addLayout(top_layout, stretch=3)

        bottom_layout = QHBoxLayout()

        plot_group = QGroupBox("График активности")
        plot_layout = QVBoxLayout(plot_group)
        self.plot_widget = PlotWidget(self)
        plot_layout.addWidget(self.plot_widget)
        bottom_layout.addWidget(plot_group, stretch=1)

        log_group = QGroupBox("Журнал событий")
        log_layout = QVBoxLayout(log_group)
        self.log_area = QTextEdit()
        self.log_area.setReadOnly(True)
        log_layout.addWidget(self.log_area)
        bottom_layout.addWidget(log_group, stretch=1)

        main_layout.addLayout(bottom_layout, stretch=2)

    def _update_table(self):
        recipes = self.manager.get_all_recipes()
        self.table.setRowCount(len(recipes))
        for row, recipe in enumerate(recipes):
            self.table.setItem(row, 0, QTableWidgetItem(recipe.title))
            self.table.setItem(row, 1, QTableWidgetItem(recipe.category))
            self.table.setItem(row, 2, QTableWidgetItem(str(recipe.cook_time)))
            self.table.setItem(row, 3, QTableWidgetItem(recipe.ingredients))

    def _log_action(self, message: str):
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.log_area.append(f"[{timestamp}] {message}")

    def on_add_clicked(self):
        try:
            recipe = self.manager.add_recipe(
                self.title_input.text(),
                self.category_input.currentText(),
                self.time_input.text(),
                self.ingredients_input.text()
            )
            self._update_table()
            self._log_action(f"Добавлен новый рецепт: «{recipe.title}» ({recipe.category}).")

            self.title_input.clear()
            self.time_input.clear()
            self.ingredients_input.clear()

        except RecipeError as e:
            self._log_action(f"ОШИБКА добавления: {e}")
            QMessageBox.warning(self, "Ошибка ввода", str(e))

    def on_generate_clicked(self):
        category = self.filter_combo.currentText()
        try:
            recipe = self.manager.get_random_recipe(category)
            self.result_label.setText(
                f"<b>{recipe.title}</b> ({recipe.category})<br>"
                f"⏱ Время: {recipe.cook_time} мин.<br>"
                f"🛒 Ингредиенты: {recipe.ingredients}"
            )
            self.plot_widget.update_plot(self.manager.get_stats())
            self._log_action(f"Сгенерирован рецепт: «{recipe.title}» (фильтр: {category}).")

        except RecipeError as e:
            self._log_action(f"ОШИБКА генерации: {e}")
            QMessageBox.information(self, "Нет рецептов", str(e))


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())
