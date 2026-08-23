from __future__ import annotations

import os
import sys
from datetime import datetime
from typing import List, Optional

import pygame
from player import Player
from enemy import Enemy, JumpingEnemy, ShootingEnemy
from game_platform import Platform, Level
from powerup import FireballWeapon, Shield, SpeedBoost, JumpBoost
from collectible import Coin, Bonus
from ui import Menu, HUD, ScoreScreen, ShopScreen
from config import *
from image_loader import load_image


class Game:
    def __init__(self) -> None:
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Platformer Game")
        self.clock = pygame.time.Clock()
        self.running = True
        self.state = "menu"
        self.background_images = []
        self.background_paths = [
            LEVEL1_BG_PATH,
            LEVEL2_BG_PATH,
            LEVEL3_BG_PATH]
        self.ground_texture = None
        self.tile_size = (PLAYER_WIDTH, PLAYER_HEIGHT)
        self._load_textures()

        self.menu = Menu(self.screen)
        self.hud = HUD()
        self.score_screen = ScoreScreen(self.screen)
        self.shop_screen = ShopScreen(self.screen)

        self.current_level = 0
        self.levels = []
        self.players = []
        self.score_manager = ScoreManager()
        self.shop_items = [
            {"name": "Fireball Weapon", "price": 5, "key": "fireball"},
            {"name": "Shield", "price": 4, "key": "shield"},
            {"name": "Speed Boost", "price": 3, "key": "speed"},
            {"name": "Jump Boost", "price": 3, "key": "jump"},
            {"name": "Speed Boost (INF)", "price": 6, "key": "speed_inf"},
            {"name": "Jump Boost (INF)", "price": 6, "key": "jump_inf"},
        ]
        self.shop_purchased = set()
        self.shop_permanent_purchased = set()
        self.shop_coins = 0
        self.pending_powerups = set()

    def _any_player_at_goal(self) -> bool:
        if self.state != "playing":
            return False
        level = self.levels[self.current_level]
        door_rect = level.end_door.rect.inflate(8, 8)
        return any(p.rect.colliderect(door_rect) for p in self.players)

    # Колизии между играчи

    def _resolve_player_against_player(
            self,
            mover: Player,
            other: Player,
            prev_mover: pygame.Rect) -> None:
        if not mover.rect.colliderect(other.rect):
            return

        dx = mover.rect.x - prev_mover.x
        dy = mover.rect.y - prev_mover.y
        if dx == 0 and dy == 0:
            return

        if (
            dy > 0 and prev_mover.bottom <= other.rect.top
            and mover.rect.bottom > other.rect.top
        ):
            mover.rect.bottom = other.rect.top
            if mover.vel_y > 0:
                mover.vel_y = 0
            mover.on_ground = True
            mover.on_player = True
            mover.vel_x = 0
            mover.is_moving_horiz = False
            return
        if (
            dy < 0 and prev_mover.top >= other.rect.bottom
            and mover.rect.top < other.rect.bottom
        ):
            mover.rect.top = other.rect.bottom
            if mover.vel_y < 0:
                mover.vel_y = 0
            return
        if (
            dx > 0 and prev_mover.right <= other.rect.left
            and mover.rect.right > other.rect.left
        ):
            mover.rect.right = other.rect.left
            mover.vel_x = 0
            return
        if (
            dx < 0 and prev_mover.left >= other.rect.right
            and mover.rect.left < other.rect.right
        ):
            mover.rect.left = other.rect.right
            mover.vel_x = 0
            return

        return

    def _safe_load_image(self, path: str) -> Optional[pygame.Surface]:

        return load_image(path, (SCREEN_WIDTH, SCREEN_HEIGHT))

    def _clear_powerups(self) -> None:
        for p in self.players:
            p.has_fireball_weapon = False
            p.has_shield = False
            p.speed_boost_active = False
            p.jump_boost_active = False
            p.speed_boost_timer = 0
            p.jump_boost_timer = 0

    def _enter_shop(self) -> None:
        self.shop_coins = sum(p.coins for p in self.players)
        self.shop_purchased = set()
        self.pending_powerups = set()
        self._clear_powerups()
        self.state = "shop"

    def _apply_pending_powerups(self) -> None:
        for p in self.players:
            if "fireball" in self.pending_powerups:
                FireballWeapon().apply(p)
            if "shield" in self.pending_powerups:
                Shield().apply(p)
            if "speed" in self.pending_powerups:
                if "speed_inf" in self.shop_permanent_purchased:
                    SpeedBoost(duration=None).apply(p)
                else:
                    SpeedBoost().apply(p)
            if "jump" in self.pending_powerups:
                if "jump_inf" in self.shop_permanent_purchased:
                    JumpBoost(duration=None).apply(p)
                else:
                    JumpBoost().apply(p)

    def _spend_coins(self, amount: int) -> None:
        remaining = amount
        for p in self.players:
            if remaining <= 0:
                break
            take = min(p.coins, remaining)
            p.coins -= take
            remaining -= take
        self.shop_coins = max(0, self.shop_coins - amount)

    def _try_buy(self, item_index: int) -> None:
        if item_index in self.shop_purchased:
            return
        item = self.shop_items[item_index]
        if item["key"] in self.shop_permanent_purchased:
            return
        if self.shop_coins < item["price"]:
            return
        self._spend_coins(item["price"])
        self.shop_purchased.add(item_index)
        self.pending_powerups.add(item["key"])
        if item["key"] in ("speed_inf", "jump_inf"):
            self.shop_permanent_purchased.add(item["key"])

    def _load_level_background(self, index: int) -> Optional[pygame.Surface]:

        if index < 0 or index >= len(self.background_paths):
            return None
        return self._safe_load_image(self.background_paths[index])

    def _load_textures(self) -> None:

        self.background_images = [
            self._safe_load_image(p) for p in self.background_paths]

        try:
            if os.path.exists(GROUND_IMAGE_PATH):
                self.ground_texture = load_image(GROUND_IMAGE_PATH)
        except Exception:
            self.ground_texture = None

    def load_levels(self) -> None:

        self.levels = [
            self.create_level_1(),
            self.create_level_2(),
            self.create_level_3()
        ]

    def create_level_1(self) -> Level:
        wall_thickness = 20

        platforms = [

            Platform(
                0, SCREEN_HEIGHT - PLAYER_HEIGHT / 2,
                SCREEN_WIDTH, PLAYER_HEIGHT),
            Platform(0, 0, SCREEN_WIDTH, PLAYER_HEIGHT * 1.5),
            Platform(0, 0, wall_thickness, SCREEN_HEIGHT),
            Platform(
                SCREEN_WIDTH - wall_thickness, 0,
                wall_thickness, SCREEN_HEIGHT),

            Platform(400, 400, 200, PLAYER_HEIGHT / 2),
            Platform(0, 300, 170, PLAYER_HEIGHT / 2),
            Platform(800, 500, 150, PLAYER_HEIGHT / 2),
            Platform(1000, 400, 150, PLAYER_HEIGHT / 2),
            Platform(1100, 300, 100, PLAYER_HEIGHT / 2),
            Platform(800, 200, 150, PLAYER_HEIGHT / 2),
            Platform(600, 250, 150, PLAYER_HEIGHT / 2),
            Platform(1100, 575, 100, PLAYER_HEIGHT / 2)
        ]

        enemies = [
            Enemy(300, 500),
            JumpingEnemy(550, 500),
            Enemy(950, 500),
        ]

        collectibles = [
            Coin(250, 450),
            Coin(475, 350),
            Coin(850, 450),
            Coin(1050, 350),
            Bonus(650, 300),
            Coin(150, SCREEN_HEIGHT - PLAYER_HEIGHT),
            Coin(350, SCREEN_HEIGHT - PLAYER_HEIGHT),
            Coin(1140, SCREEN_HEIGHT - PLAYER_HEIGHT),
        ]

        end_door = Platform(0, 200, 50, 100)
        end_door.is_end_door = True

        if self.ground_texture is None and os.path.exists(GROUND_IMAGE_PATH):
            try:
                self.ground_texture = load_image(GROUND_IMAGE_PATH)
            except Exception:
                self.ground_texture = None
        if self.ground_texture is not None:
            for platform in platforms:
                platform.set_tile(self.ground_texture, self.tile_size)

        background = self._load_level_background(0)
        level = Level(
            platforms +
            [end_door],
            enemies,
            collectibles,
            end_door,
            background)
        return level

    def create_level_2(self) -> Level:
        wall_thickness = 20

        platforms = [
            Platform(
                0, SCREEN_HEIGHT - PLAYER_HEIGHT / 2,
                SCREEN_WIDTH, PLAYER_HEIGHT),
            Platform(0, 0, SCREEN_WIDTH, PLAYER_HEIGHT * 1.5),
            Platform(0, 0, wall_thickness, SCREEN_HEIGHT),
            Platform(
                SCREEN_WIDTH - wall_thickness, 0,
                wall_thickness, SCREEN_HEIGHT),

            Platform(500, 220, 40, 450),
            Platform(450, 500, 50, PLAYER_HEIGHT / 2),
            Platform(0, 450, 400, PLAYER_HEIGHT / 2),

            Platform(225, 350, 150, PLAYER_HEIGHT / 2),
            Platform(0, 290, 50, PLAYER_HEIGHT / 2),
            Platform(100, 200, 440, PLAYER_HEIGHT / 2),

            Platform(650, 200, 50, PLAYER_HEIGHT / 2),
            Platform(800, 200, 50, PLAYER_HEIGHT / 2),
            Platform(950, 200, 50, PLAYER_HEIGHT / 2),
            Platform(1100, 200, 90, PLAYER_HEIGHT / 2),

            Platform(540, 400, 50, PLAYER_HEIGHT / 2),
            Platform(650, 450, 550, PLAYER_HEIGHT / 2)

        ]

        enemies = [
            Enemy(300, 600),
            JumpingEnemy(150, 380),
            ShootingEnemy(900, 350),
            ShootingEnemy(750, 600)

        ]

        collectibles = [
            Coin(810, 150),
            Coin(960, 150),
            Bonus(1125, 150),
            Coin(350, 400),
            Coin(30, 400),
            Coin(450, 235),
            Coin(800, 400),
            Coin(950, 400),
            Coin(1100, 400),
            Coin(350, SCREEN_HEIGHT - PLAYER_HEIGHT),
            Coin(850, SCREEN_HEIGHT - PLAYER_HEIGHT),
            Coin(550, SCREEN_HEIGHT - PLAYER_HEIGHT)
        ]

        end_door = Platform(
            1150, (SCREEN_HEIGHT - PLAYER_HEIGHT / 2) - 100, 50, 100)

        end_door.is_end_door = True

        if self.ground_texture is None and os.path.exists(GROUND_IMAGE_PATH):
            try:
                self.ground_texture = load_image(GROUND_IMAGE_PATH)
            except Exception:
                self.ground_texture = None
        if self.ground_texture is not None:
            for platform in platforms:
                platform.set_tile(self.ground_texture, self.tile_size)

        background = self._load_level_background(1)
        level = Level(
            platforms +
            [end_door],
            enemies,
            collectibles,
            end_door,
            background)
        return level

    def create_level_3(self) -> Level:
        wall_thickness = 20

        platforms = [
            Platform(
                0, SCREEN_HEIGHT - PLAYER_HEIGHT / 2,
                SCREEN_WIDTH, PLAYER_HEIGHT),
            Platform(0, 0, SCREEN_WIDTH, PLAYER_HEIGHT * 1.5),
            Platform(0, 0, wall_thickness, SCREEN_HEIGHT),
            Platform(
                SCREEN_WIDTH - wall_thickness, 0,
                wall_thickness, SCREEN_HEIGHT),


            Platform(20, 450, 1050, PLAYER_HEIGHT / 2),
            Platform(600, 420 + PLAYER_HEIGHT / 2, 50, 100),
            Platform(600, 600 + PLAYER_HEIGHT / 2, 50, 40),

            Platform(750, 550, 150, PLAYER_HEIGHT / 2),
            Platform(750, 540, 10, 10),
            Platform(890, 540, 10, 10),

            Platform(1130, 500, 50, PLAYER_HEIGHT / 2),
            Platform(100, 250, 200, PLAYER_HEIGHT / 2),
            Platform(400, 200, 200, PLAYER_HEIGHT / 2),
            Platform(700, 200, 200, PLAYER_HEIGHT / 2),
            Platform(1000, 200, 200, PLAYER_HEIGHT / 2),

            Platform(750, 440, 10, 10),


        ]

        enemies = [

            JumpingEnemy(350, 600),
            ShootingEnemy(800, 480),
            ShootingEnemy(800, 350),

            ShootingEnemy(400, 350),


        ]

        collectibles = [

            Bonus(650, 480),
            Coin(350, SCREEN_HEIGHT - PLAYER_HEIGHT),
            Coin(550, 480),
            Coin(950, 480),
            Coin(950, 400),
            Coin(750, 400),
            Coin(400, 250),
            Coin(50, 400),
            Coin(180, 200),
            Coin(480, 150),
            Coin(780, 150),
            Bonus(1050, 150),

        ]

        end_door = Platform(1150, 100, 50, 100)
        end_door.is_end_door = True

        if self.ground_texture is None and os.path.exists(GROUND_IMAGE_PATH):
            try:
                self.ground_texture = load_image(GROUND_IMAGE_PATH)
            except Exception:
                self.ground_texture = None
        if self.ground_texture is not None:
            for platform in platforms:
                platform.set_tile(self.ground_texture, self.tile_size)

        background = self._load_level_background(2)
        level = Level(
            platforms +
            [end_door],
            enemies,
            collectibles,
            end_door,
            background)
        return level

    def start_game(self) -> None:
        self.current_level = 0
        self.load_levels()

        self.players = [
            Player(50, SCREEN_HEIGHT - 100, PLAYER1_COLOR),
            Player(100, SCREEN_HEIGHT - 100, PLAYER2_COLOR)
        ]

        self.level_start_time = pygame.time.get_ticks()
        self.state = "playing"

    def handle_events(self) -> None:

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False

            if self.state == "menu":
                action = self.menu.handle_event(event)
                if action == "start":
                    self.start_game()
                elif action == "scores":
                    self.state = "score_screen"
                elif action == "quit":
                    self.running = False

            elif self.state == "score_screen":
                action = self.score_screen.handle_event(event)
                if action == "back":
                    self.state = "menu"

            elif self.state == "shop":
                action = self.shop_screen.handle_event(
                    event, len(self.shop_items))
                if action:
                    kind, value = action
                    if kind == "buy":
                        self._try_buy(value)
                    elif kind == "continue":
                        self._apply_pending_powerups()
                        self.level_start_time = pygame.time.get_ticks()
                        for player in self.players:
                            player.rect.x = 50
                            player.rect.y = SCREEN_HEIGHT - 100
                        self.state = "playing"

            elif self.state == "playing":
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        self.state = "menu"
                    if event.key in (pygame.K_e, pygame.K_RETURN):
                        if self._any_player_at_goal():
                            self.complete_level()

            elif self.state == "game_over":
                if event.type == pygame.KEYDOWN:
                    if event.key in (pygame.K_ESCAPE, pygame.K_RETURN):
                        self.state = "menu"

            elif self.state == "victory":
                if event.type == pygame.KEYDOWN:
                    if event.key in (pygame.K_ESCAPE, pygame.K_RETURN):
                        self.state = "menu"

    def update(self) -> None:
        if self.state != "playing":
            return

        keys = pygame.key.get_pressed()

        if keys[pygame.K_a]:
            self.players[0].move_left()
        if keys[pygame.K_d]:
            self.players[0].move_right()
        if not keys[pygame.K_a] and not keys[pygame.K_d]:
            self.players[0].vel_x = 0
        if keys[pygame.K_w]:
            self.players[0].jump()
        if keys[pygame.K_s]:
            self.players[0].shoot()

        if keys[pygame.K_LEFT]:
            self.players[1].move_left()
        if keys[pygame.K_RIGHT]:
            self.players[1].move_right()
        if not keys[pygame.K_LEFT] and not keys[pygame.K_RIGHT]:
            self.players[1].vel_x = 0
        if keys[pygame.K_UP]:
            self.players[1].jump()
        if keys[pygame.K_DOWN]:
            self.players[1].shoot()

        level = self.levels[self.current_level]
        prev_rects = [p.rect.copy() for p in self.players]
        for player in self.players:
            player.on_player = False

        for player in self.players:
            player.update(level.platforms)

            for enemy in level.enemies[:]:
                if player.rect.colliderect(enemy.rect):
                    if not player.has_shield:

                        self.state = "game_over"
                        player.rect.x = 50
                        player.rect.y = SCREEN_HEIGHT - 100
                        level_time = (pygame.time.get_ticks()
                                      - self.level_start_time) / 1000.0
                        total_coins = sum(p.coins for p in self.players)
                        total_bonuses = sum(p.bonuses for p in self.players)
                        score = self.calculate_score(
                            level_time, total_coins, total_bonuses)
                        self.score_manager.save_score(
                            score, level_time, total_coins, total_bonuses)
                        return
                    else:
                        player.has_shield = False

            for collectible in level.collectibles[:]:
                if player.rect.colliderect(collectible.rect):
                    collectible.collect(player)
                    level.collectibles.remove(collectible)

            if player.rect.colliderect(level.end_door.rect):
                pass

        if len(self.players) >= 2:
            p1, p2 = self.players[0], self.players[1]
            self._resolve_player_against_player(p1, p2, prev_rects[0])
            self._resolve_player_against_player(p2, p1, prev_rects[1])

            p1_jump = keys[pygame.K_w]
            p2_jump = keys[pygame.K_UP]
            if (
                p1.rect.bottom == p2.rect.top
                and p1.rect.right > p2.rect.left
                and p1.rect.left < p2.rect.right
                and not p1_jump
                and p1.vel_y >= 0
            ):
                p1.on_player = True
                p1.vel_y = 0
                p1.vel_x = 0
                p1.is_moving_horiz = False
            if (
                p2.rect.bottom == p1.rect.top
                and p2.rect.right > p1.rect.left
                and p2.rect.left < p1.rect.right
                and not p2_jump
                and p2.vel_y >= 0
            ):
                p2.on_player = True
                p2.vel_y = 0
                p2.vel_x = 0
                p2.is_moving_horiz = False

        for enemy in level.enemies:
            enemy.update(level.platforms, self.players)

        for enemy in level.enemies:
            if isinstance(enemy, ShootingEnemy):
                for bullet in enemy.bullets[:]:
                    if bullet.active:
                        for player in self.players:
                            if bullet.rect.colliderect(player.rect):
                                if not player.has_shield:
                                    level_time = (
                                        pygame.time.get_ticks()
                                        - self.level_start_time) / 1000.0
                                    total_coins = sum(
                                        p.coins for p in self.players)
                                    total_bonuses = sum(
                                        p.bonuses for p in self.players)
                                    score = self.calculate_score(
                                        level_time, total_coins, total_bonuses)
                                    self.score_manager.save_score(
                                        score,
                                        level_time,
                                        total_coins,
                                        total_bonuses)
                                    self.state = "game_over"
                                    return
                                else:
                                    player.has_shield = False
                                    bullet.active = False
                                    if bullet in enemy.bullets:
                                        enemy.bullets.remove(bullet)
                                    break

        for player in self.players:
            player.update_projectiles(level.platforms, level.enemies)

    def complete_level(self) -> None:
        level_time = (pygame.time.get_ticks() - self.level_start_time) / 1000.0

        total_coins = sum(p.coins for p in self.players)
        total_bonuses = sum(p.bonuses for p in self.players)

        score = self.calculate_score(level_time, total_coins, total_bonuses)

        self.current_level += 1

        if self.current_level >= len(self.levels):
            self.score_manager.save_score(
                score, level_time, total_coins, total_bonuses)
            self.state = "victory"
            self.final_score = score
            self.final_time = level_time
            self.final_coins = total_coins
            self.final_bonuses = total_bonuses
        else:
            self._enter_shop()

    def calculate_score(self, time: float, coins: int, bonuses: int) -> int:
        # Изчислява резултата на база време и събрани монети и бонуси

        time_score = max(0, 5000 - int(time * 10))
        coin_score = coins * 200
        bonus_score = bonuses * 1000

        return time_score + coin_score + bonus_score

    def draw(self) -> None:
        if self.state == "menu":
            self.menu.draw()

        elif self.state == "score_screen":
            self.score_screen.draw(self.score_manager.get_best_scores())

        elif self.state == "shop":
            self.shop_screen.draw(
                self.shop_coins,
                self.shop_items,
                self.shop_purchased,
                self.shop_permanent_purchased)

        elif self.state == "playing":
            level = self.levels[self.current_level]

            if getattr(level, "background", None) is None:
                level.background = self._load_level_background(
                    self.current_level)
            if getattr(level, "background", None) is not None:
                self.screen.blit(level.background, (0, 0))
            else:
                self.screen.fill((0, 0, 0))

            if self.ground_texture is None and os.path.exists(
                    GROUND_IMAGE_PATH):
                try:
                    self.ground_texture = load_image(GROUND_IMAGE_PATH)
                except Exception:
                    self.ground_texture = None
            if self.ground_texture is not None:
                for platform in level.platforms:
                    if platform.tile_image is None:
                        platform.set_tile(self.ground_texture, self.tile_size)

            for platform in level.platforms:
                platform.draw(self.screen)

            for collectible in level.collectibles:
                collectible.draw(self.screen)

            for enemy in level.enemies:
                enemy.draw(self.screen)

            for player in self.players:
                player.draw(self.screen)

            prompt_text = "Press E or ENTER to use the door"
            self.hud.draw(
                self.screen,
                self.players,
                self.current_level + 1,
                (pygame.time.get_ticks() - self.level_start_time) / 1000.0,
                goal_prompt=self._any_player_at_goal(),
                goal_prompt_text=prompt_text)

        elif self.state == "game_over":
            overlay_rect = pygame.Rect(
                120, SCREEN_HEIGHT // 2 - 160, SCREEN_WIDTH - 240, 260)
            pygame.draw.rect(self.screen, (0, 0, 0), overlay_rect)
            pygame.draw.rect(self.screen, (255, 255, 255), overlay_rect, 2)

            font = pygame.font.Font(None, 72)
            text = font.render("GAME OVER", True, (255, 0, 0))
            text_rect = text.get_rect(
                center=(
                    SCREEN_WIDTH // 2,
                    SCREEN_HEIGHT // 2 - 100))
            self.screen.blit(text, text_rect)

            font_medium = pygame.font.Font(None, 48)
            level_text = font_medium.render(
                f"Level {self.current_level + 1} Failed",
                True,
                (255, 255, 255))
            level_rect = level_text.get_rect(
                center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 30))
            self.screen.blit(level_text, level_rect)

            font_small = pygame.font.Font(None, 36)
            text2 = font_small.render(
                "Press ESC or ENTER to return to menu", True, (200, 200, 200))
            text2_rect = text2.get_rect(
                center=(
                    SCREEN_WIDTH // 2,
                    SCREEN_HEIGHT // 2 + 50))
            self.screen.blit(text2, text2_rect)

        elif self.state == "victory":
            overlay_rect = pygame.Rect(120, 120, SCREEN_WIDTH - 240, 440)
            pygame.draw.rect(self.screen, (0, 0, 0), overlay_rect)
            pygame.draw.rect(self.screen, (255, 255, 255), overlay_rect, 2)

            font = pygame.font.Font(None, 72)
            text = font.render("VICTORY!", True, (255, 215, 0))
            text_rect = text.get_rect(center=(SCREEN_WIDTH // 2, 150))
            self.screen.blit(text, text_rect)

            font_medium = pygame.font.Font(None, 48)
            victory_text = font_medium.render(
                "All Levels Completed!", True, (255, 255, 255))
            victory_rect = victory_text.get_rect(
                center=(SCREEN_WIDTH // 2, 220))
            self.screen.blit(victory_text, victory_rect)

            font_small = pygame.font.Font(None, 36)
            stats = [
                f"Final Score: {self.final_score}",
                f"Total Time: {self.final_time:.2f}s",
                f"Coins Collected: {self.final_coins}",
                f"Bonuses Collected: {self.final_bonuses}"
            ]

            start_y = 300
            for i, stat in enumerate(stats):
                stat_text = font_small.render(stat, True, (255, 255, 255))
                stat_rect = stat_text.get_rect(
                    center=(SCREEN_WIDTH // 2, start_y + i * 40))
                self.screen.blit(stat_text, stat_rect)

            instruction = font_small.render(
                "Press ESC or ENTER to return to menu", True, (200, 200, 200))
            instruction_rect = instruction.get_rect(
                center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 50))
            self.screen.blit(instruction, instruction_rect)

        pygame.display.flip()

    def run(self) -> None:
        while self.running:
            self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(FPS)

        pygame.quit()
        sys.exit()


class ScoreManager:
    def __init__(self) -> None:
        self.scores_file = "scores.txt"

    def save_score(
            self,
            score: int,
            time: float,
            coins: int,
            bonuses: int) -> None:
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        entry = f"{timestamp} | Score: {score} | Time: {
            time:.2f}s | Coins: {coins} | Bonuses: {bonuses}\n"

        with open(self.scores_file, "a", encoding="utf-8") as f:
            f.write(entry)

    def get_best_scores(self, limit: int = 10) -> List[str]:

        if not os.path.exists(self.scores_file):
            return []

        scores = []
        with open(self.scores_file, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line:

                    parts = line.split(" | ")
                    if len(parts) >= 2:
                        try:
                            score_part = parts[1].split(": ")[1]
                            score = int(score_part)
                            scores.append((score, line))
                        except BaseException:
                            continue

        scores.sort(key=lambda x: x[0], reverse=True)
        return [line for _, line in scores[:limit]]


if __name__ == "__main__":
    game = Game()
    game.run()
