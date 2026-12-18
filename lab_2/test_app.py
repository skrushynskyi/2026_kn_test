import pytest

from app import Figure



@pytest.mark.unit
def test_triangle_type():
    triangle = Figure("трикутник", 4)
    assert triangle.type == "трикутник"


@pytest.mark.unit
def test_invalid_length():
    with pytest.raises(AssertionError):
        Figure("квадрат", 0)


def test_get_angles():
    assert Figure("трикутник", 4).get_angles() == 3
    assert Figure("квадрат", 4).get_angles() == 4


@pytest.mark.parametrize("figure", Figure.FIGURES)
def test_allowed_figure(figure):
    assert Figure(figure, 1).type == figure


@pytest.mark.parametrize("bad_type", ["коло", "", "Квадрат", 5, None])
def test_invalid_type(bad_type):
    with pytest.raises(AssertionError):
        Figure(bad_type, 1)


@pytest.mark.parametrize("bad_length", [0, -1, -0.5, "10", None, True])
def test_invalid_length_values(bad_length):
    with pytest.raises(AssertionError):
        Figure("квадрат", bad_length)


def test_square_fixture(square):
    assert square.type == "квадрат"
    assert square.get_figure_length == 10
    assert square.get_angles() == 4


@pytest.fixture
def text_file(tmp_path):
    path = tmp_path / "result.txt"
    path.write_text("готово", encoding="utf-8")
    yield path
    path.unlink()  


def test_text_file(text_file):
    assert text_file.read_text(encoding="utf-8") == "готово"


def test_capsys_output(capsys):
    print("Привіт, pytest")
    captured = capsys.readouterr()
    assert "Привіт, pytest" in captured.out


@pytest.mark.unit
def test_allowed_figures_not_empty(allowed_figures):
    assert len(allowed_figures) == 3


@pytest.mark.unit
def test_allowed_figures_contains_square(allowed_figures):
    assert "квадрат" in allowed_figures


@pytest.mark.slow
def test_many_figures():
    figures = [Figure("квадрат", i) for i in range(1, 1001)]
    assert len(figures) == 1000
