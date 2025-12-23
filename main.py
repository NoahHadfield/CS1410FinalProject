from generators import SudokuGenerator, PlayerSudoku
from player import Player
import pygame
import sys
import time
import math
import csv

pygame.init()
pygame.mixer.init()
dim_x = 1600
dim_y = 1080

"""
Audio
"""
music = pygame.mixer.music
music.load("sounds/background_music.mp3")  # https://pixabay.com/music/video-games-funny-bgm-240795/ -- music source
music.play(-1)
music.set_volume(0)

beep = pygame.mixer.Sound("sounds/beep.mp3")

"""
Display and Sprites
"""

pygame.display.set_icon(pygame.image.load("images/icon.png"))

# Menu
screen = pygame.display.set_mode((dim_x, dim_y))
pygame.display.set_caption("Sudoku!")

# Game


start_sequence_active = True

board_sprite_scale_x = 500
board_sprite_scale_y = 500

original_board_sprite = pygame.image.load("images/sudoku_board.png").convert_alpha()
board_sprite = original_board_sprite.copy()
board_sprite = pygame.transform.scale(board_sprite, (board_sprite_scale_x, board_sprite_scale_y))
board_rect_x = dim_x - 400
board_motions = 80
board_rect = board_sprite.get_rect(center=(board_rect_x, dim_y / 2))

heart_sprite = pygame.image.load("images/heart.png").convert_alpha()
heart_sprite = pygame.transform.scale(heart_sprite, (140, 80))

empty_heart_sprite = pygame.image.load("images/empty_heart.png").convert_alpha()
empty_heart_sprite = pygame.transform.scale(empty_heart_sprite, (140, 80))

# Start

start_icon_sprite = pygame.transform.scale(pygame.image.load("images/start.png"), (80, 80))
start_icon_rect = start_icon_sprite.get_rect(center=(260, dim_y / 2 - 20))

# Leaderboard
lb_icon_sprite = pygame.transform.scale(pygame.image.load("images/lb_icon.png"), (80, 80))
lb_icon_rect = lb_icon_sprite.get_rect(center=(480, dim_y / 2 + 40))

shade = pygame.Surface((dim_x, dim_y), pygame.SRCALPHA)
shade_fill = 0

"""
Text
"""

title_font = pygame.font.Font("fonts/title_font.TTF", 64)
casual_font = pygame.font.Font("fonts/dogicapixel.ttf", 45)
box_font = pygame.font.Font("fonts/dogicapixel.ttf", 50)
casual_font_small = pygame.font.Font("fonts/dogicapixel.ttf", 20)
action_font_size = 64
action_font_opacity = 255
action_font = pygame.font.Font("fonts/dogicapixel.ttf", action_font_size)

casual_font_underlined = pygame.font.Font("fonts/dogicapixel.ttf", 45)
casual_font_underlined_small = pygame.font.Font("fonts/dogicapixel.ttf", 20)
casual_font_underlined.set_underline(True)
casual_font_underlined_small.set_underline(True)

# Title
title_text = "Sudoku!"
title_characters = []
starting_x = 800 - (len(title_text) * 40 // 2)

for i, char in enumerate(title_text):
    title_surface = title_font.render(char, True, (0, 0, 0))
    title_rect = title_surface.get_rect(midtop=(starting_x + i * 60, 100))
    title_characters.append((title_surface, title_rect, i))

credit_surface = casual_font_small.render("Noah Hadfield | CS 1410: OOP | Prof. Zaman", True, (0, 0, 0))
credit_rect = credit_surface.get_rect(bottomleft=(0, dim_y))

credit_date = casual_font_small.render("Apr. 30, 2025", True, (0, 0, 0))
credit_date_rect = credit_surface.get_rect(bottomright=(2030, dim_y))

# Game

rsg_vals = ["Ready!", "Set!", "Go!"]

guide_surface = casual_font_underlined_small.render("Input a number (1-9).", True, (0, 0, 0))
guide_rect = guide_surface.get_rect(bottomleft=(10, dim_y - 3))

name_input = ["_" for x in range(7)]
typing_index = 0


# Text buttons


# Leaderboard
lb_button_text = "Leaderboard"
lb_button_color = (0, 0, 0)

lb_text_surface = casual_font_underlined.render(lb_button_text, True, lb_button_color)
lb_text_rect = lb_text_surface.get_rect(midleft=(30, dim_y / 2 + 50))

exit_button_text = "Back"
exit_button_color = (255, 255, 255)

exit_text_surface = casual_font_underlined.render(exit_button_text, True, exit_button_color)
exit_text_rect = exit_text_surface.get_rect(topleft=(10, 10))

start_button_text = "Start!"
start_button_color = (0, 0, 0)

start_text_surface = casual_font_underlined.render(start_button_text, True, start_button_color)
start_text_rect = start_text_surface.get_rect(midleft=(30, dim_y / 2 - 20))

"""
Sudoku Board
"""


class InputSquare(PlayerSudoku):
    def __init__(self, square_index):
        self.square_index = square_index
        self.box_dim_xy = (76, 76)
        self.xy_pos = self.get_xy_pos_from_index(square_index)
        self.color = (255, 255, 255)
        self.box = pygame.Rect(self.xy_pos[0], self.xy_pos[1], self.box_dim_xy[0], self.box_dim_xy[1])
        self.can_click = True
        self.square_interacted = False
        self.incorrect_timer = 0

        grid = self.extract_solution()
        row = square_index // 9
        column = square_index % 9
        self.number = grid[row][column]
        grid = self.read_player_board()
        row = square_index // 9
        column = square_index % 9
        self._display_number = grid[row][column]
        if self._display_number != "_":
            self.can_click = False

    def get_xy_pos_from_index(self, square_index):
        abs_xy = (board_rect.topleft[0] + 14, board_rect.topleft[1] + 14)
        box_index_y = square_index // 9
        box_index_x = square_index % 9

        super_box_distance = 6
        box_distance = self.box_dim_xy[0] + 2

        x_pos = box_index_x * box_distance
        x_pos += (box_index_x // 3) * super_box_distance
        x_pos += abs_xy[0]

        y_pos = box_index_y * box_distance
        y_pos += (box_index_y // 3) * super_box_distance
        y_pos += abs_xy[1]

        return [x_pos, y_pos]

    def draw_self(self):
        pygame.draw.rect(screen, self.color, self.box)
        box_surface = box_font.render(self.display_number, True, (0, 0, 0))
        box_rect = box_surface.get_rect(center=self.box.center)
        screen.blit(box_surface, box_rect)

    @property
    def display_number(self):
        if self._display_number == "_":
            return ""

        else:
            return self._display_number

    @display_number.setter
    def display_number(self, value):
        if value != self.number:
            raise ValueError("Display number does not match number.")

        else:
            self._display_number = value
            self.can_click = False
            self.square_interacted = False


"""
States
"""

game_states = {

    "menu": True,
    "game": False,
    "leaderboard": False,
    "failure": False,
    "success": False,
    "record_success": False

}

can_click = {

    "menu": True,
    "game": False

}

"""
Misc Functions
"""
rsg_stage = 0
rsg_timer = 0
rsg_ready = False
rsg_finished = False
sound_played = False


def game_start_sequence():
    global shade_fill, board_rect, board_rect_x, board_sprite, board_motions, game_states, start_sequence_active, board_sprite_scale_x, board_sprite_scale_y, rsg_vals, action_font_size, action_font, rsg_stage, rsg_timer, rsg_ready, beep, action_font_opacity, rsg_finished, sound_played

    if shade_fill < 180:
        shade_fill += 5
    shade.fill((0, 0, 0, shade_fill))

    current_volume = music.get_volume()
    if current_volume > 0:
        music.set_volume(current_volume - 0.01)

    if board_motions > 0:
        board_motions -= 1
        board_sprite_scale_x += 3
        board_sprite_scale_y += 3
        board_sprite = pygame.transform.scale(original_board_sprite, (board_sprite_scale_x, board_sprite_scale_y))
        board_rect_x -= 5
        board_rect = board_sprite.get_rect(center=(board_rect_x, dim_y / 2))
    else:
        rsg_ready = True

    screen.blit(board_sprite, board_rect)
    screen.blit(shade, (0, 0))

    if rsg_stage < 3 and rsg_ready:
        rsg_text = rsg_vals[rsg_stage]
        action_font = pygame.font.Font("fonts/dogicapixel.ttf", action_font_size)
        rsg_surface = action_font.render(rsg_text, True, (255, 255, 255))
        rsg_surface.set_alpha(action_font_opacity)
        rsg_rect = rsg_surface.get_rect(center=(dim_x / 2, dim_y / 2))
        screen.blit(rsg_surface, rsg_rect)

        action_font_size += 2
        rsg_timer += 1
        action_font_opacity -= 8.5

        if not sound_played:
            beep.play()

        sound_played = True

        if rsg_timer > 30:
            rsg_stage += 1
            action_font_size = 64
            action_font_opacity = 255
            rsg_timer = 0
            sound_played = False
    if rsg_stage >= 3:
        if not rsg_finished:
            pygame.mixer.Sound("sounds/start.mp3").play()
            rsg_finished = True

        start_sequence_active = False

        generator = SudokuGenerator()
        player_interface_generator = PlayerSudoku()
        return (generator, player_interface_generator)


def reset_to_menu():
    global board_sprite_scale_x, board_sprite_scale_y, board_sprite, board_rect_x, board_rect
    global start_sequence_active, rsg_stage, rsg_timer, rsg_ready, rsg_finished
    global sound_played, shade_fill, board_motions, exit_button_text, exit_button_color
    global name_input, typing_index
    game_states["menu"] = True
    game_states["game"] = False
    game_states["success"] = False
    game_states["record_success"] = False
    game_states["failure"] = False
    music.set_volume(0.3)
    pygame.mixer.stop()
    name_input = ["_" for x in range(7)]
    typing_index = 0

    board_sprite_scale_x = 500
    board_sprite_scale_y = 500
    board_sprite = pygame.transform.scale(original_board_sprite, (board_sprite_scale_x, board_sprite_scale_y))
    board_rect_x = dim_x - 400
    board_rect = board_sprite.get_rect(center=(board_rect_x, dim_y / 2))

    start_sequence_active = True
    rsg_stage = 0
    rsg_timer = 0
    rsg_ready = False
    rsg_finished = False
    sound_played = False
    shade_fill = 0
    board_motions = 80

    exit_button_text = "Back"
    exit_button_color = (255, 255, 255)


def update_name(original_list):
    char_list = original_list.copy()
    for i, character in enumerate(char_list):
        if character == "_":
            char_list[i] = ""

    name = "".join(char_list)
    name.strip()
    player.name = " ".join(name.split())




"""
Game Loop
"""

clock = pygame.time.Clock()
running = True

while running:
    mouse_pos = pygame.mouse.get_pos()
    mouse_pressed = pygame.mouse.get_pressed()

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        # Buttons
        if event.type == pygame.MOUSEBUTTONDOWN:

            # Leaderboard Buttons
            if lb_text_rect.collidepoint(mouse_pos) and can_click["menu"]:
                print("Leaderboard button interacted with.")
                game_states["leaderboard"] = True
                can_click["menu"] = False

            # Exit buttons
            if exit_text_rect.collidepoint(mouse_pos):
                if game_states["leaderboard"]:
                    print("Exited leaderboard.")
                    game_states["leaderboard"] = False
                    can_click["menu"] = True

                elif game_states["game"] and not game_states["success"]:
                    reset_to_menu()

                elif game_states["success"] or game_states["record_success"]:
                    print(player.name)
                    player.update_leaderboard()
                    reset_to_menu()

            # Game Buttons
            if game_states["game"]:
                if not start_sequence_active:
                    for square in input_squares:
                        if square.box.collidepoint(mouse_pos) and can_click["game"] and square.can_click:
                            square.square_interacted = True


                        elif not square.box.collidepoint(mouse_pos):
                            square.square_interacted = False

            # Start button
            if start_text_rect.collidepoint(mouse_pos) and can_click["menu"]:
                print("Start button interacted with.")
                game_states["menu"] = False
                game_states["game"] = True

        if event.type == pygame.KEYDOWN:
            if game_states["game"]:
                if not start_sequence_active:
                    for square in input_squares:
                        if square.square_interacted and square.can_click:
                            if event.unicode in "123456789":
                                try:
                                    square.display_number = event.unicode
                                except ValueError:
                                    square.incorrect_timer = 30
                                    square.square_interacted = False
                                    player.lives -= 1
                                    if player.lives <= 0:
                                        game_states["failure"] = True
                                        game_states["game"] = False
                                        shade_fill = 0

            if game_states["record_success"]:
                if event.unicode.isalnum() or event.unicode == " ":
                    if typing_index < len(name_input):
                        name_input[typing_index] = event.unicode
                        typing_index += 1
                        update_name(name_input)

                elif event.key == pygame.K_BACKSPACE:
                    if typing_index > 0:
                        typing_index -= 1
                        name_input[typing_index] = '_'
                        update_name(name_input)

    current_time = time.time()
    screen.fill((240, 240, 240))

    if game_states["menu"]:
        # Music
        music.set_volume(0.3)

        # Title

        for surface, rect, i in title_characters:
            offset = math.cos(current_time * 4 + i * 0.5) * 10
            animated_rect = rect.copy()
            animated_rect.y += offset
            screen.blit(surface, animated_rect)

        # Credits
        screen.blit(credit_surface, credit_rect)
        screen.blit(credit_date, credit_date_rect)

        # Gameboard
        screen.blit(board_sprite, board_rect)

        # Start interactions

        screen.blit(start_text_surface, start_text_rect)
        screen.blit(start_icon_sprite, start_icon_rect)

        # Leaderboard interactions

        screen.blit(lb_text_surface, lb_text_rect)
        screen.blit(lb_icon_sprite, lb_icon_rect)
        if game_states["leaderboard"]:

            with open("leaderboard.csv", "r", newline="") as leaderboard:
                leaderboard_players = list(csv.reader(leaderboard))

            if shade_fill < 180:
                shade_fill += 5
            shade.fill((0, 0, 0, shade_fill))
            screen.blit(shade, (0, 0))

            exit_button_color = (255, 255, 255)
            exit_text_surface = casual_font_underlined.render(exit_button_text, True, exit_button_color)
            screen.blit(exit_text_surface, exit_text_rect)

            for i, player_entry in enumerate(leaderboard_players):
                player_name, player_time = player_entry
                lb_players_text = f"{i + 1}. {player_name} - {player_time}"
                lb_players_text_surface = casual_font.render(lb_players_text, True, (255, 255, 255))
                lb_players_text_rect = lb_text_surface.get_rect(center=(dim_x / 2, 300 + i * 50))
                screen.blit(lb_players_text_surface, lb_players_text_rect)

        elif not game_states["leaderboard"] and shade_fill > 0:
            shade_fill -= 5
            shade.fill((0, 0, 0, shade_fill))
            screen.blit(shade, (0, 0))

    if game_states["game"]:
        if start_sequence_active:
            generators = game_start_sequence()
            can_click["game"] = True
            input_squares = [InputSquare(x) for x in range(81)]
            player = Player()
            player.player_timer_begin()
        elif not start_sequence_active:

            # exit button
            exit_button_color = (0, 0, 0)
            exit_text_surface = casual_font_underlined.render(exit_button_text, True, exit_button_color)

            for i in range(3):
                empty_heart_rect = empty_heart_sprite.get_rect(
                    topleft=(board_rect.bottomleft[0] + i * 100, board_rect.bottomleft[1] + 20))
                screen.blit(empty_heart_sprite, empty_heart_rect)

            for i in range(player.lives):
                heart_rect = heart_sprite.get_rect(
                    topleft=(board_rect.bottomleft[0] + i * 100, board_rect.bottomleft[1] + 20))
                screen.blit(heart_sprite, heart_rect)

            player.player_current_time()
            time_surface = casual_font.render(player.current_time, True, (0, 0, 0))
            time_rect = time_surface.get_rect(topright=(dim_x, 0))
            screen.blit(time_surface, time_rect)
            screen.blit(exit_text_surface, exit_text_rect)
            screen.blit(board_sprite, board_rect)

            # sudoku board
            for square in input_squares:
                square.draw_self()

            any_incorrect = False

            for square in input_squares:

                if square.incorrect_timer > 0:
                    square.color = (255, 200, 200)
                    square.incorrect_timer -= 1
                    any_incorrect = True

                elif square.square_interacted:
                    square.color = (230, 230, 255)
                    screen.blit(guide_surface, guide_rect)
                elif square.box.collidepoint(mouse_pos) and square.can_click and not any_incorrect:
                    square.color = (220, 220, 220)
                else:
                    square.color = (255, 255, 255)

            player_generator = generators[1]
            game_complete = player_generator.check_board_completion(input_squares)

            if all(game_complete) and not game_states["success"]:
                game_states["success"] = True
                player.player_timer_end()

            if not sound_played and any_incorrect:
                pygame.mixer.Sound("sounds/error.mp3").play()
                sound_played = True

            can_click["game"] = not any_incorrect
            if can_click["game"]:
                sound_played = False

    if game_states["failure"]:
        if shade_fill < 255:
            shade_fill += 5
        shade.fill((0, 0, 0, shade_fill))
        screen.blit(shade, (0, 0))

        fail_text = casual_font.render("Game Over", True, (255, 255, 255))
        fail_rect = fail_text.get_rect(center=(dim_x / 2, dim_y / 2))
        screen.blit(fail_text, fail_rect)

        if shade_fill >= 255:
            pygame.time.delay(2000)
            reset_to_menu()

    if game_states["success"]:
        if shade_fill < 255:
            shade_fill += 5
        shade.fill((0, 0, 0, shade_fill))
        screen.blit(shade, (0, 0))

        times = player.read_leaderboard_times()

        exit_button_text = "Done"
        exit_button_color = (255, 255, 255)
        exit_text_surface = casual_font_underlined.render(exit_button_text, True, exit_button_color)

        if player.calculate_time_val(player.final_time) < max(times):

            game_states["record_success"] = True

            success_text = casual_font.render("New Record!", True, (255, 255, 255))
            success_rect = success_text.get_rect(center=(dim_x / 2, dim_y / 2 - 300))
            success_time = casual_font.render(player.final_time, True, (255, 255, 255))
            success_time_rect = success_time.get_rect(center=(dim_x / 2, dim_y / 2 - 200))
            name_input_guide_surface = casual_font.render("Please Enter Name (Default: NO NAME):", True, (255, 255, 255))
            name_input_guide_rect = name_input_guide_surface.get_rect(center=(dim_x/2,dim_y/2+100))
            screen.blit(success_text, success_rect)
            screen.blit(success_time, success_time_rect)
            screen.blit(exit_text_surface, exit_text_rect)
            screen.blit(name_input_guide_surface, name_input_guide_rect)
            exit_button_color = (0, 0, 0)

            for i, char in enumerate(name_input):
                char_surface = casual_font.render(char, True, (255,255,255))
                char_rect = char_surface.get_rect(center=(dim_x/2-125+(i*40),dim_y/2+200))
                screen.blit(char_surface, char_rect)


        else:

            success_text = casual_font.render("Board Complete!", True, (255, 255, 255))
            success_rect = success_text.get_rect(center=(dim_x / 2, dim_y / 2 - 300))
            success_time = casual_font.render(player.final_time, True, (255, 255, 255))
            success_time_rect = success_time.get_rect(center=(dim_x / 2, dim_y / 2 - 200))
            screen.blit(success_text, success_rect)
            screen.blit(success_time, success_time_rect)
            screen.blit(exit_text_surface, exit_text_rect)
            exit_button_color = (0, 0, 0)

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
sys.exit()



