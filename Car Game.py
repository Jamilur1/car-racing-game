import pygame
import sys
import random
from pathlib import Path

# -------------------- Settings --------------------
WIDTH, HEIGHT = 800, 600
FPS = 60

ROAD_LEFT = 200
ROAD_RIGHT = WIDTH - 200
LANE_COUNT = 6

PLAYER_SCALE = (60, 120)
ENEMY_SCALE = (60, 120)

SPAWN_EVENT = pygame.USEREVENT + 1
SPAWN_INTERVAL_MS = 900
SPEED_INCREASE_EVERY = 10

LINE_HEIGHT = 30
LINE_GAP = 20

# -------------------- Init --------------------
pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("2D Car Racing Game")
clock = pygame.time.Clock()
font = pygame.font.SysFont(None, 36)
big_font = pygame.font.SysFont(None, 72)

# -------------------- Load Images --------------------
BASE_DIR = Path(__file__).parent

def load_and_scale(path, size):
    try:
        img = pygame.image.load(str(path))
        return pygame.transform.scale(img, size)
    except Exception:
        return None

player_img = load_and_scale(BASE_DIR / "car.png", PLAYER_SCALE)
enemy_img = load_and_scale(BASE_DIR / "enemy.png", ENEMY_SCALE)

if player_img is None:
    player_img = pygame.Surface(PLAYER_SCALE, pygame.SRCALPHA)
    pygame.draw.polygon(player_img, (0, 120, 200),
                        [(PLAYER_SCALE[0]//2, 0), (PLAYER_SCALE[0], PLAYER_SCALE[1]//3),
                         (PLAYER_SCALE[0], PLAYER_SCALE[1]), (0, PLAYER_SCALE[1]),
                         (0, PLAYER_SCALE[1]//3)])

# -------------------- Helper Functions --------------------
def get_lane_positions():
    lane_width = (ROAD_RIGHT - ROAD_LEFT) / LANE_COUNT
    xs = []
    for i in range(LANE_COUNT):
        lane_center = ROAD_LEFT + lane_width * i + lane_width / 2
        xs.append(int(lane_center))
    return xs

# -------------------- Game Objects --------------------
class Player:
    def __init__(self):
        self.img = player_img
        self.rect = self.img.get_rect()
        self.rect.centerx = (ROAD_LEFT + ROAD_RIGHT)//2
        self.rect.bottom = HEIGHT - 30

        self.speed = 5       # LEFT/RIGHT smooth speed
        self.vert_speed = 10 # UP/DOWN speed
        self.top_limit = 50
        self.bottom_limit = HEIGHT - 30

    def move_left(self):
        self.rect.x -= self.speed
        if self.rect.left < ROAD_LEFT + 10:
            self.rect.left = ROAD_LEFT + 10

    def move_right(self):
        self.rect.x += self.speed
        if self.rect.right > ROAD_RIGHT - 10:
            self.rect.right = ROAD_RIGHT - 10

    def move_up(self):
        self.rect.y -= self.vert_speed
        if self.rect.top < self.top_limit:
            self.rect.top = self.top_limit

    def move_down(self):
        self.rect.y += self.vert_speed
        if self.rect.bottom > self.bottom_limit:
            self.rect.bottom = self.bottom_limit

    def draw(self, surf):
        surf.blit(self.img, self.rect.topleft)

class Enemy:
    def __init__(self, speed):
        self.img = enemy_img
        self.speed = speed
        lane_xs = get_lane_positions()
        self.lane_index = random.randrange(0, LANE_COUNT)
        if self.img:
            self.rect = self.img.get_rect()
            self.rect.centerx = lane_xs[self.lane_index]
            self.rect.top = -self.rect.height - random.randint(10, 200)
        else:
            width, height = ENEMY_SCALE
            self.rect = pygame.Rect(0, 0, width, height)
            self.rect.centerx = lane_xs[self.lane_index]
            self.rect.top = -height - random.randint(10, 200)
            self.color = (200, 30, 30)

    def update(self):
        self.rect.y += self.speed

    def draw(self, surf):
        if self.img:
            surf.blit(self.img, self.rect.topleft)
        else:
            pygame.draw.rect(surf, self.color, self.rect)
            pygame.draw.rect(surf, (180, 180, 255), (self.rect.x + 10, self.rect.y + 10, self.rect.width - 20, 25))

# -------------------- Road (no scrolling) --------------------
class Road:
    def draw(self, surf):
        surf.fill((80, 180, 80))  # Grass
        pygame.draw.rect(surf, (50,50,50), (ROAD_LEFT,0,ROAD_RIGHT-ROAD_LEFT, HEIGHT))  # Road
        pygame.draw.line(surf,(255,255,255),(ROAD_LEFT,0),(ROAD_LEFT,HEIGHT),8)  # Left edge
        pygame.draw.line(surf,(255,255,255),(ROAD_RIGHT,0),(ROAD_RIGHT,HEIGHT),8)  # Right edge

        # Center dashed line (fixed, no scroll)
        dash_y = 0
        center_x = (ROAD_LEFT+ROAD_RIGHT)//2
        while dash_y < HEIGHT:
            pygame.draw.line(surf,(200,200,200),(center_x,dash_y),(center_x,dash_y+LINE_HEIGHT),8)
            dash_y += LINE_HEIGHT+LINE_GAP

# -------------------- Game Variables --------------------
player = Player()
enemies = []
score = 0
game_over = False
enemy_speed = 6
spawn_interval = SPAWN_INTERVAL_MS
pygame.time.set_timer(SPAWN_EVENT, spawn_interval)
road = Road()

def reset_game():
    global player, enemies, score, game_over, enemy_speed, spawn_interval
    player = Player()
    enemies = []
    score = 0
    game_over = False
    enemy_speed = 6
    spawn_interval = SPAWN_INTERVAL_MS
    pygame.time.set_timer(SPAWN_EVENT, spawn_interval)

# -------------------- Main Loop --------------------
running = True
while running:
    dt = clock.tick(FPS)
    keys = pygame.key.get_pressed()

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                running = False
            if game_over and event.key == pygame.K_r:
                reset_game()
        if event.type == SPAWN_EVENT and not game_over:
            enemies.append(Enemy(enemy_speed))

    if not game_over:
        if keys[pygame.K_UP]:
            player.move_up()
        if keys[pygame.K_DOWN]:
            player.move_down()
        if keys[pygame.K_LEFT]:
            player.move_left()
        if keys[pygame.K_RIGHT]:
            player.move_right()

        # Update enemies
        for e in enemies[:]:
            e.update()
            if e.rect.top > HEIGHT:
                enemies.remove(e)
                score += 1
                if score % SPEED_INCREASE_EVERY == 0:
                    enemy_speed += 1
                    spawn_interval = max(300, spawn_interval - 80)
                    pygame.time.set_timer(SPAWN_EVENT, spawn_interval)

        # Collision
        for e in enemies:
            if player.rect.colliderect(e.rect):
                game_over = True
                break

    # Draw everything
    road.draw(screen)
    player.draw(screen)
    for e in enemies:
        e.draw(screen)

    # HUD
    score_surf = font.render(f"Score: {score}", True, (255, 255, 255))
    screen.blit(score_surf, (10, 10))
    instr_surf = font.render("LEFT/RIGHT: Move  UP/DOWN: Move  R: Restart  ESC: Quit", True, (255, 255, 255))
    screen.blit(instr_surf, (10, HEIGHT - 40))

    if game_over:
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0,0,0,180))
        screen.blit(overlay,(0,0))
        go_text = big_font.render("FUCK NAKIB", True, (255,50,50))
        go_rect = go_text.get_rect(center=(WIDTH//2, HEIGHT//2-40))
        screen.blit(go_text, go_rect)
        sub = font.render(f"Score: {score}   Press R to Restart or ESC to Quit", True, (255,255,255))
        sub_rect = sub.get_rect(center=(WIDTH//2, HEIGHT//2+30))
        screen.blit(sub, sub_rect)

    pygame.display.flip()

pygame.quit()
sys.exit()
