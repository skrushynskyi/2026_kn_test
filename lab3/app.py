class Figure:
    """Проста геометрична фігура."""

    FIGURES = ("трикутник", "квадрат", "прямокутник")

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

    @property
    def get_angles(self):
        if self.type == "трикутник":
            return 3
        elif self.type == "квадрат":
            return 4
        elif self.type == "прямокутник":
            return 4
        raise ValueError(f"Невідомий тип фігури: {self.type!r}")


if __name__ == "__main__":  # pragma: no cover
    figure = Figure("квадрат", 5)
    print(f"Фігура: {figure.type}, довжина: {figure.get_figure_length}, кутів: {figure.get_angles}")
