from __future__ import annotations

from typing import Optional


class PowerUp:
    def __init__(self, effect_duration: Optional[int] = 0) -> None:
        self.effect_duration = effect_duration

    def apply(self, player: "Player") -> None:  # type: ignore
        """Apply power-up to a player."""
        raise NotImplementedError


class FireballWeapon(PowerUp):
    def __init__(self) -> None:
        super().__init__(0)

    def apply(self, player: "Player") -> None:  # type: ignore
        player.has_fireball_weapon = True


class Shield(PowerUp):
    def __init__(self) -> None:
        super().__init__(0)

    def apply(self, player: "Player") -> None:  # type: ignore
        player.has_shield = True


class SpeedBoost(PowerUp):
    def __init__(self, duration: Optional[int] = 600) -> None:
        super().__init__(duration)

    def apply(self, player: "Player") -> None:  # type: ignore
        player.speed_boost_active = True
        if self.effect_duration is None:
            player.speed_boost_timer = -1
        else:
            player.speed_boost_timer = self.effect_duration


class JumpBoost(PowerUp):
    def __init__(self, duration: Optional[int] = 600) -> None:
        super().__init__(duration)

    def apply(self, player: "Player") -> None:  # type: ignore
        player.jump_boost_active = True
        if self.effect_duration is None:
            player.jump_boost_timer = -1
        else:
            player.jump_boost_timer = self.effect_duration
