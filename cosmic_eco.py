import pgzrun
import random

WIDTH = 1280
HEIGHT = 720
GRAVITY = 0.5
JUMP_STRENGTH = -12
PLAYER_SPEED = 4

TILE_WIDTH = 64
TILE_HEIGHT = 64

ANIMATION_SPEED = 5
ENEMY_ANIMATION_SPEED = 8

keys_collected = 0
music_enabled = True
level_length = 3000

GAME_STATE = 'MENU'
GAME_WON_TIMER = 0
camera_offset_x = 0

ENEMY_SPAWN_INTERVAL = 300
enemy_spawn_timer = 0

IDLE_ANIMATION = ['character_purple_idle_a', 'character_purple_idle_b']
RUN_ANIMATION = ['character_purple_walk_a', 'character_purple_walk_b']
JUMP_IMAGE = 'character_purple_jump'

IDLE_ANIMATION_FLIPPED = ['character_purple_idle_a_flipped', 'character_purple_idle_b_flipped']
RUN_ANIMATION_FLIPPED = ['character_purple_walk_a_flipped', 'character_purple_walk_b_flipped']
JUMP_IMAGE_FLIPPED = 'character_purple_jump_flipped'

ENEMY_FLY_ANIMATION = ['enemy_fly_a', 'enemy_fly_b', 'enemy_fly_c']
ENEMY_FLY_ANIMATION_FLIPPED = ['enemy_fly_a_flipped', 'enemy_fly_b_flipped', 'enemy_fly_c_flipped']

PLATFORM_LEFT = 'terrain_sand_cloud_left'
PLATFORM_CENTER = 'terrain_sand_cloud_middle'
PLATFORM_RIGHT = 'terrain_sand_cloud_right'
KEY_IMAGE = 'key_blue'

MENU_BG_COLOR = (255, 223, 186)
PLAYING_BG_COLOR = (135, 206, 250)
WIN_BG_COLOR = (173, 255, 47)
GAMEOVER_BG_COLOR = (255, 99, 71)

class Player(Actor):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.vx = 0
        self.vy = 0
        self.on_ground = False
        self.frame = 0
        self.animation_timer = 0
        self.direction = 1

    def update(self, grounds, platforms, walls):
        is_moving_left = keyboard.left
        is_moving_right = keyboard.right

        if is_moving_left:
            self.vx = -PLAYER_SPEED
            self.direction = -1
        elif is_moving_right:
            self.vx = PLAYER_SPEED
            self.direction = 1
        else:
            self.vx = 0

        self.x += self.vx
        self.vy += GRAVITY
        self.y += self.vy

        self.on_ground = False
        for tile in grounds + platforms:
            if self.colliderect(tile) and self.vy >= 0:
                self.bottom = tile.top
                self.vy = 0
                self.on_ground = True

        for wall in walls:
            if self.colliderect(wall):
                if self.vx > 0:
                    self.right = wall.left
                    self.vx = 0
                elif self.vx < 0:
                    self.left = wall.right
                    self.vx = 0

        self.animation_timer += 1

        if not self.on_ground:
            self.image = JUMP_IMAGE_FLIPPED if self.direction == -1 else JUMP_IMAGE
        elif self.vx != 0:
            if self.animation_timer >= ANIMATION_SPEED:
                self.animation_timer = 0
                self.frame = (self.frame + 1) % len(RUN_ANIMATION)
                self.image = RUN_ANIMATION_FLIPPED[self.frame] if self.direction == -1 else RUN_ANIMATION[self.frame]
        else:
            if self.animation_timer >= ANIMATION_SPEED:
                self.animation_timer = 0
                self.frame = (self.frame + 1) % len(IDLE_ANIMATION)
                self.image = IDLE_ANIMATION[self.frame]

    def jump(self):
        if self.on_ground:
            self.vy = JUMP_STRENGTH
            sounds.jump.play()

class Enemy(Actor):
    def __init__(self, x, y):
        super().__init__(ENEMY_FLY_ANIMATION[0])
        self.x = x
        self.y = y
        self.vx = -1.5
        self.frame = 0
        self.animation_timer = 0

    def update(self):
        self.x += self.vx
        self.animation_timer += 1
        if self.animation_timer >= ENEMY_ANIMATION_SPEED:
            self.animation_timer = 0
            self.frame = (self.frame + 1) % len(ENEMY_FLY_ANIMATION)
            self.image = ENEMY_FLY_ANIMATION[self.frame] if self.vx < 0 else ENEMY_FLY_ANIMATION_FLIPPED[self.frame]

class Platform(Actor):
    def __init__(self, tile_image, x, y):
        super().__init__(tile_image)
        self.x = x
        self.y = y

class Key(Actor):
    def __init__(self, x, y):
        super().__init__(KEY_IMAGE)
        self.x = x
        self.y = y

def create_platform(x, y, length):
    for i in range(length):
        if i == 0:
            tile_image = PLATFORM_LEFT
        elif i == length - 1:
            tile_image = PLATFORM_RIGHT
        else:
            tile_image = PLATFORM_CENTER

        platform_tile = Platform(tile_image, x + i * TILE_WIDTH, y)
        platforms.append(platform_tile)

def create_key(x, y):
    key = Key(x, y)
    game_keys.append(key)

def create_walls():
    global walls
    num_wall_tiles = int(HEIGHT / TILE_HEIGHT) + 1
    for i in range(num_wall_tiles):
        wall_left = Platform('terrain_sand_block_top', 0, i * TILE_HEIGHT)
        walls.append(wall_left)

        wall_right = Platform('terrain_sand_block_top', level_length, i * TILE_HEIGHT)
        walls.append(wall_right)

def create_level():
    global grounds, platforms, game_keys, enemies

    grounds.clear()
    platforms.clear()
    game_keys.clear()
    walls.clear()
    enemies.clear()

    num_tiles = int(level_length / TILE_WIDTH) + 2
    for i in range(num_tiles):
        tile = Platform('terrain_sand_block_top', i * TILE_WIDTH, HEIGHT - TILE_HEIGHT / 2)
        grounds.append(tile)

    create_walls()
    create_platform(200, 500, 3)
    create_platform(550, 400, 4)
    create_platform(900, 300, 2)
    create_platform(1300, 450, 5)
    create_platform(1800, 550, 3)
    create_platform(2300, 400, 4)
    create_platform(2650, 300, 2)

    create_key(100, 600)
    create_key(264, 450)
    create_key(500, 600)
    create_key(614, 350)
    create_key(800, 600)
    create_key(932, 250)
    create_key(1200, 600)
    create_key(1364, 400)
    create_key(1650, 600)
    create_key(1864, 500)
    create_key(2000, 600)
    create_key(2364, 350)
    create_key(2500, 600)
    create_key(2700, 250)
    create_key(2850, 600)

def reset_game():
    global keys_collected, GAME_STATE, camera_offset_x, enemy_spawn_timer
    keys_collected = 0
    GAME_STATE = 'PLAYING'
    player.pos = (WIDTH / 2, HEIGHT - 100)
    player.vy = 0
    player.on_ground = False
    camera_offset_x = 0
    enemy_spawn_timer = 0
    create_level()

player = Player(IDLE_ANIMATION[0])
grounds = []
platforms = []
game_keys = []
walls = []
enemies = []

def update():
    global keys_collected, GAME_STATE, GAME_WON_TIMER, music_enabled, camera_offset_x, enemy_spawn_timer

    if GAME_STATE == 'MENU':
        player.pos = (WIDTH / 2, HEIGHT - 100)
        player.vy = 0
        return

    if GAME_STATE == 'WON':
        GAME_WON_TIMER += 1
        if GAME_WON_TIMER > 180:
            GAME_STATE = 'MENU'
            GAME_WON_TIMER = 0
        return

    if GAME_STATE == 'GAMEOVER':
        return

    player.update(grounds, platforms, walls)

    camera_offset_x = player.x - WIDTH / 2

    for enemy in enemies:
        enemy.update()

    enemy_spawn_timer += 1
    if enemy_spawn_timer >= ENEMY_SPAWN_INTERVAL:
        enemy_spawn_timer = 0
        spawn_y = random.randint(100, HEIGHT - 200)
        new_enemy = Enemy(camera_offset_x + WIDTH + 100, spawn_y)
        enemies.append(new_enemy)

    for key in game_keys[:]:
        if player.colliderect(key):
            game_keys.remove(key)
            keys_collected += 1
            if music_enabled:
                sounds.key.play()
            if keys_collected >= 15:
                GAME_STATE = 'WON'

    for enemy in enemies[:]:
        if player.colliderect(enemy):
            GAME_STATE = 'GAMEOVER'
            music.stop()
            if music_enabled:
                sounds.gameover.play()
        if enemy.x < camera_offset_x - 100:
            enemies.remove(enemy)

def on_key_down(key):
    if GAME_STATE == 'PLAYING' and key == keys.SPACE:
        player.jump()

def on_mouse_down(pos):
    global GAME_STATE, music_enabled

    if GAME_STATE == 'MENU':
        if start_button.collidepoint(pos):
            reset_game()
            if music_enabled:
                music.play('bensound-anewbeginning')
        elif sound_button.collidepoint(pos):
            music_enabled = not music_enabled
            if music_enabled:
                music.play('bensound-anewbeginning')
            else:
                music.stop()
        elif exit_button.collidepoint(pos):
            exit()

    elif GAME_STATE == 'GAMEOVER':
        if restart_button.collidepoint(pos):
            reset_game()
            if music_enabled:
                music.play('bensound-anewbeginning')

def draw():
    if GAME_STATE == 'MENU':
        screen.fill(MENU_BG_COLOR)
        draw_menu()
    elif GAME_STATE == 'PLAYING':
        screen.fill(PLAYING_BG_COLOR)
        draw_game()
    elif GAME_STATE == 'WON':
        screen.fill(WIN_BG_COLOR)
        draw_win_screen()
    elif GAME_STATE == 'GAMEOVER':
        screen.fill(GAMEOVER_BG_COLOR)
        draw_game_over_screen()

def draw_menu():
    screen.draw.text("Cosmic Eco", (WIDTH/2, HEIGHT/4), fontsize=70, color="#f78c43", anchor=(0.5, 0.5))

    screen.draw.filled_rect(start_button, (0, 150, 255))
    screen.draw.text("Start Game", start_button.center, fontsize=40, color="white", anchor=(0.5, 0.5))

    screen.draw.filled_rect(sound_button, (0, 200, 0))
    sound_text = "Music: ON" if music_enabled else "Music: OFF"
    screen.draw.text(sound_text, sound_button.center, fontsize=40, color="white", anchor=(0.5, 0.5))

    screen.draw.filled_rect(exit_button, (200, 0, 0))
    screen.draw.text("Exit", exit_button.center, fontsize=40, color="white", anchor=(0.5, 0.5))

def draw_game():
    for tile in grounds + platforms + walls:
        tile.pos = (tile.x - camera_offset_x, tile.y)
        tile.draw()

    for key in game_keys:
        key.pos = (key.x - camera_offset_x, key.y)
        key.draw()

    for enemy in enemies:
        enemy.pos = (enemy.x - camera_offset_x, enemy.y)
        enemy.draw()

    player.pos = (player.x - camera_offset_x, player.y)
    player.draw()

    screen.draw.text(f"Keys: {keys_collected} / 15", (10, 10), fontsize=32, color="white")

def draw_win_screen():
    screen.draw.text("YOU WIN!", (WIDTH/2, HEIGHT/2), fontsize=80, color="white", anchor=(0.5, 0.5))

def draw_game_over_screen():
    screen.draw.text("GAME OVER", (WIDTH/2, HEIGHT/2 - 100), fontsize=80, color="white", anchor=(0.5, 0.5))
    screen.draw.filled_rect(restart_button, (200, 200, 200))
    screen.draw.text("Restart", restart_button.center, fontsize=40, color="black", anchor=(0.5, 0.5))

start_button = Rect((WIDTH/2 - 150, HEIGHT/2 - 50), (300, 70))
sound_button = Rect((WIDTH/2 - 150, HEIGHT/2 + 50), (300, 70))
exit_button = Rect((WIDTH/2 - 150, HEIGHT/2 + 150), (300, 70))
restart_button = Rect((WIDTH/2 - 150, HEIGHT/2 + 50), (300, 70))

create_level()
music.play('bensound-anewbeginning')
pgzrun.go()
