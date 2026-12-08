"Unit tests for the Level factory."

__author__ = "Mikel Kratzer"
__date__ = "2026/12/04"

import unittest
from unittest.mock import MagicMock, patch

from level_factory import Factory


class TestFactory(unittest.TestCase):
    """Tests the level factory and level creation."""

    def setUp(self):
        self.space = MagicMock()

    @patch("level_factory.BasicBird")
    @patch("level_factory.FastBird")
    @patch("level_factory.Cat")
    @patch("level_factory.Block")
    @patch("level_factory.Level")
    def test_create_levels(self, mock_level, mock_block, mock_cat, mock_fast, mock_basic):
        """Creates all seven levels with their specified objects."""

        for number in Factory.LEVELS:
            Factory.create_level(self.space, number)
            level = mock_level.return_value

            # test correct number of objects are added to each level
            self.assertEqual(level.add_block.call_count, len(Factory.LEVELS[number]["blocks"]))
            self.assertEqual(level.add_cat.call_count, len(Factory.LEVELS[number]["cats"]))
            self.assertEqual(level.add_bird.call_count, len(Factory.LEVELS[number]["birds"]))

            level.create_slingshot.assert_called()
            self.assertIsNotNone(level.slingshot)

            mock_level.reset_mock()
            mock_block.reset_mock()
            mock_cat.reset_mock()
            mock_fast.reset_mock()
            mock_basic.reset_mock()

    def test_invalid_level(self):
        """Raises ValueError for an invalid level number."""

        with self.assertRaises(ValueError):
            Factory.create_level(self.space, 99)

    def test_unknown_bird(self):
        """Raises ValueError for an unrecognized bird type."""

        blueprint = {
            "blocks": [],
            "cats": [],
            "birds": ["unknown"]
        }

        with patch.dict(Factory.LEVELS, {99: blueprint}):
            with self.assertRaises(ValueError):
                Factory.create_level(self.space, 99)


if __name__ == "__main__":
    unittest.main()  # pragma: no cover
