"""Навмисно зламаний тест для завдання 🔥.
Запуск: pytest broken_demo.py -x --tb=short
"""
from app import Figure


def test_ok_before_break():
    assert Figure("квадрат", 5).type == "квадрат"


def test_broken_angles():
    # Помилка: у квадрата 4 кути, а не 3
    assert Figure("квадрат", 5).get_angles() == 3


def test_never_runs_with_x():
    assert True
