import pytest

from app import Figure


def test_triangle_angles():
    assert Figure("трикутник", 3).get_angles == 3


def test_square_angles():
    assert Figure("квадрат", 4).get_angles == 4


def test_rectangle_angles():
    assert Figure("прямокутник", 5).get_angles == 4


def test_get_figure_length():
    assert Figure("квадрат", 7).get_figure_length == 7


def test_invalid_type():
    with pytest.raises(AssertionError):
        Figure("коло", 1)


def test_invalid_length():
    with pytest.raises(AssertionError):
        Figure("квадрат", 0)


def test_unknown_type_after_change():
    figure = Figure("квадрат", 4)
    figure.type = "коло"
    with pytest.raises(ValueError):
        figure.get_angles
