from __future__ import annotations

import math
import os
from typing import Optional

import pygame
from image_loader import load_image
from config import *


class Collectible:
    def __init__(self, x: int, y: int,
                 color: Optional[tuple[int, int, int]],
                 points: int = 0) -> None:
        self.rect = pygame.Rect(x, y, 40, 40)
        self.color = color
        self.points = points
        self.collected = False

    def collect(self, player: "Player") -> None:  # type: ignore
        self.collected = True

    def draw(self, screen: pygame.Surface) -> None:
        if not self.collected:
            offset_y = int(3 * math.sin(pygame.time.get_ticks() / 200))
            center = (self.rect.centerx, self.rect.centery + offset_y)
            pygame.draw.circle(screen, self.color, center, 10)
            pygame.draw.circle(screen, (255, 255, 255), center, 6)


class Coin(Collectible):
    _image = None

    def __init__(self, x: int, y: int) -> None:
        super().__init__(x, y, None, 100)
        if Coin._image is None:
            path = os.path.join(ASSET_DIR, "coin.png")
            Coin._image = load_image(path, (60, 60))

    def collect(self, player: "Player") -> None:  # type: ignore
        player.coins += 1
        super().collect(player)

    def draw(self, screen: pygame.Surface) -> None:
        if not self.collected:
            offset_y = int(3 * math.sin(pygame.time.get_ticks() / 200))
            if self.rect.y > 500:
                offset_y -= 25
            if Coin._image is not None:
                image_rect = Coin._image.get_rect(
                    center=(self.rect.centerx, self.rect.centery + offset_y)
                )
                screen.blit(Coin._image, image_rect.topleft)


class Bonus(Collectible):
    def __init__(self, x: int, y: int) -> None:
        super().__init__(x, y, BONUS_COLOR, 500)

    def collect(self, player: "Player") -> None:  # type: ignore
        player.bonuses += 1
        super().collect(player)

    def draw(self, screen: pygame.Surface) -> None:
        if not self.collected:
            offset_y = int(4 * math.sin(pygame.time.get_ticks() / 200))
            rotation = pygame.time.get_ticks() / 100
            center = (self.rect.centerx, self.rect.centery + offset_y)
            pygame.draw.circle(screen, BONUS_COLOR, center, 12)
            pygame.draw.circle(screen, (255, 200, 0), center, 8)
            points = []
            for i in range(10):
                angle = (i * math.pi / 5) + rotation
                if i % 2 == 0:
                    radius = 8
                else:
                    radius = 4
                x = center[0] + radius * math.cos(angle)
                y = center[1] + radius * math.sin(angle)
                points.append((x, y))
            pygame.draw.polygon(screen, (255, 255, 255), points)
