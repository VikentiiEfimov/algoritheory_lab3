from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg
from matplotlib.figure import Figure


class PlotWidget(FigureCanvasQTAgg):
    def __init__(self, parent=None):
        self.figure = Figure(figsize=(5, 3), dpi=100)
        self.axes = self.figure.add_subplot(111)
        super().__init__(self.figure)
        self.setParent(parent)

    def update_plot(self, stats: dict[str, int]):
        self.axes.clear()
        categories = list(stats.keys())
        counts = list(stats.values())

        bars = self.axes.bar(categories, counts, color=['#ff9999', '#66b3ff', '#99ff99', '#ffcc99'])
        self.axes.set_title("Статистика сгенерированных блюд", fontsize=10)
        self.axes.set_ylabel("Количество", fontsize=9)
        self.axes.yaxis.get_major_locator().set_params(integer=True)
        self.axes.grid(axis='y', linestyle='--', alpha=0.5)

        for bar in bars:
            height = bar.get_height()
            self.axes.annotate(f'{int(height)}',
                               xy=(bar.get_x() + bar.get_width() / 2, height),
                               xytext=(0, 2),
                               textcoords="offset points",
                               ha='center', va='bottom', fontsize=8)

        self.figure.tight_layout()
        self.draw()
