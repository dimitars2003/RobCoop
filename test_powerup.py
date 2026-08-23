import unittest

from powerup import FireballWeapon, JumpBoost, Shield, SpeedBoost


class DummyPlayer:
    def __init__(self) -> None:
        self.has_fireball_weapon = False
        self.has_shield = False
        self.speed_boost_active = False
        self.jump_boost_active = False
        self.speed_boost_timer = 0
        self.jump_boost_timer = 0


class TestPowerUp(unittest.TestCase):
    def test_fireball_weapon_is_applied(self) -> None:
        player = DummyPlayer()

        FireballWeapon().apply(player)

        self.assertTrue(player.has_fireball_weapon)

    def test_shield_is_applied(self) -> None:
        player = DummyPlayer()

        Shield().apply(player)

        self.assertTrue(player.has_shield)

    def test_temporary_boosts_set_duration(self) -> None:
        player = DummyPlayer()

        SpeedBoost(duration=120).apply(player)
        JumpBoost(duration=90).apply(player)

        self.assertTrue(player.speed_boost_active)
        self.assertEqual(120, player.speed_boost_timer)
        self.assertTrue(player.jump_boost_active)
        self.assertEqual(90, player.jump_boost_timer)

    def test_permanent_boosts_use_negative_timer(self) -> None:
        player = DummyPlayer()

        SpeedBoost(duration=None).apply(player)
        JumpBoost(duration=None).apply(player)

        self.assertEqual(-1, player.speed_boost_timer)
        self.assertEqual(-1, player.jump_boost_timer)


if __name__ == "__main__":
    unittest.main()
