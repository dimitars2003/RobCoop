import os

SCREEN_WIDTH = 1200

SCREEN_HEIGHT = 700

FPS = 60


PLAYER1_COLOR = (255, 0, 0)

PLAYER2_COLOR = (30,144,255)

BONUS_COLOR = (255, 165, 0)


GRAVITY = 0.7

JUMP_STRENGTH = -16

PLAYER_SPEED = 5

ENEMY_SPEED = 3


PLAYER_WIDTH = 40

PLAYER_HEIGHT = 60

PLATFORM_HEIGHT = 20

ENEMY_WIDTH = 60

ENEMY_HEIGHT = 70


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ASSET_DIR = os.path.join(BASE_DIR, "assets")
GROUND_IMAGE_PATH = os.path.join(ASSET_DIR, "ground.png")

LEVEL1_BG_PATH    = os.path.join(ASSET_DIR, "level1_bg.png")

LEVEL2_BG_PATH    = os.path.join(ASSET_DIR, "level2_bg.png")

LEVEL3_BG_PATH    = os.path.join(ASSET_DIR, "level3_bg.png")

MENU_BG_PATH      = os.path.join(ASSET_DIR, "menu_bg.png")
