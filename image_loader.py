from __future__ import annotations

import os
from typing import Optional, Tuple

import pygame

try:
    from PIL import Image
except Exception:  # pragma: no cover - optional dependency
    Image = None


def _load_with_pygame(path: str) -> pygame.Surface:
    img = pygame.image.load(path)
    if img.get_alpha() is None:
        return img.convert()
    return img.convert_alpha()


def _load_with_pillow(path: str) -> Optional[pygame.Surface]:
    if Image is None:
        return None

    try:
        img = Image.open(path).convert("RGBA")
        size = img.size
        data = img.tobytes()
        surface = pygame.image.frombuffer(data, size, "RGBA")
        return surface.convert_alpha()
    except Exception:
        return None


def load_image(
    path: str,
    size: Optional[Tuple[int, int]] = None,
) -> Optional[pygame.Surface]:
    if not path or not os.path.exists(path):
        return None

    try:
        img = _load_with_pygame(path)
    except Exception:
        img = _load_with_pillow(path)

    if img is None:
        return None

    if size is not None:
        img = pygame.transform.scale(img, size)

    return img
