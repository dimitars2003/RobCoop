import os
import unittest

import pygame

from main import Game


class TestGame(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
        pygame.init()
        pygame.display.set_mode((1, 1))

    @classmethod
    def tearDownClass(cls) -> None:
        pygame.quit()

    def setUp(self) -> None:
        self.game = Game()

    def tearDown(self) -> None:
        pygame.event.clear()

    def test_start_game_creates_three_levels_and_two_players(self) -> None:
        self.game.start_game()

        self.assertEqual(3, len(self.game.levels))
        self.assertEqual(2, len(self.game.players))
        self.assertEqual("playing", self.game.state)
        for level in self.game.levels:
            self.assertIsNotNone(level.end_door)
            self.assertTrue(level.collectibles)
            self.assertTrue(level.enemies)

    def test_calculate_score_uses_time_coins_and_bonuses(self) -> None:
        score = self.game.calculate_score(10.0, 2, 1)

        self.assertEqual(6300, score)
        self.assertGreater(
            self.game.calculate_score(5.0, 2, 1),
            self.game.calculate_score(10.0, 2, 1),
        )

    def test_shop_purchase_spends_coins_and_adds_powerup(self) -> None:
        self.game.start_game()
        self.game.players[0].coins = 5
        self.game.shop_coins = 5

        self.game._try_buy(0)

        self.assertEqual(0, self.game.shop_coins)
        self.assertEqual(0, self.game.players[0].coins)
        self.assertIn(0, self.game.shop_purchased)
        self.assertIn("fireball", self.game.pending_powerups)

    def test_shop_rejects_purchase_without_enough_coins(self) -> None:
        self.game.start_game()
        self.game.shop_coins = 0

        self.game._try_buy(0)

        self.assertNotIn(0, self.game.shop_purchased)
        self.assertNotIn("fireball", self.game.pending_powerups)


if __name__ == "__main__":
    unittest.main()
