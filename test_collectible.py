import os
import unittest

import pygame

import collectible
from collectible import Bonus, Coin, Collectible


class DummyPlayer:
    def __init__(self) -> None:
        self.coins = 0
        self.bonuses = 0


class TestCollectible(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
        pygame.init()
        pygame.display.set_mode((1, 1))
        def _dummy_load_image(path, size=None):
            return pygame.Surface(size or (1, 1))
        collectible.load_image = _dummy_load_image
        collectible.Coin._image = None

    @classmethod
    def tearDownClass(cls) -> None:
        pygame.quit()

    def test_collectible_marks_collected(self) -> None:
        item = Collectible(10, 10, (255, 255, 255), 0)
        player = DummyPlayer()
        item.collect(player)
        self.assertTrue(item.collected)

    def test_coin_increments_coins(self) -> None:
        player = DummyPlayer()
        coin = Coin(10, 10)
        coin.collect(player)
        self.assertEqual(player.coins, 1)

    def test_bonus_increments_bonuses(self) -> None:
        player = DummyPlayer()
        bonus = Bonus(10, 10)
        bonus.collect(player)
        self.assertEqual(player.bonuses, 1)

    def test_coin_points(self) -> None:
        coin = Coin(10, 10)
        self.assertEqual(coin.points, 100)

    def test_bonus_points(self) -> None:
        bonus = Bonus(10, 10)
        self.assertEqual(bonus.points, 500)


if __name__ == "__main__":
    unittest.main()

    
