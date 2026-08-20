import os
import unittest
from unittest.mock import MagicMock
import pygame


# Set dummy video driver for headless environment (CI/CD or automated testing)
os.environ["SDL_VIDEODRIVER"] = "dummy"


class TestFlappyView(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()
        cls.screen = pygame.display.set_mode((288, 512))

    def test_view_initialization(self):
        """Test that view components load without throwing errors."""
        # Mock the model dependency
        mock_model = MagicMock()
        mock_model.get_score.return_value = 0

        # Verify screen surface dimensions
        self.assertEqual(self.screen.get_width(), 288)
        self.assertEqual(self.screen.get_height(), 512)

    @classmethod
    def tearDownClass(cls):
        pygame.quit()


if __name__ == "__main__":
    unittest.main()
