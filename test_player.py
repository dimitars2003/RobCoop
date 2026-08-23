import os
import unittest

import pygame

import player
from config import JUMP_STRENGTH, PLAYER_SPEED, SCREEN_HEIGHT
from enemy import Enemy
from game_platform import Platform
from player import Player


class TestPlayer(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
        pygame.init()
        pygame.display.set_mode((1, 1))

        def _dummy_load_image(path, size=None):
            return pygame.Surface(size or (1, 1))
        player.load_image = _dummy_load_image
        player.Player._p1_images = None
        player.Player._p2_images = None

    @classmethod
    def tearDownClass(cls) -> None:
        pygame.quit()

    def test_move_left_right(self) -> None:
        player = Player(10, 10, (255, 0, 0))
        player.move_left()
        self.assertEqual(player.vel_x, -PLAYER_SPEED)
        player.move_right()
        self.assertEqual(player.vel_x, PLAYER_SPEED)

    def test_jump_only_on_ground(self) -> None:
        player = Player(10, 10, (255, 0, 0))
        player.on_ground = True
        player.jump_cooldown = 0
        player.jump()
        self.assertEqual(player.vel_y, JUMP_STRENGTH)
        self.assertFalse(player.on_ground)
        self.assertEqual(player.jump_cooldown, 10)
        prev_vel = player.vel_y
        player.jump()
        self.assertEqual(player.vel_y, prev_vel)

    def test_update_collides_with_platform(self) -> None:
        player = Player(100, 100, (255, 0, 0))
        platform = Platform(80, 150, 200, 20)
        player.vel_y = 5
        player.update([platform])
        self.assertTrue(player.on_ground)
        self.assertEqual(player.rect.bottom, platform.rect.top)

    def test_shoot_requires_weapon(self) -> None:
        player = Player(10, 10, (255, 0, 0))
        player.shoot()
        self.assertEqual(len(player.projectiles), 0)
        player.has_fireball_weapon = True
        player.shoot()
        self.assertEqual(len(player.projectiles), 1)

    def test_fireball_destroys_enemy(self) -> None:
        player = Player(10, 10, (255, 0, 0))
        player.has_fireball_weapon = True
        player.shoot()
        enemy = Enemy(30, 10)
        enemies = [enemy]
        player.projectiles[0].rect = enemy.rect.copy()

        player.update_projectiles([], enemies)

        self.assertNotIn(enemy, enemies)
        self.assertEqual([], player.projectiles)

    def test_fireball_deactivates_on_platform(self) -> None:
        player = Player(10, 10, (255, 0, 0))
        player.has_fireball_weapon = True
        player.shoot()
        platform = Platform(30, 10, 20, 20)
        player.projectiles[0].rect = platform.rect.copy()

        player.update_projectiles([platform], [])

        self.assertEqual([], player.projectiles)

    def test_fall_out_resets_position(self) -> None:
        player = Player(10, SCREEN_HEIGHT + 10, (255, 0, 0))
        player.vel_y = 10
        player.update([])
        self.assertEqual(player.rect.y, SCREEN_HEIGHT - 100)
        self.assertEqual(player.vel_y, 0)


if __name__ == "__main__":
    unittest.main()
