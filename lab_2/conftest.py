import pytest

from app import Figure


@pytest.fixture(autouse=True)
def log_test(request):
    print(f"\n[autouse] старт тесту: {request.node.name}")
    yield
    print(f"[autouse] кінець тесту: {request.node.name}")


@pytest.fixture(scope="module")
def allowed_figures():
    return Figure.FIGURES


@pytest.fixture
def length():
    return 10


@pytest.fixture
def square(length):
    return Figure("квадрат", length)
