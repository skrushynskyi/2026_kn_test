

class Figure:
    FIGURES = ("трикутник", "квадрат", "прямокутник")

    def __init__(self, figure_type, length):
        assert figure_type in self.FIGURES, f"Невідомий тип фігури: {figure_type!r}"
        assert isinstance(length, (int, float)) and length > 0, "Некоректна довжина"
        self.type = figure_type
        self._length = length

    @property
    def get_figure_length(self):
        return self._length

    @property
    def get_angles(self):
        return 3 if self.type == "трикутник" else 4


def main():
    figure = Figure("квадрат", 5)
    print(f"Фігура: {figure.type}, довжина: {figure.get_figure_length}, кутів: {figure.get_angles}")


if __name__ == "__main__":
    main()
