import pygame
import sys
import random
import math
import os
import time
from pygame.locals import *

pygame.init()

info = pygame.display.Info()
SCREEN_WIDTH = info.current_w
SCREEN_HEIGHT = info.current_h
FPS = 60

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 50, 50)
BLUE = (50, 50, 255)
GREEN = (50, 200, 50)
LIGHT_GREEN = (100, 255, 100)
GRAY = (200, 200, 200)
LIGHT_GRAY = (240, 240, 240)
DARK_GRAY = (100, 100, 100)
YELLOW = (255, 255, 0)
PURPLE = (128, 0, 128)

THEMES = {
    "notebook": {
        "name": "Классика",
        "bg_color": (255, 255, 255),
        "grid_color": (240, 240, 240),
        "text_color": (0, 0, 0),
        "button_color": (200, 200, 200),
        "button_hover": (100, 100, 255),
        "accent_color": (50, 50, 255),
        "dice_color1": (255, 50, 50),
        "dice_color2": (50, 50, 255),
        "button_text_color": (0, 0, 0)
    },
    "royal": {
        "name": "Королевская",
        "bg_color": (20, 10, 40),
        "grid_color": (40, 30, 70),
        "text_color": (255, 215, 0),
        "button_color": (184, 134, 11),
        "button_hover": (218, 165, 32),
        "accent_color": (255, 215, 0),
        "dice_color1": (192, 192, 192),
        "dice_color2": (255, 215, 0),
        "button_text_color": (20, 10, 40)
    },
    "retro": {
        "name": "Ретро",
        "bg_color": (0, 0, 0),
        "grid_color": (50, 50, 50),
        "text_color": (0, 255, 0),
        "button_color": (100, 100, 100),
        "button_hover": (150, 150, 150),
        "accent_color": (255, 0, 255),
        "dice_color1": (255, 0, 0),
        "dice_color2": (0, 0, 255),
        "button_text_color": (0, 255, 0)
    },
    "cyber": {
        "name": "Киберпанк",
        "bg_color": (0, 10, 20),
        "grid_color": (0, 50, 100),
        "text_color": (0, 255, 255),
        "button_color": (100, 0, 200),
        "button_hover": (150, 50, 255),
        "accent_color": (255, 0, 128),
        "dice_color1": (255, 50, 50),
        "dice_color2": (255, 0, 128),
        "button_text_color": (255, 255, 255)
    },
    "warm": {
        "name": "Теплая",
        "bg_color": (255, 240, 230),
        "grid_color": (255, 220, 200),
        "text_color": (100, 50, 0),
        "button_color": (255, 150, 100),
        "button_hover": (255, 180, 140),
        "accent_color": (200, 80, 0),
        "dice_color1": (255, 100, 50),
        "dice_color2": (100, 200, 100),
        "button_text_color": (100, 50, 0)
    }
}

screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.FULLSCREEN)
pygame.display.set_caption("Костяшки")
clock = pygame.time.Clock()

BUTTON_WIDTH = int(SCREEN_WIDTH * 0.2)
BUTTON_HEIGHT = int(SCREEN_HEIGHT * 0.08)
DICE_SIZE = int(min(SCREEN_WIDTH, SCREEN_HEIGHT) * 0.08)
FONT_SCALE = SCREEN_WIDTH / 1600

font_large = pygame.font.SysFont('arial', int(72 * FONT_SCALE), bold=True)
font_medium = pygame.font.SysFont('arial', int(32 * FONT_SCALE))
font_small = pygame.font.SysFont('arial', int(24 * FONT_SCALE))
font_tiny = pygame.font.SysFont('arial', int(18 * FONT_SCALE))

class Button:
    def __init__(self, x, y, width, height, text, color=None, hover_color=None, text_color=None, radius=15):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.color = color
        self.hover_color = hover_color
        self.text_color = text_color
        self.is_hovered = False
        self.radius = radius
        
    def draw(self, surface, theme):
        color = self.hover_color if self.is_hovered else self.color
        if color is None:
            color = theme["button_color"]
        if self.hover_color is None:
            hover_color = theme["button_hover"]
        else:
            hover_color = self.hover_color
            
        color = hover_color if self.is_hovered else color
        text_color = self.text_color if self.text_color else theme.get("button_text_color", theme["text_color"])
        
        pygame.draw.rect(surface, color, self.rect, border_radius=self.radius)
        pygame.draw.rect(surface, theme["text_color"], self.rect, 2, border_radius=self.radius)
        
        text_surf = font_medium.render(self.text, True, text_color)
        if text_surf.get_width() > self.rect.width - 20:
            text_surf = font_small.render(self.text, True, text_color)
        if text_surf.get_width() > self.rect.width - 20:
            text_surf = font_tiny.render(self.text, True, text_color)
            
        text_rect = text_surf.get_rect(center=self.rect.center)
        surface.blit(text_surf, text_rect)
        
    def check_hover(self, pos):
        self.is_hovered = self.rect.collidepoint(pos)
        
    def is_clicked(self, pos, event):
        if event.type == MOUSEBUTTONDOWN and event.button == 1:
            return self.rect.collidepoint(pos)
        return False

class InputBox:
    def __init__(self, x, y, width, height, text=''):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.active = False
        
    def handle_event(self, event):
        if event.type == MOUSEBUTTONDOWN:
            self.active = self.rect.collidepoint(event.pos)
        if event.type == KEYDOWN and self.active:
            if event.key == K_BACKSPACE:
                self.text = self.text[:-1]
            else:
                if event.unicode.isdigit() and len(self.text) < 3:
                    self.text += event.unicode
                    
    def draw(self, surface, theme):
        color = theme["button_hover"] if self.active else theme["bg_color"]
        pygame.draw.rect(surface, color, self.rect, border_radius=8)
        pygame.draw.rect(surface, theme["text_color"], self.rect, 2, border_radius=8)
        
        text_surf = font_medium.render(self.text, True, theme["text_color"])
        surface.blit(text_surf, (self.rect.x + 10, self.rect.y + 8))
        
    def get_value(self):
        return int(self.text) if self.text.isdigit() else 0

class Dice:
    def __init__(self):
        self.value = 1
        self.rolling = False
        self.roll_frames = 0
        self.max_roll_frames = 30
        
    def roll(self):
        if not self.rolling:
            self.rolling = True
            self.roll_frames = 0
        
    def update(self):
        if self.rolling:
            self.roll_frames += 1
            self.value = random.randint(1, 6)
            if self.roll_frames >= self.max_roll_frames:
                self.rolling = False
                return True
        return False
        
    def draw(self, surface, x, y, color, dot_color=None, size=None):
        if size is None:
            size = DICE_SIZE
        dice_rect = pygame.Rect(x, y, size, size)
        
        pygame.draw.rect(surface, WHITE, dice_rect, border_radius=8)
        pygame.draw.rect(surface, color, dice_rect.inflate(-4, -4), border_radius=6)
        
        border_color = dot_color if dot_color else WHITE
        pygame.draw.rect(surface, border_color, dice_rect, 2, border_radius=8)
        
        dot_radius = max(3, size // 12)
        dot_color = dot_color if dot_color else WHITE
        
        if self.value == 1:
            pygame.draw.circle(surface, dot_color, (x + size//2, y + size//2), dot_radius)
        elif self.value == 2:
            pygame.draw.circle(surface, dot_color, (x + size//3, y + size//3), dot_radius)
            pygame.draw.circle(surface, dot_color, (x + 2*size//3, y + 2*size//3), dot_radius)
        elif self.value == 3:
            pygame.draw.circle(surface, dot_color, (x + size//3, y + size//3), dot_radius)
            pygame.draw.circle(surface, dot_color, (x + size//2, y + size//2), dot_radius)
            pygame.draw.circle(surface, dot_color, (x + 2*size//3, y + 2*size//3), dot_radius)
        elif self.value == 4:
            pygame.draw.circle(surface, dot_color, (x + size//3, y + size//3), dot_radius)
            pygame.draw.circle(surface, dot_color, (x + 2*size//3, y + size//3), dot_radius)
            pygame.draw.circle(surface, dot_color, (x + size//3, y + 2*size//3), dot_radius)
            pygame.draw.circle(surface, dot_color, (x + 2*size//3, y + 2*size//3), dot_radius)
        elif self.value == 5:
            pygame.draw.circle(surface, dot_color, (x + size//3, y + size//3), dot_radius)
            pygame.draw.circle(surface, dot_color, (x + 2*size//3, y + size//3), dot_radius)
            pygame.draw.circle(surface, dot_color, (x + size//2, y + size//2), dot_radius)
            pygame.draw.circle(surface, dot_color, (x + size//3, y + 2*size//3), dot_radius)
            pygame.draw.circle(surface, dot_color, (x + 2*size//3, y + 2*size//3), dot_radius)
        elif self.value == 6:
            pygame.draw.circle(surface, dot_color, (x + size//3, y + size//4), dot_radius)
            pygame.draw.circle(surface, dot_color, (x + size//3, y + size//2), dot_radius)
            pygame.draw.circle(surface, dot_color, (x + size//3, y + 3*size//4), dot_radius)
            pygame.draw.circle(surface, dot_color, (x + 2*size//3, y + size//4), dot_radius)
            pygame.draw.circle(surface, dot_color, (x + 2*size//3, y + size//2), dot_radius)
            pygame.draw.circle(surface, dot_color, (x + 2*size//3, y + 3*size//4), dot_radius)

class Game:
    def __init__(self):
        self.total_balance = self.load_balance()
        self.balance = 200
        self.state = "main_menu"
        self.current_bet = 0
        self.selected_multiplier = None
        self.player_numbers = []
        self.dice1 = Dice()
        self.dice2 = Dice()
        self.win_amount = 0
        self.guessed_numbers = []
        self.bet_timestamp = 0
        self.show_bet_subtraction = False
        self.current_theme = "notebook"
        self.fullscreen = True
        self.roll_started = False
        
        self.create_buttons()
        
    def load_balance(self):
        try:
            if os.path.exists("balance.txt"):
                with open("balance.txt", "r") as f:
                    return int(f.read().strip())
        except:
            pass
        return 0
        
    def save_balance(self):
        try:
            with open("balance.txt", "w") as f:
                f.write(str(self.total_balance))
        except:
            pass
    
    def create_menu_background(self, theme):
        background = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        
        current_time = time.time()
        big_dice_size = int(SCREEN_WIDTH * 0.15)
        
        red_dice_x = SCREEN_WIDTH * 0.3 + math.sin(current_time * 2) * 20
        red_dice_y = SCREEN_HEIGHT * 0.4 + math.cos(current_time * 1.5) * 15
        
        blue_dice_x = SCREEN_WIDTH * 0.6 + math.sin(current_time * 1.8) * 25
        blue_dice_y = SCREEN_HEIGHT * 0.4 + math.cos(current_time * 2) * 20
        
        self.draw_dice_with_motion(background, red_dice_x, red_dice_y, 
                                 theme["dice_color1"], WHITE,
                                 big_dice_size, current_time, 2)
        self.draw_dice_with_motion(background, blue_dice_x, blue_dice_y, 
                                 theme["dice_color2"], WHITE,
                                 big_dice_size, current_time, 1.8)
        
        return background
        
    def draw_dice_with_motion(self, surface, x, y, color, dot_color, size, time_val, speed):
        for i in range(3):
            offset = (i + 1) * 2
            alpha = 100 - i * 30
            blur_surface = pygame.Surface((size, size), pygame.SRCALPHA)
            
            pygame.draw.rect(blur_surface, (*color[:3], alpha), (0, 0, size, size), border_radius=8)
            pygame.draw.rect(blur_surface, (*dot_color[:3], alpha), (0, 0, size, size), 2, border_radius=8)
            
            blur_x = x + math.sin(time_val * speed) * offset
            blur_y = y + math.cos(time_val * speed) * offset
            
            surface.blit(blur_surface, (blur_x, blur_y))
        
        dice_rect = pygame.Rect(x, y, size, size)
        pygame.draw.rect(surface, WHITE, dice_rect, border_radius=8)
        pygame.draw.rect(surface, color, dice_rect.inflate(-4, -4), border_radius=6)
        pygame.draw.rect(surface, dot_color, dice_rect, 2, border_radius=8)
        
        value = int(time_val * speed) % 6 + 1
        dot_radius = max(4, size // 10)
        
        if value == 1:
            pygame.draw.circle(surface, dot_color, (x + size//2, y + size//2), dot_radius)
        elif value == 2:
            pygame.draw.circle(surface, dot_color, (x + size//3, y + size//3), dot_radius)
            pygame.draw.circle(surface, dot_color, (x + 2*size//3, y + 2*size//3), dot_radius)
        elif value == 3:
            pygame.draw.circle(surface, dot_color, (x + size//3, y + size//3), dot_radius)
            pygame.draw.circle(surface, dot_color, (x + size//2, y + size//2), dot_radius)
            pygame.draw.circle(surface, dot_color, (x + 2*size//3, y + 2*size//3), dot_radius)
        elif value == 4:
            pygame.draw.circle(surface, dot_color, (x + size//3, y + size//3), dot_radius)
            pygame.draw.circle(surface, dot_color, (x + 2*size//3, y + size//3), dot_radius)
            pygame.draw.circle(surface, dot_color, (x + size//3, y + 2*size//3), dot_radius)
            pygame.draw.circle(surface, dot_color, (x + 2*size//3, y + 2*size//3), dot_radius)
        elif value == 5:
            pygame.draw.circle(surface, dot_color, (x + size//3, y + size//3), dot_radius)
            pygame.draw.circle(surface, dot_color, (x + 2*size//3, y + size//3), dot_radius)
            pygame.draw.circle(surface, dot_color, (x + size//2, y + size//2), dot_radius)
            pygame.draw.circle(surface, dot_color, (x + size//3, y + 2*size//3), dot_radius)
            pygame.draw.circle(surface, dot_color, (x + 2*size//3, y + 2*size//3), dot_radius)
        elif value == 6:
            pygame.draw.circle(surface, dot_color, (x + size//3, y + size//4), dot_radius)
            pygame.draw.circle(surface, dot_color, (x + size//3, y + size//2), dot_radius)
            pygame.draw.circle(surface, dot_color, (x + size//3, y + 3*size//4), dot_radius)
            pygame.draw.circle(surface, dot_color, (x + 2*size//3, y + size//4), dot_radius)
            pygame.draw.circle(surface, dot_color, (x + 2*size//3, y + size//2), dot_radius)
            pygame.draw.circle(surface, dot_color, (x + 2*size//3, y + 3*size//4), dot_radius)
        
    def create_buttons(self):
        button_x = int(SCREEN_WIDTH * 0.05)
        button_start_y = int(SCREEN_HEIGHT * 0.4)
        button_spacing = int(SCREEN_HEIGHT * 0.1)
        
        self.play_button = Button(button_x, button_start_y, BUTTON_WIDTH, BUTTON_HEIGHT, "ИГРАТЬ", radius=20)
        self.settings_button = Button(button_x, button_start_y + button_spacing, BUTTON_WIDTH, BUTTON_HEIGHT, "НАСТРОЙКИ", radius=20)
        self.quit_button = Button(button_x, button_start_y + button_spacing * 2, BUTTON_WIDTH, BUTTON_HEIGHT, "ВЫХОД", radius=20)
        
        self.back_button = Button(50, 50, 120, 40, "НАЗАД", radius=10)
        self.rules_button = Button(SCREEN_WIDTH//2 - 150, SCREEN_HEIGHT//2 - 100, 300, 60, "ПРАВИЛА ИГРЫ", radius=15)
        self.theme_button = Button(SCREEN_WIDTH//2 - 150, SCREEN_HEIGHT//2, 300, 60, "ВЫБОР ТЕМЫ", radius=15)
        self.fullscreen_button = Button(SCREEN_WIDTH//2 - 150, SCREEN_HEIGHT//2 + 100, 300, 60, "ПОЛНЫЙ ЭКРАН: ВКЛ", radius=15)
        
        self.theme_buttons = []
        themes_y = SCREEN_HEIGHT//2 - 150
        for theme_name in THEMES.keys():
            self.theme_buttons.append(Button(SCREEN_WIDTH//2 - 150, themes_y, 300, 50, THEMES[theme_name]["name"], radius=10))
            themes_y += 70
        
        self.bet_input = InputBox(SCREEN_WIDTH//2 - 50, SCREEN_HEIGHT//2 - 60, 100, 40)
        self.confirm_bet_button = Button(SCREEN_WIDTH//2 - 100, SCREEN_HEIGHT//2 + 20, 200, 40, "ПОДТВЕРДИТЬ СТАВКУ", radius=10)
        
        self.multiplier_buttons = [
            Button(SCREEN_WIDTH//2 - 220, SCREEN_HEIGHT//2 - 50, 200, 60, "1.5x - 4 числа", radius=15),
            Button(SCREEN_WIDTH//2 + 20, SCREEN_HEIGHT//2 - 50, 200, 60, "2x - 3 числа", radius=15),
            Button(SCREEN_WIDTH//2 - 220, SCREEN_HEIGHT//2 + 30, 200, 60, "3x - 2 числа", radius=15),
            Button(SCREEN_WIDTH//2 + 20, SCREEN_HEIGHT//2 + 30, 200, 60, "10x - 1 число", radius=15),
            Button(SCREEN_WIDTH//2 - 100, SCREEN_HEIGHT//2 + 110, 200, 60, "100x - 2 числа", radius=15)
        ]
        
        self.number_inputs = []
        self.confirm_numbers_button = Button(SCREEN_WIDTH//2 - 100, SCREEN_HEIGHT//2 + 120, 200, 40, "ПОДТВЕРДИТЬ ЧИСЛА", radius=10)
        self.roll_button = Button(SCREEN_WIDTH//2 - 100, SCREEN_HEIGHT//2 + 120, 200, 60, "БРОСИТЬ КОСТИ", radius=15)
        self.continue_button = Button(SCREEN_WIDTH//2 - 100, SCREEN_HEIGHT//2 + 120, 200, 40, "ПРОДОЛЖИТЬ", radius=10)
        self.exit_button = Button(SCREEN_WIDTH//2 - 100, SCREEN_HEIGHT//2 + 170, 200, 40, "ВЫЙТИ", radius=10)
        self.confirm_exit_button = Button(SCREEN_WIDTH//2 - 100, SCREEN_HEIGHT//2 + 120, 200, 40, "ПОДТВЕРДИТЬ ВЫХОД", radius=10)
        self.cancel_exit_button = Button(SCREEN_WIDTH//2 - 100, SCREEN_HEIGHT//2 + 170, 200, 40, "ОТМЕНА", radius=10)
        
    def draw_grid(self, theme):
        for x in range(0, SCREEN_WIDTH, 20):
            pygame.draw.line(screen, theme["grid_color"], (x, 0), (x, SCREEN_HEIGHT), 1)
        for y in range(0, SCREEN_HEIGHT, 20):
            pygame.draw.line(screen, theme["grid_color"], (0, y), (SCREEN_WIDTH, y), 1)
            
    def draw_balance(self, theme):
        if self.state == "main_menu":
            total_text = font_medium.render(f"Общий баланс: {self.total_balance} монет", True, theme["accent_color"])
            screen.blit(total_text, (SCREEN_WIDTH - total_text.get_width() - 20, 20))
        elif self.state not in ["settings", "theme_select", "rules"]:
            balance_text = font_medium.render(f"Баланс: {self.balance} монет", True, theme["text_color"])
            screen.blit(balance_text, (SCREEN_WIDTH - balance_text.get_width() - 20, 20))
            
            current_time = time.time()
            if self.show_bet_subtraction and (current_time - self.bet_timestamp) < 3:
                bet_text = font_tiny.render(f"-{self.current_bet}", True, RED)
                screen.blit(bet_text, (SCREEN_WIDTH - balance_text.get_width() + 10, 25))
        
    def draw_main_menu(self, theme):
        self.draw_grid(theme)
        
        menu_bg = self.create_menu_background(theme)
        screen.blit(menu_bg, (0, 0))
        
        self.draw_balance(theme)
        
        title = font_large.render("КОСТЯШКИ", True, theme["accent_color"])
        title_x = SCREEN_WIDTH // 2
        title_y = SCREEN_HEIGHT * 0.2
        screen.blit(title, (title_x - title.get_width()//2, title_y))
        
        self.play_button.draw(screen, theme)
        self.settings_button.draw(screen, theme)
        self.quit_button.draw(screen, theme)
        
    def draw_settings_menu(self, theme):
        self.draw_grid(theme)
        self.draw_balance(theme)
        
        title = font_large.render("НАСТРОЙКИ", True, theme["accent_color"])
        screen.blit(title, (SCREEN_WIDTH//2 - title.get_width()//2, 150))
        
        self.rules_button.draw(screen, theme)
        self.theme_button.draw(screen, theme)
        
        fs_text = "ПОЛНЫЙ ЭКРАН: ВКЛ" if self.fullscreen else "ПОЛНЫЙ ЭКРАН: ВЫКЛ"
        self.fullscreen_button.text = fs_text
        self.fullscreen_button.draw(screen, theme)
        
        self.back_button.draw(screen, theme)
        
    def draw_theme_select(self, theme):
        self.draw_grid(theme)
        self.draw_balance(theme)
        
        title = font_large.render("ВЫБЕРИТЕ ТЕМУ", True, theme["accent_color"])
        screen.blit(title, (SCREEN_WIDTH//2 - title.get_width()//2, 100))
        
        for i, button in enumerate(self.theme_buttons):
            button_color = theme["button_hover"] if list(THEMES.keys())[i] == self.current_theme else None
            button.draw(screen, {**theme, "button_color": button_color} if button_color else theme)
        
        self.back_button.draw(screen, theme)
        
    def draw_rules(self, theme):
        self.draw_grid(theme)
        self.draw_balance(theme)
        
        title = font_large.render("ПРАВИЛА ИГРЫ", True, theme["accent_color"])
        screen.blit(title, (SCREEN_WIDTH//2 - title.get_width()//2, 80))
        
        rules = [
            "1. Начальный баланс: 200 монет",
            "2. Минимальная ставка: 10 монет",
            "3. Выберите коэффициент и введите числа:",
            "   • 1.5x - 4 числа (от 2 до 12)",
            "   • 2x - 3 числа (от 2 до 12)",
            "   • 3x - 2 числа (от 2 до 12)",
            "   • 10x - 1 число (от 2 до 12)",
            "   • 100x - 2 числа (от 1 до 6)",
            "4. Если угадаете число - получаете выигрыш!",
            "5. При выходе половина заработка сохраняется"
        ]
        
        for i, rule in enumerate(rules):
            rule_text = font_small.render(rule, True, theme["text_color"])
            screen.blit(rule_text, (SCREEN_WIDTH//2 - 300, 150 + i * 40))
        
        self.back_button.draw(screen, theme)
    
    def draw_bet_screen(self, theme):
        self.draw_grid(theme)
        self.draw_balance(theme)
        
        title = font_large.render("РАЗМЕСТИТЕ СТАВКУ", True, theme["accent_color"])
        screen.blit(title, (SCREEN_WIDTH//2 - title.get_width()//2, 100))
        
        # Изменен текст на "Напишите ставку:"
        bet_text = font_medium.render("Напишите ставку:", True, theme["text_color"])
        screen.blit(bet_text, (SCREEN_WIDTH//2 - 150, SCREEN_HEIGHT//2 - 120))
        
        # Текст про минимальную ставку
        min_bet_text = font_small.render("(мин. 10 монет)", True, theme["text_color"])
        screen.blit(min_bet_text, (SCREEN_WIDTH//2 - min_bet_text.get_width()//2, SCREEN_HEIGHT//2 - 10))
        
        self.bet_input.draw(screen, theme)
        self.confirm_bet_button.draw(screen, theme)
        
        if self.current_bet > 0:
            bet_info = font_small.render(f"Текущая ставка: {self.current_bet}", True, theme["text_color"])
            screen.blit(bet_info, (SCREEN_WIDTH//2 - 100, SCREEN_HEIGHT//2 + 80))
    
    def draw_multiplier_select(self, theme):
        self.draw_grid(theme)
        self.draw_balance(theme)
        
        title = font_large.render("ВЫБЕРИТЕ КОЭФФИЦИЕНТ", True, theme["accent_color"])
        screen.blit(title, (SCREEN_WIDTH//2 - title.get_width()//2, 100))
        
        for button in self.multiplier_buttons:
            button.draw(screen, theme)
    
    def draw_number_select(self, theme):
        self.draw_grid(theme)
        self.draw_balance(theme)
        
        title = font_large.render("ВВЕДИТЕ ЧИСЛА", True, theme["accent_color"])
        screen.blit(title, (SCREEN_WIDTH//2 - title.get_width()//2, 100))
        
        if not self.number_inputs:
            num_inputs = 4
            if self.selected_multiplier == "2x":
                num_inputs = 3
            elif self.selected_multiplier == "3x":
                num_inputs = 2
            elif self.selected_multiplier == "10x":
                num_inputs = 1
            elif self.selected_multiplier == "100x":
                num_inputs = 2
            
            start_x = SCREEN_WIDTH//2 - (num_inputs * 60)//2
            for i in range(num_inputs):
                self.number_inputs.append(InputBox(start_x + i * 60, SCREEN_HEIGHT//2 - 50, 50, 40))
        
        for input_box in self.number_inputs:
            input_box.draw(screen, theme)
        
        self.confirm_numbers_button.draw(screen, theme)
    
    def draw_roll_screen(self, theme):
        self.draw_grid(theme)
        self.draw_balance(theme)
        
        title = font_large.render("БРОСОК КОСТЕЙ", True, theme["accent_color"])
        screen.blit(title, (SCREEN_WIDTH//2 - title.get_width()//2, 50))
        
        dice1_x = SCREEN_WIDTH//2 - 100
        dice2_x = SCREEN_WIDTH//2 + 40
        dice_y = SCREEN_HEIGHT//2 - 50
        
        self.dice1.draw(screen, dice1_x, dice_y, theme["dice_color1"], WHITE)
        self.dice2.draw(screen, dice2_x, dice_y, theme["dice_color2"], WHITE)
        
        numbers_text = font_medium.render("Ваши числа:", True, theme["text_color"])
        screen.blit(numbers_text, (50, SCREEN_HEIGHT - 150))
        
        start_x = 50
        for i, num in enumerate(self.player_numbers):
            color = GREEN if num in self.guessed_numbers else theme["text_color"]
            num_text = font_medium.render(str(num), True, color)
            screen.blit(num_text, (start_x + i * 40, SCREEN_HEIGHT - 100))
            if color == GREEN:
                pygame.draw.line(screen, GREEN, (start_x + i * 40, SCREEN_HEIGHT - 70), 
                               (start_x + i * 40 + num_text.get_width(), SCREEN_HEIGHT - 70), 2)
        
        if not self.dice1.rolling and not self.dice2.rolling:
            self.roll_button.draw(screen, theme)
        else:
            rolling_text = font_medium.render("Бросаем...", True, theme["accent_color"])
            screen.blit(rolling_text, (SCREEN_WIDTH//2 - rolling_text.get_width()//2, SCREEN_HEIGHT//2 + 120))
        
    def draw_result_screen(self, theme):
        self.draw_grid(theme)
        self.draw_balance(theme)
        
        sum_dice = self.dice1.value + self.dice2.value
        result_text = font_large.render(f"Выпало: {sum_dice}", True, theme["accent_color"])
        screen.blit(result_text, (SCREEN_WIDTH//2 - result_text.get_width()//2, 50))
        
        dice1_x = SCREEN_WIDTH//2 - 100
        dice2_x = SCREEN_WIDTH//2 + 40
        dice_y = SCREEN_HEIGHT//3
        
        self.dice1.draw(screen, dice1_x, dice_y, theme["dice_color1"], WHITE)
        self.dice2.draw(screen, dice2_x, dice_y, theme["dice_color2"], WHITE)
        
        if self.win_amount > 0:
            result_color = GREEN
            result_msg = f"ВЫ ВЫИГРАЛИ: {self.win_amount} монет!"
        else:
            result_color = RED
            result_msg = "ВЫ ПРОИГРАЛИ!"
            
        win_text = font_large.render(result_msg, True, result_color)
        screen.blit(win_text, (SCREEN_WIDTH//2 - win_text.get_width()//2, SCREEN_HEIGHT//2))
        
        if self.guessed_numbers:
            guessed_text = font_medium.render("Угаданные числа:", True, theme["text_color"])
            screen.blit(guessed_text, (SCREEN_WIDTH//2 - 100, SCREEN_HEIGHT//2 + 50))
            
            for i, num in enumerate(self.guessed_numbers):
                num_text = font_medium.render(str(num), True, GREEN)
                screen.blit(num_text, (SCREEN_WIDTH//2 - 50 + i * 40, SCREEN_HEIGHT//2 + 90))
        
        self.continue_button.draw(screen, theme)
        self.exit_button.draw(screen, theme)
    
    def draw_exit_confirm(self, theme):
        self.draw_grid(theme)
        self.draw_balance(theme)
        
        title = font_large.render("ПОДТВЕРДИТЕ ВЫХОД", True, theme["accent_color"])
        screen.blit(title, (SCREEN_WIDTH//2 - title.get_width()//2, SCREEN_HEIGHT//2 - 150))
        
        info_text = font_medium.render(f"Ваш выигрыш: {self.win_amount} монет", True, theme["text_color"])
        screen.blit(info_text, (SCREEN_WIDTH//2 - info_text.get_width()//2, SCREEN_HEIGHT//2 - 80))
        
        save_text = font_medium.render(f"Будет сохранено: {self.win_amount // 2} монет", True, theme["text_color"])
        screen.blit(save_text, (SCREEN_WIDTH//2 - save_text.get_width()//2, SCREEN_HEIGHT//2 - 30))
        
        self.confirm_exit_button.rect.y = SCREEN_HEIGHT//2 + 20
        self.cancel_exit_button.rect.y = SCREEN_HEIGHT//2 + 80
        
        self.confirm_exit_button.draw(screen, theme)
        self.cancel_exit_button.draw(screen, theme)

    def toggle_fullscreen(self):
        self.fullscreen = not self.fullscreen
        if self.fullscreen:
            screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.FULLSCREEN)
        else:
            screen = pygame.display.set_mode((1200, 800))
            
    def handle_events(self):
        mouse_pos = pygame.mouse.get_pos()
        theme = THEMES[self.current_theme]
        
        for event in pygame.event.get():
            if event.type == QUIT:
                pygame.quit()
                sys.exit()
                
            if event.type == KEYDOWN:
                if event.key == K_ESCAPE:
                    if self.state == "main_menu":
                        pygame.quit()
                        sys.exit()
                    else:
                        self.state = "main_menu"
                elif event.key == K_f:
                    self.toggle_fullscreen()
            
            if self.state == "main_menu":
                self.play_button.check_hover(mouse_pos)
                self.settings_button.check_hover(mouse_pos)
                self.quit_button.check_hover(mouse_pos)
                
                if self.play_button.is_clicked(mouse_pos, event):
                    self.state = "bet"
                    self.balance = 200
                    self.current_bet = 0
                    self.player_numbers = []
                    self.guessed_numbers = []
                    self.show_bet_subtraction = False
                    self.roll_started = False
                elif self.settings_button.is_clicked(mouse_pos, event):
                    self.state = "settings"
                elif self.quit_button.is_clicked(mouse_pos, event):
                    pygame.quit()
                    sys.exit()
                    
            elif self.state == "settings":
                self.back_button.check_hover(mouse_pos)
                self.rules_button.check_hover(mouse_pos)
                self.theme_button.check_hover(mouse_pos)
                self.fullscreen_button.check_hover(mouse_pos)
                
                if self.back_button.is_clicked(mouse_pos, event):
                    self.state = "main_menu"
                elif self.rules_button.is_clicked(mouse_pos, event):
                    self.state = "rules"
                elif self.theme_button.is_clicked(mouse_pos, event):
                    self.state = "theme_select"
                elif self.fullscreen_button.is_clicked(mouse_pos, event):
                    self.toggle_fullscreen()
                    
            elif self.state == "theme_select":
                self.back_button.check_hover(mouse_pos)
                for i, button in enumerate(self.theme_buttons):
                    button.check_hover(mouse_pos)
                    if button.is_clicked(mouse_pos, event):
                        self.current_theme = list(THEMES.keys())[i]
                
                if self.back_button.is_clicked(mouse_pos, event):
                    self.state = "settings"
                    
            elif self.state == "rules":
                self.back_button.check_hover(mouse_pos)
                if self.back_button.is_clicked(mouse_pos, event):
                    self.state = "settings"
                    
            elif self.state == "bet":
                self.bet_input.handle_event(event)
                self.confirm_bet_button.check_hover(mouse_pos)
                
                if self.confirm_bet_button.is_clicked(mouse_pos, event):
                    bet = self.bet_input.get_value()
                    if bet >= 10 and bet <= self.balance:
                        self.current_bet = bet
                        self.balance -= bet
                        self.show_bet_subtraction = True
                        self.bet_timestamp = time.time()
                        self.state = "multiplier_select"
                        
            elif self.state == "multiplier_select":
                for i, button in enumerate(self.multiplier_buttons):
                    button.check_hover(mouse_pos)
                    if button.is_clicked(mouse_pos, event):
                        multipliers = ["1.5x", "2x", "3x", "10x", "100x"]
                        self.selected_multiplier = multipliers[i]
                        self.state = "number_select"
                        self.number_inputs = []
                        
            elif self.state == "number_select":
                for input_box in self.number_inputs:
                    input_box.handle_event(event)
                    
                self.confirm_numbers_button.check_hover(mouse_pos)
                if self.confirm_numbers_button.is_clicked(mouse_pos, event):
                    self.player_numbers = [box.get_value() for box in self.number_inputs]
                    valid_numbers = True
                    
                    if self.selected_multiplier == "100x":
                        valid_numbers = all(1 <= num <= 6 for num in self.player_numbers)
                    else:
                        valid_numbers = all(2 <= num <= 12 for num in self.player_numbers)
                    
                    if valid_numbers and len(set(self.player_numbers)) == len(self.player_numbers):
                        self.state = "roll"
                        self.roll_started = False
                        
            elif self.state == "roll":
                if not self.dice1.rolling and not self.dice2.rolling:
                    self.roll_button.check_hover(mouse_pos)
                    if self.roll_button.is_clicked(mouse_pos, event):
                        self.dice1.roll()
                        self.dice2.roll()
                        self.roll_started = True
                    
            elif self.state == "result":
                self.continue_button.check_hover(mouse_pos)
                self.exit_button.check_hover(mouse_pos)
                
                if self.continue_button.is_clicked(mouse_pos, event):
                    self.state = "bet"
                    self.current_bet = 0
                    self.player_numbers = []
                    self.guessed_numbers = []
                    self.roll_started = False
                elif self.exit_button.is_clicked(mouse_pos, event):
                    self.state = "exit_confirm"
                    
            elif self.state == "exit_confirm":
                self.confirm_exit_button.check_hover(mouse_pos)
                self.cancel_exit_button.check_hover(mouse_pos)
                
                if self.confirm_exit_button.is_clicked(mouse_pos, event):
                    self.total_balance += self.win_amount // 2
                    self.save_balance()
                    self.state = "main_menu"
                elif self.cancel_exit_button.is_clicked(mouse_pos, event):
                    self.state = "result"

    def run(self):
        running = True
        while running:
            self.handle_events()
            
            if self.state == "roll":
                if self.dice1.rolling or self.dice2.rolling:
                    dice1_finished = self.dice1.update()
                    dice2_finished = self.dice2.update()
                    if dice1_finished and dice2_finished:
                        sum_dice = self.dice1.value + self.dice2.value
                        self.guessed_numbers = [num for num in self.player_numbers if num == sum_dice]
                        
                        if self.guessed_numbers:
                            if self.selected_multiplier == "1.5x":
                                self.win_amount = int(self.current_bet * 1.5)
                            elif self.selected_multiplier == "2x":
                                self.win_amount = self.current_bet * 2
                            elif self.selected_multiplier == "3x":
                                self.win_amount = self.current_bet * 3
                            elif self.selected_multiplier == "10x":
                                self.win_amount = self.current_bet * 10
                            elif self.selected_multiplier == "100x":
                                if self.dice1.value in self.player_numbers and self.dice2.value in self.player_numbers:
                                    self.win_amount = self.current_bet * 100
                                else:
                                    self.win_amount = 0
                            self.balance += self.win_amount
                        else:
                            self.win_amount = 0
                        
                        self.state = "result"
            
            theme = THEMES[self.current_theme]
            screen.fill(theme["bg_color"])
            
            if self.state == "main_menu":
                self.draw_main_menu(theme)
            elif self.state == "settings":
                self.draw_settings_menu(theme)
            elif self.state == "theme_select":
                self.draw_theme_select(theme)
            elif self.state == "rules":
                self.draw_rules(theme)
            elif self.state == "bet":
                self.draw_bet_screen(theme)
            elif self.state == "multiplier_select":
                self.draw_multiplier_select(theme)
            elif self.state == "number_select":
                self.draw_number_select(theme)
            elif self.state == "roll":
                self.draw_roll_screen(theme)
            elif self.state == "result":
                self.draw_result_screen(theme)
            elif self.state == "exit_confirm":
                self.draw_exit_confirm(theme)
            
            pygame.display.flip()
            clock.tick(FPS)

if __name__ == "__main__":
    game = Game()
    game.run()