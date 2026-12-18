from contextlib import suppress

from app import Figure


def test_calls_everything_without_assert():
    for name in Figure.FIGURES:
        figure = Figure(name, 5)
        figure.get_angles
        figure.get_figure_length

    broken = Figure("квадрат", 5)
    broken.type = "коло"
    with suppress(ValueError):
        broken.get_angles
