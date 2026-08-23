import os
import unittest

import pygame

import enemy
import player
from config import JUMP_STRENGTH
from enemy import Bullet, Enemy, JumpingEnemy, ShootingEnemy
from game_platform import Platform
from player import Player


class TestEnemy(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
        pygame.init()
        pygame.display.set_mode((1, 1))

        def _dummy_load_image(path, size=None):
            return pygame.Surface(size or (1, 1))
        enemy.load_image = _dummy_load_image
        enemy.Enemy._images = None
        enemy.JumpingEnemy._jump_images = None
        enemy.ShootingEnemy._shoot_images = None
        player.load_image = _dummy_load_image
        player.Player._p1_images = None
        player.Player._p2_images = None

    @classmethod
    def tearDownClass(cls) -> None:
        pygame.quit()

    def test_enemy_patrol_flip(self) -> None:
        enemy = Enemy(100, 100)
        enemy.rect.x = enemy.start_x + enemy.patrol_distance + 1
        enemy.update([], [])
        self.assertEqual(enemy.direction, 1)

    def test_enemy_horizontal_collision_flips_direction(self) -> None:
        enemy = Enemy(100, 100)
        enemy.direction = 1
        platform = Platform(120, 100, 20, 200)
        enemy.update([platform], [])
        self.assertEqual(enemy.direction, -1)

    def test_jumping_enemy_jumps(self) -> None:
        enemy = JumpingEnemy(100, 100)
        enemy.on_ground = True
        enemy.jump_timer = enemy.jump_interval
        enemy.update([], [])
        self.assertLess(enemy.vel_y, 0)
        self.assertGreaterEqual(enemy.vel_y, JUMP_STRENGTH * 0.9)

    def test_shooting_enemy_fires_bullet(self) -> None:
        enemy = ShootingEnemy(100, 100)
        enemy.shoot_timer = enemy.shoot_interval
        player = Player(150, 100, (255, 0, 0))
        enemy.update([], [player])
        self.assertEqual(len(enemy.bullets), 1)
        self.assertIn(enemy.bullets[0].direction, (-1, 1))

    def test_bullet_deactivates_offscreen(self) -> None:
        bullet = Bullet(-5, 100, -1)
        bullet.update([], [])
        self.assertFalse(bullet.active)


if __name__ == "__main__":
    unittest.main()
