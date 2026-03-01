import pygame
import random
import sys
import os

# Инициализация Pygame
pygame.init()
pygame.mixer.init()

# Константы экрана
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 700
MARGIN = 10

# === Файл для сохранения рекордов ===
SCORES_FILE = "best_scores.txt"

# === Конфигурация уровней сложности ===
LEVELS = {
    "easy": {
        "name": "Лёгкий",
        "cols": 3,
        "rows": 2,
        "pairs": 3,
        "card_width": 120,
        "card_height": 150,
        "description": "3 пары"
    },
    "medium": {
        "name": "Средний",
        "cols": 4,
        "rows": 4,
        "pairs": 8,
        "card_width": 100,
        "card_height": 130,
        "description": "8 пар"
    },
    "hard": {
        "name": "Сложный",
        "cols": 5,
        "rows": 4,
        "pairs": 10,
        "card_width": 90,
        "card_height": 120,
        "description": "10 пар"
    }
}

# === ТЕМЫ ОФОРМЛЕНИЯ ===
THEMES = {
    "classic": {
        "name": "Классика",
        "symbols": [
            "Москва", "Ташкент", "Шанхай", "Токио", "Варшава", "Рим",
            "Баку", "Париж", "Минск", "Пекин", "Сидней", "Дели",
            "Казань", "Уфа", "Самара", "Дакка", "Каир", "Мехико"
        ],
        "colors": {
            "back": (88, 166, 255),
            "front": (255, 255, 255),
            "text": (0, 0, 0),
            "border": (60, 140, 220),
            "border_selected": (255, 255, 100)
        },
        "font": "arial"
    },
    "neon": {
        "name": "Неон",
        "symbols": ["A", "B", "C", "D", "E", "F", "G", "H", "I", "J", "K", "L", "M", "N", "O", "P", "Q", "R"],
        "colors": {
            "back": (20, 20, 40),
            "front": (0, 0, 0),
            "text": (0, 255, 255),
            "border": (0, 255, 255),
            "border_selected": (255, 0, 255)
        },
        "font": "arial"
    },
    "animals": {
        "name": "Животные",
        "symbols": ["🐶", "🐱", "🐭", "🐹", "🦊", "🐻", "🐼", "🐯", "🦁", "🐮", "🐷", "🐸", "🐵", "🐧", "🐦"],
        "colors": {
            "back": (255, 165, 0),
            "front": (255, 255, 255),
            "text": (0, 0, 0),
            "border": (200, 100, 0),
            "border_selected": (255, 255, 0)
        },
        "font": "segoeuisymbol"
    },
    "minimal": {
        "name": "Минимализм",
        "symbols": ["●", "■", "▲", "★", "◆", "▼", "❖", "⬟", "⬡", "⬢", "⬣"],
        "colors": {
            "back": (200, 200, 200),
            "front": (240, 240, 240),
            "text": (50, 50, 50),
            "border": (150, 150, 150),
            "border_selected": (0, 0, 0)
        },
        "font": "segoeuisymbol"
    }
}

# Цвета интерфейса (не зависят от темы карточек)
BACKGROUND = (40, 44, 52)
TEXT_COLOR = (255, 255, 255)
HIGHLIGHT = (255, 255, 100)
SUCCESS = (100, 255, 150)
BUTTON_COLOR = (70, 130, 200)
BUTTON_HOVER = (100, 160, 230)
RECORD_COLOR = (255, 215, 0)  # Золотой для рекордов

# === Машина конечных состояний ===
STATE_LEVEL_SELECT = "level_select"
STATE_PLAYING = "playing"
STATE_WAITING_FOR_REVEAL = "waiting_for_reveal"
STATE_GAME_OVER = "game_over"

# Создание экрана
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Memory")
clock = pygame.time.Clock()

# Шрифты интерфейса
font = pygame.font.SysFont("Arial", 28)
small_font = pygame.font.SysFont("Arial", 24)
title_font = pygame.font.SysFont("Arial", 48, bold=True)
hint_font = pygame.font.SysFont("Arial", 20)

# Шрифты для карточек различных тем
card_fonts = {
    "arial": pygame.font.SysFont("Arial", 32),
    "segoeuisymbol": pygame.font.SysFont("segoeuisymbol", 64)
}

# === Звуковое сопровождение ===
def load_sound(filename):
    try:
        return pygame.mixer.Sound(filename)
    except (pygame.error, FileNotFoundError):
        return None

sounds = {
    'click': load_sound('click.wav'),
    'match': load_sound('match.wav'),
    'new_record': load_sound('new_record.wav')
}

def play_sound(sound_name):
    sound = sounds.get(sound_name)
    if sound:
        sound.play()

# === Функция склонения слова "ход" ===
def decline_moves(n):
    """Склоняет слово 'ход' в зависимости от числа"""
    n = abs(n) % 100
    n1 = n % 10
    if n > 10 and n < 20:
        return "ходов"
    if n1 > 1 and n1 < 5:
        return "хода"
    if n1 == 1:
        return "ход"
    return "ходов"

# === СИСТЕМА ЛУЧШИХ РЕЗУЛЬТАТОВ ===
def load_best_scores():
    """Загружает рекорды из текстового файла"""
    scores = {level: None for level in LEVELS}
    if os.path.exists(SCORES_FILE):
        try:
            with open(SCORES_FILE, 'r', encoding='utf-8') as f:
                for line in f:
                    line = line.strip()
                    if ':' in line:
                        level, score = line.split(':', 1)
                        level = level.strip()
                        score = score.strip()
                        if level in scores and score.isdigit():
                            scores[level] = int(score)
        except (IOError, ValueError):
            pass
    return scores

def save_best_scores(scores):
    """Сохраняет рекорды в текстовый файл"""
    try:
        with open(SCORES_FILE, 'w', encoding='utf-8') as f:
            for level, score in scores.items():
                if score is not None:
                    f.write(f"{level}: {score}\n")
    except IOError:
        pass

def update_best_score(scores, level, moves):
    """Обновляет рекорд если текущий результат лучше"""
    current_best = scores.get(level)
    if current_best is None or moves < current_best:
        scores[level] = moves
        save_best_scores(scores)
        return True
    return False

# Класс карточки
class Card:
    def __init__(self, x, y, symbol, width, height, theme_colors, card_font):
        self.rect = pygame.Rect(x, y, width, height)
        self.symbol = symbol
        self.revealed = False
        self.matched = False
        self.scale = 1.0
        self.target_scale = 1.0
        self.animating = False
        self.anim_start_time = 0
        self.anim_duration = 150
        # Цвета темы
        self.colors = theme_colors
        # Шрифт для этой карточки
        self.card_font = card_font

    def start_reveal_animation(self):
        self.animating = True
        self.anim_start_time = pygame.time.get_ticks()
        self.target_scale = 1.15

    def start_hide_animation(self):
        self.animating = True
        self.anim_start_time = pygame.time.get_ticks()
        self.target_scale = 1.0

    def update_animation(self):
        if not self.animating:
            return
        current_time = pygame.time.get_ticks()
        elapsed = current_time - self.anim_start_time
        if elapsed >= self.anim_duration:
            self.scale = self.target_scale
            self.animating = False
        else:
            progress = elapsed / self.anim_duration
            if progress < 0.5:
                progress = 2 * progress * progress
            else:
                progress = -1 + (4 - 2 * progress) * progress
            self.scale = 1.0 + (self.target_scale - 1.0) * progress

    def draw(self):
        self.update_animation()
        scaled_width = int(self.rect.width * self.scale)
        scaled_height = int(self.rect.height * self.scale)
        scaled_rect = pygame.Rect(
            self.rect.x + (self.rect.width - scaled_width) // 2,
            self.rect.y + (self.rect.height - scaled_height) // 2,
            scaled_width,
            scaled_height
        )
        # Отрисовка в зависимости от состояния
        if self.matched:
            pygame.draw.rect(screen, SUCCESS, scaled_rect, border_radius=10)
            pygame.draw.rect(screen, (80, 220, 120), scaled_rect, 3, border_radius=10)
            text = self.card_font.render(self.symbol, True, TEXT_COLOR)
        elif self.revealed:
            pygame.draw.rect(screen, self.colors["front"], scaled_rect, border_radius=10)
            pygame.draw.rect(screen, self.colors["border"], scaled_rect, 3, border_radius=10)
            text = self.card_font.render(self.symbol, True, self.colors["text"])
        else:
            pygame.draw.rect(screen, self.colors["back"], scaled_rect, border_radius=10)
            pygame.draw.rect(screen, self.colors["border"], scaled_rect, 3, border_radius=10)
            # Декор на рубашке
            pygame.draw.circle(screen, (255, 255, 255), scaled_rect.center, 20, 3)
            text = None
        if text:
            text_rect = text.get_rect(center=scaled_rect.center)
            screen.blit(text, text_rect)

    def is_clicked(self, pos):
        return self.rect.collidepoint(pos) and not self.matched

    def reveal(self):
        self.revealed = True
        self.start_reveal_animation()

    def hide(self):
        self.revealed = False
        self.start_hide_animation()

    def mark_matched(self):
        self.matched = True
        self.revealed = True

# Создание карточек
def create_cards(level_config, theme_config):
    # Выбираем символы из темы
    available_symbols = theme_config["symbols"]
    # Если символов в теме меньше чем нужно, дублируем список
    while len(available_symbols) < level_config["pairs"]:
        available_symbols += theme_config["symbols"]
    shuffled_symbols = random.sample(available_symbols, level_config["pairs"]) * 2
    random.shuffle(shuffled_symbols)
    # Получаем шрифт для этой темы
    font_name = theme_config.get("font", "arial")
    card_font = card_fonts.get(font_name, card_fonts["arial"])
    cards = []
    cols = level_config["cols"]
    rows = level_config["rows"]
    card_w = level_config["card_width"]
    card_h = level_config["card_height"]
    grid_width = cols * card_w + (cols - 1) * MARGIN
    grid_height = rows * card_h + (rows - 1) * MARGIN
    start_x = (SCREEN_WIDTH - grid_width) // 2
    start_y = (SCREEN_HEIGHT - grid_height) // 2 + 50
    for row in range(rows):
        for col in range(cols):
            x = start_x + col * (card_w + MARGIN)
            y = start_y + row * (card_h + MARGIN)
            index = row * cols + col
            # Передаем цвета темы и шрифт в карточку
            cards.append(Card(x, y, shuffled_symbols[index], card_w, card_h, theme_config["colors"], card_font))
    return cards

# Класс кнопки
class Button:
    def __init__(self, x, y, width, height, text, action=None):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.action = action
        self.hovered = False

    def draw(self):
        color = BUTTON_HOVER if self.hovered else BUTTON_COLOR
        pygame.draw.rect(screen, color, self.rect, border_radius=10)
        pygame.draw.rect(screen, TEXT_COLOR, self.rect, 3, border_radius=10)
        text = font.render(self.text, True, TEXT_COLOR)
        text_rect = text.get_rect(center=self.rect.center)
        screen.blit(text, text_rect)

    def is_hovered(self, pos):
        self.hovered = self.rect.collidepoint(pos)
        return self.hovered

    def is_clicked(self, pos):
        return self.rect.collidepoint(pos)

# Сброс состояния игры
def reset_game_state(level_key, theme_key):
    level_config = LEVELS[level_key]
    theme_config = THEMES[theme_key]
    cards = create_cards(level_config, theme_config)
    return {
        "cards": cards,
        "selected_cards": [],
        "moves": 0,
        "pairs_found": 0,
        "state": STATE_PLAYING,
        "hide_timer": 0,
        "level": level_key,
        "theme": theme_key,
        "HIDE_DELAY": 1000,
        "new_record": False
    }

# Отрисовка меню выбора уровня с рекордами и темами
def draw_level_select_menu(selected_level, selected_theme, best_scores):
    screen.fill(BACKGROUND)
    title = title_font.render("Выберите уровень и тему", True, (255, 255, 100))
    screen.blit(title, (SCREEN_WIDTH // 2 - title.get_width() // 2, 30))
    level_buttons = {}
    theme_buttons = {}
    # --- Секция Тем ---
    theme_y = 100
    theme_lbl = small_font.render("Тема оформления:", True, HIGHLIGHT)
    screen.blit(theme_lbl, (SCREEN_WIDTH // 2 - theme_lbl.get_width() // 2, theme_y))
    theme_y += 40
    t_x = SCREEN_WIDTH // 2 - 300
    for key, config in THEMES.items():
        btn = Button(t_x, theme_y, 145, 50, config["name"])
        btn.draw()
        if key == selected_theme:
            pygame.draw.rect(screen, SUCCESS, btn.rect, 4, border_radius=10)
        theme_buttons[key] = btn
        t_x += 150
    # --- Секция Уровней ---
    y_pos = 200
    level_lbl = small_font.render("Сложность:", True, HIGHLIGHT)
    screen.blit(level_lbl, (SCREEN_WIDTH // 2 - level_lbl.get_width() // 2, y_pos))
    y_pos += 40
    for key, config in LEVELS.items():
        btn_text = f"{config['name']} ({config['description']})"
        btn = Button(SCREEN_WIDTH // 2 - 200, y_pos, 400, 60, btn_text)
        btn.draw()
        best = best_scores.get(key)
        if best is not None:
            record_txt = small_font.render(f"Рекорд: {best} {decline_moves(best)}.", True, RECORD_COLOR)
            screen.blit(record_txt, (SCREEN_WIDTH // 2 - record_txt.get_width() // 2, y_pos + 65))
        else:
            record_txt = small_font.render("Рекорд: —", True, (150, 150, 150))
            screen.blit(record_txt, (SCREEN_WIDTH // 2 - record_txt.get_width() // 2, y_pos + 65))
        if key == selected_level:
            pygame.draw.rect(screen, SUCCESS, btn.rect, 4, border_radius=10)
        level_buttons[key] = btn
        y_pos += 100
    hint = hint_font.render("Нажмите чтобы выбрать, затем игра начнется автоматически", True, (200, 200, 200))
    screen.blit(hint, (SCREEN_WIDTH // 2 - hint.get_width() // 2, SCREEN_HEIGHT - 40))
    return level_buttons, theme_buttons

# 🏆 Отрисовка HUD с рекордом
def draw_hud(level_config, moves, pairs_found, best_score, theme_config):
    # Уровень
    level_text = small_font.render(f"Уровень: {level_config['name']}", True, HIGHLIGHT)
    screen.blit(level_text, (20, 20))
    # Тема
    theme_text = small_font.render(f"Тема: {theme_config['name']}", True, (200, 200, 200))
    screen.blit(theme_text, (20, 45))
    # Статистика
    moves_text = small_font.render(f"Ходы: {moves} {decline_moves(moves)}", True, TEXT_COLOR)
    pairs_text = small_font.render(f"Пары: {pairs_found}/{level_config['pairs']}", True, TEXT_COLOR)
    screen.blit(moves_text, (20, 75))
    screen.blit(pairs_text, (20, 105))
    # 🏆 Лучший результат
    if best_score is not None:
        best_text = small_font.render(f"Рекорд: {best_score} {decline_moves(best_score)}", True, RECORD_COLOR)
        screen.blit(best_text, (20, 135))
    # Подсказки справа
    hint1 = hint_font.render("R — рестарт", True, (200, 200, 200))
    hint2 = hint_font.render("L — меню", True, (200, 200, 200))
    hint3 = hint_font.render("ESC — выход", True, (200, 200, 200))
    screen.blit(hint1, (SCREEN_WIDTH - hint1.get_width() - 20, 20))
    screen.blit(hint2, (SCREEN_WIDTH - hint2.get_width() - 20, 40))
    screen.blit(hint3, (SCREEN_WIDTH - hint3.get_width() - 20, 60))

# 🏆 Отрисовка экрана завершения с рекордом
def draw_game_over_screen(game, level_config, best_scores, theme_config):
    overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 180))
    screen.blit(overlay, (0, 0))
    current_best = best_scores.get(game["level"])
    is_new_record = current_best is None or game["moves"] < current_best
    if is_new_record and game["moves"] > 0:
        new_rec_title = title_font.render("НОВЫЙ РЕКОРД! ", True, RECORD_COLOR)
        screen.blit(new_rec_title, (SCREEN_WIDTH // 2 - new_rec_title.get_width() // 2, SCREEN_HEIGHT // 2 - 120))
        update_best_score(best_scores, game["level"], game["moves"])
        play_sound('new_record')
    else:
        win_text = font.render(" Поздравляем! ", True, (255, 255, 100))
        screen.blit(win_text, (SCREEN_WIDTH // 2 - win_text.get_width() // 2, SCREEN_HEIGHT // 2 - 100))
    level_txt = font.render(f"Уровень: {level_config['name']}", True, TEXT_COLOR)
    screen.blit(level_txt, (SCREEN_WIDTH // 2 - level_txt.get_width() // 2, SCREEN_HEIGHT // 2 - 40))
    moves_txt = font.render(f"Ваши ходы: {game['moves']} {decline_moves(game['moves'])}", True, TEXT_COLOR)
    screen.blit(moves_txt, (SCREEN_WIDTH // 2 - moves_txt.get_width() // 2, SCREEN_HEIGHT // 2))
    best = best_scores.get(game["level"])
    if best is not None:
        best_txt = small_font.render(f" Лучший результат: {best} {decline_moves(best)}.", True, RECORD_COLOR)
        screen.blit(best_txt, (SCREEN_WIDTH // 2 - best_txt.get_width() // 2, SCREEN_HEIGHT // 2 + 50))
    # Кнопки
    restart_rect = pygame.Rect(SCREEN_WIDTH // 2 - 100, SCREEN_HEIGHT - 100, 200, 50)
    pygame.draw.rect(screen, SUCCESS, restart_rect, border_radius=10)
    restart_label = font.render("Играть снова", True, (0, 0, 0))
    screen.blit(restart_label, (restart_rect.centerx - restart_label.get_width() // 2,
                                  restart_rect.centery - restart_label.get_height() // 2))
    level_btn_rect = pygame.Rect(SCREEN_WIDTH // 2 - 100, SCREEN_HEIGHT - 160, 200, 50)
    pygame.draw.rect(screen, BUTTON_COLOR, level_btn_rect, border_radius=10)
    level_label = font.render("Сменить уровень", True, TEXT_COLOR)
    screen.blit(level_label, (level_btn_rect.centerx - level_label.get_width() // 2,
                              level_btn_rect.centery - level_label.get_height() // 2))
    return restart_rect, level_btn_rect

# Основная функция
def main():
    best_scores = load_best_scores()
    current_level = "medium"
    current_theme = "animals"  # Тема по умолчанию
    game = reset_game_state(current_level, current_theme)
    running = True
    while running:
        mouse_pos = pygame.mouse.get_pos()
        level_config = LEVELS[game["level"]]
        theme_config = THEMES[game["theme"]]
        best_score = best_scores.get(game["level"])
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_1:
                    current_level = "easy"
                    game = reset_game_state(current_level, current_theme)
                elif event.key == pygame.K_2:
                    current_level = "medium"
                    game = reset_game_state(current_level, current_theme)
                elif event.key == pygame.K_3:
                    current_level = "hard"
                    game = reset_game_state(current_level, current_theme)
                elif event.key == pygame.K_l:
                    game["state"] = STATE_LEVEL_SELECT
                elif event.key == pygame.K_r:
                    play_sound('click')
                    game = reset_game_state(game["level"], game["theme"])
                elif event.key == pygame.K_ESCAPE:
                    running = False
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                # Обработка кликов в меню выбора
                if game["state"] == STATE_LEVEL_SELECT:
                    level_buttons, theme_buttons = draw_level_select_menu(current_level, current_theme, best_scores)
                    # Проверка клика по темам
                    for key, btn in theme_buttons.items():
                        if btn.is_clicked(mouse_pos):
                            play_sound('click')
                            current_theme = key
                            break
                    # Проверка клика по уровням (запуск игры)
                    for key, btn in level_buttons.items():
                        if btn.is_clicked(mouse_pos):
                            current_level = key
                            game = reset_game_state(current_level, current_theme)
                            break
                    continue
                # Обработка кликов в Game Over
                if game["state"] == STATE_GAME_OVER:
                    restart_rect, level_btn_rect = draw_game_over_screen(game, level_config, best_scores, theme_config)
                    if restart_rect.collidepoint(mouse_pos):
                        play_sound('click')
                        game = reset_game_state(game["level"], game["theme"])
                    if level_btn_rect.collidepoint(mouse_pos):
                        play_sound('click')
                        game["state"] = STATE_LEVEL_SELECT
                # Обработка кликов во время игры
                if game["state"] == STATE_PLAYING:
                    for card in game["cards"]:
                        if card.is_clicked(mouse_pos) and not card.revealed and not card.matched:
                            play_sound('click')
                            card.reveal()
                            game["selected_cards"].append(card)
                            game["moves"] += 1
                            if len(game["selected_cards"]) == 2:
                                game["state"] = STATE_WAITING_FOR_REVEAL
                                card1, card2 = game["selected_cards"]
                                if card1.symbol == card2.symbol:
                                    play_sound('match')
                                    card1.mark_matched()
                                    card2.mark_matched()
                                    game["pairs_found"] += 1
                                    game["selected_cards"].clear()
                                    game["state"] = STATE_PLAYING
                                    if game["pairs_found"] == level_config["pairs"]:
                                        game["state"] = STATE_GAME_OVER
                                        if update_best_score(best_scores, game["level"], game["moves"]):
                                            game["new_record"] = True
                                else:
                                    play_sound('mismatch')
                                    game["hide_timer"] = pygame.time.get_ticks() + game["HIDE_DELAY"]
        # Логика таймера переворота
        if game["state"] == STATE_WAITING_FOR_REVEAL:
            if pygame.time.get_ticks() >= game["hide_timer"]:
                for card in game["selected_cards"]:
                    card.hide()
                game["selected_cards"].clear()
                game["state"] = STATE_PLAYING
        # Отрисовка
        screen.fill(BACKGROUND)
        if game["state"] == STATE_LEVEL_SELECT:
            draw_level_select_menu(current_level, current_theme, best_scores)
            pygame.display.flip()
            clock.tick(60)
            continue
        title = font.render("Memory", True, TEXT_COLOR)
        screen.blit(title, (SCREEN_WIDTH // 2 - title.get_width() // 2, 30))
        for card in game["cards"]:
            # Подсветка при наведении
            if (card.rect.collidepoint(mouse_pos) and not card.matched and
                    game["state"] == STATE_PLAYING and not card.revealed):
                pygame.draw.rect(screen, theme_config["colors"]["border_selected"], card.rect.inflate(6, 6), border_radius=12)
            card.draw()
        draw_hud(level_config, game["moves"], game["pairs_found"], best_score, theme_config)
        if game["state"] == STATE_GAME_OVER:
            draw_game_over_screen(game, level_config, best_scores, theme_config)
        pygame.display.flip()
        clock.tick(60)
    save_best_scores(best_scores)
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()