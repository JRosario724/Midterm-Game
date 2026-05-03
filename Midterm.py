import pygame
import random
import sys
import math

pygame.init()

# -------------------------
# SCREEN SETTINGS
# -------------------------
WIDTH = 900
HEIGHT = 650
FPS = 60

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Magnet Maze Ultimate")
clock = pygame.time.Clock()

# -------------------------
# COLORS
# -------------------------
WHITE = (255,255,255)
BLACK = (10,10,15)
BLUE = (70,140,255)
RED = (220,70,70)
GREEN = (60,220,100)
YELLOW = (255,220,0)
PURPLE = (180,70,255)
GRAY = (150,150,150)

font = pygame.font.SysFont("arial", 26)
big_font = pygame.font.SysFont("arial", 50)

# =====================================================
# CLASSES
# =====================================================

class Player:
    def __init__(self):
        self.rect = pygame.Rect(100, HEIGHT//2, 35, 35)
        self.speed = 5
        self.health = 5
        self.score = 0

    def move(self, keys):
        if keys[pygame.K_LEFT]:
            self.rect.x -= self.speed
        if keys[pygame.K_RIGHT]:
            self.rect.x += self.speed
        if keys[pygame.K_UP]:
            self.rect.y -= self.speed
        if keys[pygame.K_DOWN]:
            self.rect.y += self.speed

        self.rect.x = max(0, min(WIDTH-self.rect.width, self.rect.x))
        self.rect.y = max(0, min(HEIGHT-self.rect.height, self.rect.y))

    def draw(self):
        pygame.draw.rect(screen, BLUE, self.rect)
        pygame.draw.circle(screen, WHITE, self.rect.center, 7)


class Orb:
    def __init__(self):
        self.radius = 12
        self.reset()

    def reset(self):
        self.x = random.randint(40, WIDTH-40)
        self.y = random.randint(40, HEIGHT-40)

    def rect(self):
        return pygame.Rect(self.x-self.radius, self.y-self.radius,
                           self.radius*2, self.radius*2)

    def draw(self):
        pygame.draw.circle(screen, YELLOW, (self.x, self.y), self.radius)


class Bullet:
    def __init__(self, x, y, speedx, speedy, color):
        self.rect = pygame.Rect(x, y, 10, 5)
        self.speedx = speedx
        self.speedy = speedy
        self.color = color

    def move(self):
        self.rect.x += self.speedx
        self.rect.y += self.speedy

    def draw(self):
        pygame.draw.rect(screen, self.color, self.rect)


class Drone:
    def __init__(self):
        self.rect = pygame.Rect(
            random.randint(500, WIDTH-60),
            random.randint(50, HEIGHT-60),
            32, 32
        )
        self.speed = random.randint(2,4)
        self.cooldown = random.randint(40,120)

    def move(self):
        self.rect.x -= self.speed

        if self.rect.right < 0:
            self.reset()

    def reset(self):
        self.rect.x = WIDTH + random.randint(40,200)
        self.rect.y = random.randint(30, HEIGHT-60)

    def draw(self):
        pygame.draw.rect(screen, RED, self.rect)


class MagnetZone:
    def __init__(self):
        self.rect = pygame.Rect(
            WIDTH//2 - 80,
            HEIGHT//2 - 80,
            160,160
        )

    def draw(self):
        pygame.draw.rect(screen, PURPLE, self.rect, 4)


# =====================================================
# FUNCTIONS
# =====================================================

def draw_text(text, font_used, color, x, y):
    img = font_used.render(text, True, color)
    screen.blit(img, (x, y))


def pull_to_center(rect, zone, strength):
    if rect.centerx < zone.rect.centerx:
        rect.x += strength
    elif rect.centerx > zone.rect.centerx:
        rect.x -= strength

    if rect.centery < zone.rect.centery:
        rect.y += strength
    elif rect.centery > zone.rect.centery:
        rect.y -= strength


def start_screen():
    while True:
        screen.fill(BLACK)

        draw_text("MAGNET MAZE", big_font, WHITE, 250, 170)
        draw_text("Purple zone pulls everything!", font, WHITE, 270, 280)
        draw_text("Arrow Keys = Move", font, WHITE, 320, 340)
        draw_text("SPACE = Shoot", font, WHITE, 345, 380)
        draw_text("ENTER = Start", font, GREEN, 340, 470)

        pygame.display.update()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN:
                    return


def game_over(score):
    while True:
        screen.fill(BLACK)

        draw_text("GAME OVER", big_font, RED, 280, 220)
        draw_text(f"Final Score: {score}", font, WHITE, 350, 320)
        draw_text("Press R to Restart", font, GREEN, 310, 420)

        pygame.display.update()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:
                    return


# =====================================================
# MAIN GAME
# =====================================================

def run_game():
    player = Player()
    orb = Orb()
    zone = MagnetZone()

    drones = [Drone() for _ in range(4)]
    bullets = []
    enemy_bullets = []

    running = True

    while running:
        clock.tick(FPS)
        screen.fill(BLACK)

        # ---------------- EVENTS ----------------
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    bullets.append(
                        Bullet(
                            player.rect.right,
                            player.rect.centery,
                            8, 0, GREEN
                        )
                    )

        keys = pygame.key.get_pressed()
        player.move(keys)

        # ---------------- MAGNET EFFECT ----------------
        if player.rect.colliderect(zone.rect):
            pull_to_center(player.rect, zone, 2)

        # ---------------- ORB COLLISION ----------------
        if player.rect.colliderect(orb.rect()):
            player.score += 1
            orb.reset()

            if player.score % 5 == 0:
                drones.append(Drone())

        # ---------------- DRONES ----------------
        for drone in drones:
            drone.move()

            # Magnet affects drones too
            if drone.rect.colliderect(zone.rect):
                pull_to_center(drone.rect, zone, 1)

            # Drone hits player
            if drone.rect.colliderect(player.rect):
                player.health -= 1
                drone.reset()

            # Drone shooting
            drone.cooldown -= 1
            if drone.cooldown <= 0:
                enemy_bullets.append(
                    Bullet(
                        drone.rect.left,
                        drone.rect.centery,
                        -6, 0, RED
                    )
                )
                drone.cooldown = random.randint(60,140)

        # ---------------- PLAYER BULLETS ----------------
        for bullet in bullets[:]:
            bullet.move()

            # Magnet affects bullets
            if bullet.rect.colliderect(zone.rect):
                pull_to_center(bullet.rect, zone, 1)

            if bullet.rect.left > WIDTH:
                bullets.remove(bullet)
                continue

            for drone in drones:
                if bullet.rect.colliderect(drone.rect):
                    player.score += 2
                    drone.reset()

                    if bullet in bullets:
                        bullets.remove(bullet)
                    break

        # ---------------- ENEMY BULLETS ----------------
        for bullet in enemy_bullets[:]:
            bullet.move()

            if bullet.rect.colliderect(zone.rect):
                pull_to_center(bullet.rect, zone, 1)

            if bullet.rect.right < 0:
                enemy_bullets.remove(bullet)
                continue

            if bullet.rect.colliderect(player.rect):
                player.health -= 1
                enemy_bullets.remove(bullet)

        # ---------------- DRAW ----------------
        zone.draw()
        orb.draw()

        for drone in drones:
            drone.draw()

        for bullet in bullets:
            bullet.draw()

        for bullet in enemy_bullets:
            bullet.draw()

        player.draw()

        draw_text(f"Score: {player.score}", font, WHITE, 20, 20)
        draw_text(f"Health: {player.health}", font, WHITE, 20, 55)

        pygame.display.update()

        if player.health <= 0:
            running = False

    game_over(player.score)


# =====================================================
# LOOP
# =====================================================

while True:
    start_screen()
    run_game()