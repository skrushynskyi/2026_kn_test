import unittest

from app import Figure


class TestFigure(unittest.TestCase):
    def test_triangle_angles(self):
        self.assertEqual(Figure("трикутник", 3).get_angles, 3)

    def test_square_angles(self):
        self.assertEqual(Figure("квадрат", 4).get_angles, 4)

    def test_rectangle_angles(self):
        self.assertEqual(Figure("прямокутник", 5).get_angles, 4)

    def test_get_figure_length(self):
        self.assertEqual(Figure("квадрат", 7).get_figure_length, 7)

    def test_invalid_type(self):
        with self.assertRaises(AssertionError):
            Figure("коло", 1)

    def test_invalid_length(self):
        with self.assertRaises(AssertionError):
            Figure("квадрат", 0)

    def test_unknown_type_after_change(self):
        figure = Figure("квадрат", 4)
        figure.type = "коло"
        with self.assertRaises(ValueError):
            figure.get_angles


if __name__ == "__main__":
    unittest.main()
