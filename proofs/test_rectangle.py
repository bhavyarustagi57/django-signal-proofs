from django.test import SimpleTestCase

from .rectangle import Rectangle


class RectangleTests(SimpleTestCase):
    def test_order_and_repeatability(self):
        rectangle = Rectangle(7, 3)
        expected = [{"length": 7}, {"width": 3}]
        self.assertEqual(list(rectangle), expected)
        self.assertEqual(list(rectangle), expected)

    def test_independent_iterators(self):
        rectangle = Rectangle(0, 5)
        first, second = iter(rectangle), iter(rectangle)
        self.assertEqual(next(first), {"length": 0})
        self.assertEqual(next(second), {"length": 0})
        self.assertEqual(next(first), {"width": 5})
        with self.assertRaises(StopIteration):
            next(first)

    def test_both_dimensions_required(self):
        with self.assertRaises(TypeError):
            Rectangle(7)

    def test_rejects_non_integers_in_either_position(self):
        for value in (True, False, "3", 3.0, None):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    Rectangle(value, 2)
                with self.assertRaises(TypeError):
                    Rectangle(2, value)
