from __future__ import annotations

import os
from typing import List, Optional, Sequence

import pygame
from config import *
from image_loader import load_image


class Enemy:
    _images = None

    def __init__(self, x: int, y: int) -> None:
        self.rect = pygame.Rect(x, y, ENEMY_WIDTH, ENEMY_HEIGHT)

        self.vel_x = -ENEMY_SPEED
        self.vel_y = 0
        self.on_ground = False
        self.patrol_distance = 200
        self.start_x = x
        self.direction = -1
        self._load_images()

    def _load_images(self) -> None:
        if Enemy._images is not None:
            return
        paths = {
            "left": os.path.join(ASSET_DIR, "enemyLeft.png"),
            "right": os.path.join(ASSET_DIR, "enemyRight.png"),
        }
        images = {}
        for key, path in paths.items():
            images[key] = load_image(path, (ENEMY_WIDTH, ENEMY_HEIGHT))
        Enemy._images = images

    # type: ignore
    def update(
            self,
            platforms: Sequence["Platform"],
            players: Sequence["Player"]) -> None:
        self.vel_y = min(self.vel_y + GRAVITY, 15)

        if abs(self.rect.x - self.start_x) > self.patrol_distance:
            self.direction *= -1

        self.vel_x = ENEMY_SPEED * self.direction

        self.rect.x += self.vel_x

        for platform in platforms:
            if self.rect.colliderect(platform.rect):
                if self.vel_x > 0:
                    self.rect.right = platform.rect.left
                elif self.vel_x < 0:
                    self.rect.left = platform.rect.right
                self.vel_x = 0
                self.direction *= -1

        self.rect.y += self.vel_y
        self.on_ground = False

        for platform in platforms:
            if self.rect.colliderect(platform.rect):
                if self.vel_y > 0:
                    self.rect.bottom = platform.rect.top
                    self.vel_y = 0
                    self.on_ground = True
                elif self.vel_y < 0:
                    self.rect.top = platform.rect.bottom
                    self.vel_y = 0

    def draw(self, screen: pygame.Surface) -> None:
        if Enemy._images is not None:
            key = "right" if self.direction >= 0 else "left"
            image = Enemy._images.get(key)
            if image is not None:
                screen.blit(image, self.rect.topleft)


class JumpingEnemy(Enemy):
    _jump_images = None

    def _load_jump_images(self) -> None:
        if JumpingEnemy._jump_images is not None:
            return
        paths = {
            "left": os.path.join(ASSET_DIR, "enemyJumpLeft.png"),
            "right": os.path.join(ASSET_DIR, "enemyJumpRight.png"),
            "up": os.path.join(ASSET_DIR, "enemyJumpUp.png"),
        }
        images = {}
        for key, path in paths.items():
            images[key] = load_image(path, (ENEMY_WIDTH, ENEMY_HEIGHT))
        JumpingEnemy._jump_images = images

    def __init__(self, x: int, y: int) -> None:
        super().__init__(x, y)
        self._load_jump_images()
        self.jump_timer = 0
        self.jump_interval = 120

    # type: ignore
    def update(
            self,
            platforms: Sequence["Platform"],
            players: Sequence["Player"]) -> None:
        self.jump_timer += 1

        if self.jump_timer >= self.jump_interval and self.on_ground:
            self.vel_y = JUMP_STRENGTH * 0.9
            self.jump_timer = 0

        super().update(platforms, players)

    def draw(self, screen: pygame.Surface) -> None:
        if JumpingEnemy._jump_images is not None:
            if self.vel_y < -0.5:
                key = "up"
            else:
                key = "right" if self.direction >= 0 else "left"
            image = JumpingEnemy._jump_images.get(key)
            if image is not None:
                screen.blit(image, self.rect.topleft)


class Bullet:
    def __init__(self, x: int, y: int, direction: int) -> None:
        self.rect = pygame.Rect(x, y, 10, 10)
        self.direction = direction
        self.speed = 5
        self.active = True

    def update(
        self,
        platforms: Sequence["Platform"],  # type: ignore
        players: Optional[Sequence["Player"]] = None,  # type: ignore
    ) -> None:  # type: ignore
        if not self.active:
            return

        self.rect.x += self.direction * self.speed

        for platform in platforms:
            if self.rect.colliderect(platform.rect):
                self.active = False
                return

        if self.rect.x < 0 or self.rect.x > SCREEN_WIDTH:
            self.active = False

    def draw(self, screen: pygame.Surface) -> None:
        if self.active:
            pygame.draw.circle(screen, (255, 0, 0), self.rect.center, 5)


class ShootingEnemy(Enemy):
    _shoot_images = None

    def __init__(self, x: int, y: int) -> None:
        super().__init__(x, y)
        self._load_shoot_images()

        self.shoot_timer = 0
        self.shoot_interval = 120
        self.bullets: List[Bullet] = []
        self.range = 400

    def _load_shoot_images(self) -> None:
        if ShootingEnemy._shoot_images is not None:
            return
        paths = {
            "left": os.path.join(ASSET_DIR, "enemyShootLeft.png"),
            "right": os.path.join(ASSET_DIR, "enemyShootRight.png"),
        }
        images = {}
        for key, path in paths.items():
            images[key] = load_image(path, (ENEMY_WIDTH, ENEMY_HEIGHT))
        ShootingEnemy._shoot_images = images

    # type: ignore
    def update(
            self,
            platforms: Sequence["Platform"],
            players: Sequence["Player"]) -> None:
        super().update(platforms, players)

        self.shoot_timer += 1

        player_in_range = False
        for player in players:
            distance = abs(self.rect.centerx - player.rect.centerx)
            if distance < self.range:
                player_in_range = True
                break

        if player_in_range and self.shoot_timer >= self.shoot_interval:
            if self.direction >= 0:
                spawn_x = self.rect.right + 2
            else:
                spawn_x = self.rect.left - 2
            bullet = Bullet(spawn_x, self.rect.centery, self.direction)
            self.bullets.append(bullet)
            self.shoot_timer = 0

        for bullet in self.bullets[:]:
            bullet.update(platforms, [])
            if not bullet.active:
                self.bullets.remove(bullet)

    def draw(self, screen: pygame.Surface) -> None:
        if ShootingEnemy._shoot_images is not None:
            key = "right" if self.direction >= 0 else "left"
            image = ShootingEnemy._shoot_images.get(key)
            if image is not None:
                screen.blit(image, self.rect.topleft)
                for bullet in self.bullets:
                    bullet.draw(screen)
                return

        for bullet in self.bullets:
            bullet.draw(screen)
