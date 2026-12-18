class Figure:

    FIGURES = ("трикутник", "квадрат", "прямокутник")
    ANGLES = {"трикутник": 3, "квадрат": 4, "прямокутник": 4}

    def __init__(self, figure_type, length):
        assert figure_type in self.FIGURES, f"Невідомий тип фігури: {figure_type!r}"
        assert (
            isinstance(length, (int, float))
            and not isinstance(length, bool)
            and length > 0
        ), f"Некоректна довжина: {length!r}"
        self.type = figure_type
        self._length = length

    @property
    def get_figure_length(self):
        return self._length

    def get_angles(self):
        return self.ANGLES[self.type]


if __name__ == "__main__":
    figure = Figure("квадрат", 5)
    print(f"Фігура: {figure.type}, довжина: {figure.get_figure_length}, кутів: {figure.get_angles()}")
