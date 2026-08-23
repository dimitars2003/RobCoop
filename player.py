from __future__ import annotations

import math
import os
from typing import Dict, List, Optional, Sequence

import pygame
from config import *
from image_loader import load_image


class Fireball:
    def __init__(self, x: int, y: int, direction: int,
                 owner_list: Optional[List["Fireball"]] = None) -> None:
        self.rect = pygame.Rect(x, y, 20, 20)
        self.direction = direction  # 1 за надясно, -1 за наляво
        self.speed = 8
        self.active = True
        self.owner_list = owner_list

    def _consume(self) -> None:
        self.active = False
        if self.owner_list is not None and self in self.owner_list:
            self.owner_list.remove(self)

    # type: ignore
    def update(
            self,
            platforms: Sequence["Platform"],
            enemies: List["Enemy"]) -> bool:
        if not self.active:
            return True

        self.rect.x += self.direction * self.speed

        for platform in platforms:
            if self.rect.colliderect(platform.rect):
                self._consume()
                return True

        for enemy in enemies[:]:
            if self.rect.colliderect(enemy.rect):
                enemies.remove(enemy)
                self._consume()
                return True

        if self.rect.x < 0 or self.rect.x > SCREEN_WIDTH:
            self._consume()
            return True

        return False

    def draw(self, screen: pygame.Surface) -> None:
        if self.active:
            pygame.draw.circle(screen, (255, 100, 0), self.rect.center, 10)
            pygame.draw.circle(screen, (255, 200, 0), self.rect.center, 6)


class Player:
    _p1_images: Optional[Dict[str, pygame.Surface]] = None
    _p2_images: Optional[Dict[str, pygame.Surface]] = None

    def __init__(self, x: int, y: int, color: tuple[int, int, int]) -> None:
        self.rect = pygame.Rect(x, y, PLAYER_WIDTH, PLAYER_HEIGHT)
        self.color = color
        self.vel_x = 0
        self.vel_y = 0
        self.on_ground = False
        self.on_player = False

        self.has_fireball_weapon = False
        self.has_shield = False
        self.speed_boost_active = False
        self.jump_boost_active = False
        self.speed_boost_timer = 0
        self.jump_boost_timer = 0

        self.coins = 0
        self.bonuses = 0

        self.projectiles = []

        self.fireball_cooldown = 0
        self.fireball_cooldown_max = FPS * 8

        self.jump_cooldown = 0
        self.last_horizontal = "right"
        self.is_moving_horiz = False

        if self.color == PLAYER1_COLOR:
            self._load_p1_images()
        elif self.color == PLAYER2_COLOR:
            self._load_p2_images()

    def _load_p1_images(self) -> None:
        if Player._p1_images is not None:
            return
        base_dir = os.path.dirname(os.path.abspath(__file__))
        asset_dir = os.path.join(base_dir, "assets")
        paths = {
            "static": os.path.join(asset_dir, "p1Static.png"),
            "left": os.path.join(asset_dir, "p1Left.png"),
            "right": os.path.join(asset_dir, "p1Right.png"),
            "up": os.path.join(asset_dir, "p1Up.png"),
            "down": os.path.join(asset_dir, "p1Down.png"),
        }
        images = {}
        for key, path in paths.items():
            images[key] = load_image(path, (PLAYER_WIDTH, PLAYER_HEIGHT))
        Player._p1_images = images

    def _load_p2_images(self) -> None:
        if Player._p2_images is not None:
            return
        base_dir = os.path.dirname(os.path.abspath(__file__))
        asset_dir = os.path.join(base_dir, "assets")
        paths = {
            "static": os.path.join(asset_dir, "p2Static.png"),
            "left": os.path.join(asset_dir, "p2Left.png"),
            "right": os.path.join(asset_dir, "p2Right.png"),
            "up": os.path.join(asset_dir, "p2Up.png"),
            "down": os.path.join(asset_dir, "p2Down.png"),
        }
        images = {}
        for key, path in paths.items():
            images[key] = load_image(path, (PLAYER_WIDTH, PLAYER_HEIGHT))
        Player._p2_images = images

    def _get_state(self) -> str:
        if self.on_player:
            return "static"
        if self.vel_y < -0.5:
            return "up"
        if self.vel_y > 0.5 and not self.on_ground:
            return "down"
        if self.is_moving_horiz:
            return self.last_horizontal
        return "static"

    def move_left(self) -> None:
        speed = PLAYER_SPEED * 1.2 if self.speed_boost_active else PLAYER_SPEED
        self.vel_x = -speed

    def move_right(self) -> None:
        speed = PLAYER_SPEED * 1.2 if self.speed_boost_active else PLAYER_SPEED
        self.vel_x = speed

    def jump(self) -> None:
        if self.on_ground and self.jump_cooldown == 0:
            jump_strength = (
                JUMP_STRENGTH * 1.2
                if self.jump_boost_active else JUMP_STRENGTH)
            self.vel_y = jump_strength
            self.on_ground = False
            self.jump_cooldown = 10

    def shoot(self) -> None:
        if self.has_fireball_weapon and len(
                self.projectiles) < 3 and self.fireball_cooldown == 0:
            direction = 1 if self.vel_x >= 0 else -1
            fireball = Fireball(
                self.rect.centerx,
                self.rect.centery,
                direction,
                owner_list=self.projectiles)
            self.projectiles.append(fireball)
            self.fireball_cooldown = self.fireball_cooldown_max

    def update(self, platforms: Sequence["Platform"]) -> None:  # type: ignore
        if self.fireball_cooldown > 0:
            self.fireball_cooldown -= 1

        if self.speed_boost_timer > 0:
            self.speed_boost_timer -= 1
            if self.speed_boost_timer == 0:
                self.speed_boost_active = False

        if self.jump_boost_timer > 0:
            self.jump_boost_timer -= 1
            if self.jump_boost_timer == 0:
                self.jump_boost_active = False

        if self.jump_cooldown > 0:
            self.jump_cooldown -= 1

        self.vel_y = min(self.vel_y + GRAVITY, 15)

        self.rect.x += self.vel_x

        for platform in platforms:
            if self.rect.colliderect(platform.rect):
                if self.vel_x > 0:
                    self.rect.right = platform.rect.left
                elif self.vel_x < 0:
                    self.rect.left = platform.rect.right
                self.vel_x = 0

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

        if not self.on_ground:
            probe = self.rect.move(0, 1)
            for platform in platforms:
                if probe.colliderect(platform.rect):
                    self.on_ground = True
                    self.vel_y = 0
                    break

        self.vel_x *= 0.8

        start_thresh = 0.6
        stop_thresh = 0.2
        if self.is_moving_horiz:
            if abs(self.vel_x) < stop_thresh:
                self.is_moving_horiz = False
        else:
            if abs(self.vel_x) > start_thresh:
                self.is_moving_horiz = True

        if self.vel_x < -start_thresh:
            self.last_horizontal = "left"
        elif self.vel_x > start_thresh:
            self.last_horizontal = "right"

        self.rect.left = max(self.rect.left, 0)
        self.rect.right = min(self.rect.right, SCREEN_WIDTH)

        if self.rect.top > SCREEN_HEIGHT:
            self.rect.y = SCREEN_HEIGHT - 100
            self.vel_y = 0

    # type: ignore
    def update_projectiles(
            self,
            platforms: Sequence["Platform"],
            enemies: List["Enemy"]) -> None:

        for projectile in self.projectiles[:]:
            projectile.update(platforms, enemies)
            if not projectile.active and projectile in self.projectiles:
                self.projectiles.remove(projectile)

    def draw(self, screen: pygame.Surface) -> None:
        if self.color == PLAYER1_COLOR and Player._p1_images is not None:
            state = self._get_state()
            image = Player._p1_images[state]
            screen.blit(image, self.rect.topleft)
        elif self.color == PLAYER2_COLOR and Player._p2_images is not None:
            state = self._get_state()
            image = Player._p2_images[state]
            screen.blit(image, self.rect.topleft)
        else:
            pygame.draw.rect(screen, self.color, self.rect)

        if self.has_shield:
            shield_rect = pygame.Rect(
                self.rect.x - 5,
                self.rect.y - 5,
                self.rect.width + 10,
                self.rect.height + 10)
            pygame.draw.rect(screen, (0, 255, 255), shield_rect, 3)

            pulse = int(5 + 2 * math.sin(pygame.time.get_ticks() / 200))
            pygame.draw.rect(screen, (0, 200, 255), shield_rect, pulse)

        if self.speed_boost_active:
            speed_indicator = pygame.Rect(
                self.rect.x, self.rect.top - 15, self.rect.width, 5)
            pygame.draw.rect(screen, (0, 255, 0), speed_indicator)
            timer_font = pygame.font.Font(None, 18)
            if self.speed_boost_timer < 0:
                timer_text = timer_font.render("INF", True, (255, 255, 255))
            else:
                remaining = max(0.0, self.speed_boost_timer / FPS)
                timer_text = timer_font.render(
                    f"{remaining:.1f}s", True, (255, 255, 255))
            screen.blit(timer_text, (self.rect.x, self.rect.top - 30))

        if self.jump_boost_active:
            jump_indicator = pygame.Rect(
                self.rect.x, self.rect.top - 10, self.rect.width, 5)
            pygame.draw.rect(screen, (255, 0, 255), jump_indicator)
            timer_font = pygame.font.Font(None, 18)
            if self.jump_boost_timer < 0:
                timer_text = timer_font.render("INF", True, (255, 255, 255))
            else:
                remaining = max(0.0, self.jump_boost_timer / FPS)
                timer_text = timer_font.render(
                    f"{remaining:.1f}s", True, (255, 255, 255))
            screen.blit(timer_text, (self.rect.x, self.rect.top - 45))

        for projectile in self.projectiles:
            projectile.draw(screen)
