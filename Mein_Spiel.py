import pygame
import sys
import random
import math

pygame.init()

# --- VOLLBILD-SETUP ---
WIN = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)         #WIN = Window
WIDTH, HEIGHT = WIN.get_width(), WIN.get_height()

# --- SCHRIFTARTEN ---
FONT_UI = pygame.font.SysFont("Arial", 36, bold=True)
FONT_OVER = pygame.font.SysFont("Arial", 72, bold=True)

# --- BILDER LADEN ---
BG = pygame.transform.scale(pygame.image.load("jpegs/Zombies.jpeg"), (WIDTH, HEIGHT))
PLAYER_IMG_BASE = pygame.transform.scale(pygame.image.load("jpegs/character.png").convert_alpha(), (64, 64))
ZOMBIE_IMG_BASE = pygame.transform.scale(pygame.image.load("jpegs/Zombie.png").convert_alpha(), (50, 50))

# --- VARIABLEN INITIALISIERUNG ---
def reset_game():
    global player_x, player_y, player_angle, last_dir_x, last_dir_y  #global= zugriff auf variablen außerhalb der funktion (def)
    global zombies, bullets, wave_count, health, game_over
    player_x, player_y = WIDTH // 2, HEIGHT // 2
    player_angle = 0
    last_dir_x, last_dir_y = 1, 0
    zombies = []
    bullets = []
    wave_count = 1
    health = 3
    game_over = False
    spawn_zombie_wave(wave_count)

def spawn_zombie_wave(wave_num):
    num_to_spawn = int(10 * (1.5 ** (wave_num - 1)))
    side = random.choice(["top", "bottom", "left", "right"])
    if side == "top": bx, by = random.randint(0, WIDTH), -50
    elif side == "bottom": bx, by = random.randint(0, WIDTH), HEIGHT + 50
    elif side == "left": bx, by = -50, random.randint(0, HEIGHT)
    else: bx, by = WIDTH + 50, random.randint(0, HEIGHT)
    
    for _ in range(num_to_spawn):
        ox, oy = random.randint(-60, 60), random.randint(-60, 60)
        zombies.append({
            "x": bx + ox,
            "y": by + oy,
            "speed": random.uniform(1.5, 3.0),
            "angle": 0
        })

def draw_rotated(image, pos, angle):
    rotated = pygame.transform.rotate(image, angle)
    rect = rotated.get_rect(center=image.get_rect(topleft=pos).center)
    WIN.blit(rotated, rect.topleft)
    return rect

clock = pygame.time.Clock()
reset_game()

# --- MAIN LOOP ---
while True:
    WIN.blit(BG, (0, 0))
    
    # 1. EVENTS ABFRAGEN
    for event in pygame.event.get():
        if event.type == pygame.QUIT or (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE):
            pygame.quit()
            sys.exit()
        
        if game_over:
            if event.type == pygame.KEYDOWN and event.key == pygame.K_RETURN:
                reset_game()
        else:
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 or (event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE):    
                bullets.append({
                    "x": player_x + 32,
                    "y": player_y + 32,
                    "vx": last_dir_x * 15,
                    "vy": last_dir_y * 15
                })

    if not game_over:
        # 2. SPIELER STEUERUNG
        keys = pygame.key.get_pressed()
        dx, dy = 0, 0
        if keys[pygame.K_LEFT] or keys[pygame.K_a]: dx = -1
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]: dx = 1
        if keys[pygame.K_UP] or keys[pygame.K_w]: dy = -1
        if keys[pygame.K_DOWN] or keys[pygame.K_s]: dy = 1

        if dx != 0 or dy != 0:
            mag = math.hypot(dx, dy)
            last_dir_x, last_dir_y = dx / mag, dy / mag
            player_angle = math.degrees(math.atan2(-dy, dx)) - 90
            if 0 <= player_x + dx * 7 <= WIDTH - 64: player_x += dx * 7
            if 0 <= player_y + dy * 7 <= HEIGHT - 64: player_y += dy * 7

        player_rect = pygame.Rect(player_x, player_y, 64, 64)

        # 3. SCHÜSSE UPDATE
        for b in bullets[:]:
            b["x"] += b["vx"]
            b["y"] += b["vy"]
            pygame.draw.circle(WIN, (255, 0, 0), (int(b["x"]), int(b["y"])), 5)
            if not (0 <= b["x"] <= WIDTH and 0 <= b["y"] <= HEIGHT):
                bullets.remove(b)

        # 4. ZOMBIE LOGIK
        for i, z in enumerate(zombies[:]):
            z_dx, z_dy = player_x - z["x"], player_y - z["y"]
            dist = math.hypot(z_dx, z_dy)
            if dist != 0:
                z_dx, z_dy = z_dx / dist, z_dy / dist

            # Abstoßung unter Zombies
            for j, z2 in enumerate(zombies):
                if i != j:
                    dz = math.hypot(z["x"] - z2["x"], z["y"] - z2["y"])
                    if 0 < dz < 40:
                        z_dx -= (z2["x"] - z["x"]) / dz * 0.5
                        z_dy -= (z2["y"] - z["y"]) / dz * 0.5

            z["x"] += z_dx * z["speed"]
            z["y"] += z_dy * z["speed"]
            z_rect = pygame.Rect(z["x"], z["y"], 50, 50)
            
            # KOLLISION: ZOMBIE -> SPIELER
            if z_rect.colliderect(player_rect):
                health -= 1
                zombies.remove(z) # Zombie verschwindet bei Treffer
                if health <= 0:
                    game_over = True
                continue

            # KOLLISION: SCHUSS -> ZOMBIE
            hit = False
            for b in bullets[:]:
                if z_rect.collidepoint(b["x"], b["y"]):
                    if b in bullets: bullets.remove(b)
                    hit = True
                    break
            if hit:
                zombies.remove(z)
            else:
                z["angle"] = math.degrees(math.atan2(-z_dy, z_dx)) - 90
                draw_rotated(ZOMBIE_IMG_BASE, (z["x"], z["y"]), z["angle"])

        # SPIELER ZEICHNEN
        draw_rotated(PLAYER_IMG_BASE, (player_x, player_y), player_angle)

        if not zombies:
            wave_count += 1
            spawn_zombie_wave(wave_count)

    # 5. UI ANZEIGE (Immer sichtbar)
    wave_lbl = FONT_UI.render(f"WELLE: {wave_count}", True, (255, 255, 255))
    health_lbl = FONT_UI.render(f"LEBEN: {health}", True, (255, 50, 50))
    WIN.blit(wave_lbl, (20, 20))
    WIN.blit(health_lbl, (20, 70))

    if game_over:
        over_text = FONT_OVER.render("GAME OVER", True, (255, 0, 0))
        restart_text = FONT_UI.render("Drücke ENTER zum Neustarten", True, (255, 255, 255))
        WIN.blit(over_text, (WIDTH//2 - over_text.get_width()//2, HEIGHT//2 - 50))
        WIN.blit(restart_text, (WIDTH//2 - restart_text.get_width()//2, HEIGHT//2 + 50))

    pygame.display.update()
    clock.tick(60)