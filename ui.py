from __future__ import annotations

from typing import Any, Optional, Sequence, Set

import pygame
from config import *
from image_loader import load_image


class Menu:
    def __init__(self, screen: pygame.Surface) -> None:
        self.screen = screen
        self.selected = 0
        self.options = ["Start Game", "View Scores", "Quit"]
        self.background = self._load_background()

    def _load_background(self) -> Optional[pygame.Surface]:
        return load_image(MENU_BG_PATH, (SCREEN_WIDTH, SCREEN_HEIGHT))

    def handle_event(self, event: pygame.event.Event) -> Optional[str]:
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_UP:
                self.selected = (self.selected - 1) % len(self.options)
            elif event.key == pygame.K_DOWN:
                self.selected = (self.selected + 1) % len(self.options)
            elif event.key == pygame.K_RETURN:
                if self.selected == 0:
                    return "start"
                if self.selected == 1:
                    return "scores"
                if self.selected == 2:
                    return "quit"
        return None

    def draw(self) -> None:
        if self.background is not None:
            self.screen.blit(self.background, (0, 0))
        else:
            self.screen.fill((0, 0, 0))

        title_font = pygame.font.Font(None, 72)
        title = title_font.render("RobCoop", True, (255, 255, 255))
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, 150))
        self.screen.blit(title, title_rect)

        font = pygame.font.Font(None, 48)
        for i, option in enumerate(self.options):
            color = (255, 255, 0) if i == self.selected else (255, 255, 255)
            text = font.render(option, True, color)
            text_rect = text.get_rect(center=(SCREEN_WIDTH // 2, 300 + i * 80))
            self.screen.blit(text, text_rect)

        instruction_font = pygame.font.Font(None, 24)
        instructions = [
            "Player 1: WASD (W=Jump, A=Left, D=Right, "
            "S=Shoot Fireballs, E=Use Door)",
            "Player 2: Arrow Keys (Up=Jump, Left=Left, Right=Right, "
            "Down=Shoot Fireballs, "
            "Enter=Use Door)",
            "Use arrow keys to navigate menu, ENTER to select"]
        for i, instruction in enumerate(instructions):
            text = instruction_font.render(instruction, True, (200, 200, 200))
            self.screen.blit(text, (50, 15 + i * 25))


class HUD:
    def __init__(self) -> None:
        self.font = pygame.font.Font(None, 36)
        self.small_font = pygame.font.Font(None, 24)

    def draw(
        self,
        screen: pygame.Surface,
        players: Sequence["Player"],  # type: ignore
        level_num: int,
        time: float,
        goal_prompt: bool = False,
        goal_prompt_text: Optional[str] = None,
    ) -> None:
        hud_rect = pygame.Rect(10, 10, SCREEN_WIDTH - 20, 80)
        pygame.draw.rect(screen, (0, 0, 0, 180), hud_rect)
        pygame.draw.rect(screen, (255, 255, 255), hud_rect, 2)

        level_text = self.font.render(
            f"Level: {level_num}", True, (255, 255, 255))
        screen.blit(level_text, (20, 20))

        time_text = self.font.render(
            f"Time: {time:.1f}s", True, (255, 255, 255))
        screen.blit(time_text, (200, 20))

        p1_text = self.small_font.render(
            f"P1 - Coins: {players[0].coins} | Bonuses: {players[0].bonuses}",
            True, PLAYER1_COLOR
        )
        screen.blit(p1_text, (20, 50))

        p1_powers = []
        if players[0].has_fireball_weapon:
            p1_powers.append("Fireball")
        if players[0].has_shield:
            p1_powers.append("Shield")
        if players[0].speed_boost_active:
            p1_powers.append("Speed")
        if players[0].jump_boost_active:
            p1_powers.append("Jump")

        if p1_powers:
            powers_text = self.small_font.render(
                f"Powers: {', '.join(p1_powers)}", True, (255, 255, 0))
            screen.blit(powers_text, (400, 50))

        p2_text = self.small_font.render(
            f"P2 - Coins: {players[1].coins} | Bonuses: {players[1].bonuses}",
            True, PLAYER2_COLOR
        )
        screen.blit(p2_text, (20, 70))

        p2_powers = []
        if players[1].has_fireball_weapon:
            p2_powers.append("Fireball")
        if players[1].has_shield:
            p2_powers.append("Shield")
        if players[1].speed_boost_active:
            p2_powers.append("Speed")
        if players[1].jump_boost_active:
            p2_powers.append("Jump")

        if p2_powers:
            powers_text = self.small_font.render(
                f"Powers: {', '.join(p2_powers)}", True, (255, 255, 0))
            screen.blit(powers_text, (400, 70))

        if goal_prompt:
            text = goal_prompt_text or "Press E or ENTER to use the door"
            prompt_text = self.small_font.render(text, True, (255, 255, 255))
            screen.blit(prompt_text, (SCREEN_WIDTH - 360, 20))


class ScoreScreen:
    def __init__(self, screen: pygame.Surface) -> None:
        self.screen = screen
        self.font = pygame.font.Font(None, 36)
        self.small_font = pygame.font.Font(None, 24)

    def handle_event(self, event: pygame.event.Event) -> Optional[str]:
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_ESCAPE, pygame.K_RETURN):
                return "back"
        return None

    def draw(self, scores: Sequence[str]) -> None:
        self.screen.fill((0, 0, 0))

        title = self.font.render("Best Scores", True, (255, 255, 255))
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, 50))
        self.screen.blit(title, title_rect)

        if not scores:
            no_scores = self.small_font.render(
                "No scores yet. Play a game!", True, (200, 200, 200))
            no_scores_rect = no_scores.get_rect(
                center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
            self.screen.blit(no_scores, no_scores_rect)
        else:
            start_y = 120
            for i, score_line in enumerate(scores[:10]):
                text = self.small_font.render(
                    score_line, True, (255, 255, 255))
                self.screen.blit(text, (50, start_y + i * 30))

        instruction = self.small_font.render(
            "Press ESC or ENTER to go back", True, (200, 200, 200))
        instruction_rect = instruction.get_rect(
            center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 50))
        self.screen.blit(instruction, instruction_rect)


class ShopScreen:
    def __init__(self, screen: pygame.Surface) -> None:
        self.screen = screen
        self.title_font = pygame.font.Font(None, 64)
        self.font = pygame.font.Font(None, 36)
        self.small_font = pygame.font.Font(None, 24)
        self.selected = 0

    def handle_event(self, event: pygame.event.Event,
                     item_count: int) -> Optional[tuple[str, Optional[int]]]:
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_UP:
                self.selected = (self.selected - 1) % (item_count + 1)
            elif event.key == pygame.K_DOWN:
                self.selected = (self.selected + 1) % (item_count + 1)
            elif event.key == pygame.K_RETURN:
                if self.selected == item_count:
                    return ("continue", None)
                return ("buy", self.selected)
            elif event.key == pygame.K_ESCAPE:
                return ("continue", None)
        return None

    def draw(
        self,
        coins: int,
        items: Sequence[dict[str, Any]],
        purchased: Set[int],
        permanently_owned: Set[str],
    ) -> None:
        self.screen.fill((0, 0, 0))

        title = self.title_font.render("Shop", True, (255, 255, 255))
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, 80))
        self.screen.blit(title, title_rect)

        coins_text = self.font.render(f"Coins: {coins}", True, (255, 215, 0))
        self.screen.blit(coins_text, (50, 140))

        start_y = 200
        for i, item in enumerate(items):
            label = f"{item['name']} - {item['price']} coins"
            if i in purchased or item["key"] in permanently_owned:
                label = f"{item['name']} - BOUGHT"
            color = (255, 255, 0) if i == self.selected else (255, 255, 255)
            text = self.font.render(label, True, color)
            self.screen.blit(text, (80, start_y + i * 40))

        continue_y = start_y + len(items) * 40 + 20
        cont_color = (
            255,
            255,
            0) if self.selected == len(items) else (
            255,
            255,
            255)
        cont_text = self.font.render(
            "Continue to next level", True, cont_color)
        self.screen.blit(cont_text, (80, continue_y))

        hint = self.small_font.render(
            "UP/DOWN to select, ENTER to buy, ESC to continue",
            True,
            (200, 200, 200))
        self.screen.blit(hint, (50, SCREEN_HEIGHT - 40))
