from __future__ import annotations

import math
from typing import Optional, Sequence, Tuple

import pygame
from config import *


class Platform:
    def __init__(self, x: int, y: int, width: int, height: int) -> None:
        self.rect = pygame.Rect(x, y, width, height)
        self.is_end_door = False
        self.image = None
        self.tile_image = None

    def set_tile(self,
                 image: Optional[pygame.Surface],
                 tile_size: Optional[Tuple[int,
                                           int]]) -> None:
        self.image = image
        self.tile_image = None
        if self.image is None or tile_size is None:
            return
        tile_w, tile_h = tile_size
        if tile_w <= 0 or tile_h <= 0:
            return
        self.tile_image = pygame.transform.scale(self.image, (tile_w, tile_h))

    def draw(self, screen: pygame.Surface) -> None:
        if self.is_end_door:

            # Врата
            pygame.draw.rect(screen, (139, 69, 19), self.rect)
            pygame.draw.rect(screen, (101, 67, 33), self.rect, 3)
            door_frame = pygame.Rect(
                self.rect.x + 5,
                self.rect.y + 5,
                self.rect.width - 10,
                self.rect.height - 10,
            )
            pygame.draw.rect(screen, (160, 82, 45), door_frame, 2)

            lock_rect = pygame.Rect(
                self.rect.centerx - 10, self.rect.centery - 10, 20, 20)
            pygame.draw.circle(screen, (192, 192, 192), lock_rect.center, 10)
            pygame.draw.circle(screen, (150, 150, 150), lock_rect.center, 6)

            # Индикатор за врата
            glow = int(5 + 3 * math.sin(pygame.time.get_ticks() / 300))
            glow_rect = pygame.Rect(
                self.rect.x - glow,
                self.rect.y - glow,
                self.rect.width + 2 * glow,
                self.rect.height + 2 * glow,
            )
            pygame.draw.rect(screen, (255, 255, 0), glow_rect, 2)
        else:
            if self.tile_image is not None:
                tile_w, tile_h = self.tile_image.get_size()
                if tile_w > 0 and tile_h > 0:
                    for y in range(self.rect.top, self.rect.bottom, tile_h):
                        for x in range(
                                self.rect.left, self.rect.right, tile_w):
                            w = min(tile_w, self.rect.right - x)
                            h = min(tile_h, self.rect.bottom - y)
                            if w == tile_w and h == tile_h:
                                screen.blit(self.tile_image, (x, y))
                            else:
                                tile = self.tile_image.subsurface(
                                    pygame.Rect(0, 0, w, h))
                                screen.blit(tile, (x, y))


class Level:
    def __init__(
        self,
        platforms: Sequence[Platform],
        enemies: Sequence[object],
        collectibles: Sequence[object],
        end_door: Platform,
        background: Optional[pygame.Surface] = None,
    ) -> None:
        self.platforms = platforms
        self.enemies = enemies
        self.collectibles = collectibles
        self.end_door = end_door
        self.background = background
