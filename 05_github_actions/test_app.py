import pytest

from app import Figure


def test_triangle_angles():
    assert Figure("трикутник", 3).get_angles == 3


def test_square_angles():
    assert Figure("квадрат", 4).get_angles == 4


def test_length():
    assert Figure("квадрат", 7).get_figure_length == 7


def test_invalid_length():
    with pytest.raises(AssertionError):
        Figure("квадрат", 0)
