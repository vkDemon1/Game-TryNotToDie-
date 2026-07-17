import pygame
import sys
import random
import math

# Initialize pygame
pygame.init()

# Screen dimensions and settings
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Try Not To Die")
clock = pygame.time.Clock()

# Colors
WHITE = (255, 255, 255)
BLACK = (20, 20, 20)
BLUE = (50, 150, 255)     # Player
RED = (255, 50, 50)       # Hazards
GREEN = (50, 255, 50)     # Goals / Easy Mode / Fake Traps
ORANGE = (255, 165, 0)    # Hard Mode / Falling Traps
GRAY = (100, 100, 100)    # Standard Platforms
DARK_GRAY = (60, 60, 60)  # Spawners
LIGHT_GRAY = (180, 180, 180)

# Fonts
font_large = pygame.font.SysFont(None, 64)
font_medium = pygame.font.SysFont(None, 36)
font_small = pygame.font.SysFont(None, 24)

class Player:
    def __init__(self, x, y):
        self.rect = pygame.Rect(x, y, 30, 30)
        self.start_x = x
        self.start_y = y
        self.vel_y = 0
        self.speed = 5
        self.on_ground = False

    def move(self, dx, dy, platforms):
        self.rect.x += dx
        for plat in platforms:
            p_rect = plat.rect if hasattr(plat, 'rect') else plat
            if self.rect.colliderect(p_rect):
                if dx > 0: self.rect.right = p_rect.left
                if dx < 0: self.rect.left = p_rect.right
        
        self.rect.y += dy
        self.on_ground = False
        for plat in platforms:
            p_rect = plat.rect if hasattr(plat, 'rect') else plat
            if self.rect.colliderect(p_rect):
                if dy > 0: 
                    self.rect.bottom = p_rect.top
                    self.vel_y = 0
                    self.on_ground = True
                if dy < 0: 
                    self.rect.top = p_rect.bottom
                    self.vel_y = 0

    def update(self, platforms):
        keys = pygame.key.get_pressed()
        dx = 0
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            dx = -self.speed
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            dx = self.speed

        self.vel_y += 0.5
        if self.vel_y > 15:
            self.vel_y = 15
            
        self.move(dx, self.vel_y, platforms)

    def jump(self):
        if self.on_ground:
            self.vel_y = -10

    def reset_position(self):
        self.rect.x = self.start_x
        self.rect.y = self.start_y
        self.vel_y = 0
        
    def draw(self, surface):
        pygame.draw.rect(surface, BLUE, self.rect)

# --- Dynamic Hazard Systems ---

class TrollSpike:
    def __init__(self, x, y, width=40, height=40, is_fake=False):
        self.rect = pygame.Rect(x, y, width, height)
        self.is_visible = is_fake
        self.is_fake = is_fake
        self.discovered = False

    def check_collision(self, player_rect):
        if self.rect.colliderect(player_rect):
            self.is_visible = True
            if not self.is_fake:
                self.discovered = True
                return True
        return False

    def reset(self):
        if not self.is_fake and not self.discovered:
            self.is_visible = False

    def draw(self, surface):
        if self.is_visible or self.discovered:
            color = GREEN if self.is_fake else RED
            alpha = 100 if (self.discovered and not self.is_fake) else 255
            trap_surf = pygame.Surface((self.rect.width, self.rect.height), pygame.SRCALPHA)
            points = [(0, self.rect.height), (self.rect.width//2, 0), (self.rect.width, self.rect.height)]
            pygame.draw.polygon(trap_surf, (*color, alpha), points)
            surface.blit(trap_surf, self.rect.topleft)

class FakeOutDrop:
    def __init__(self, x, y, width=40, height=40):
        self.rect = pygame.Rect(x, y, width, height)
        self.start_y = y
        self.start_x = x
        self.state = "IDLE" 
        self.vel_y = 0
        
    def update(self, player):
        is_under = abs(player.rect.centerx - self.rect.centerx) < 50 and player.rect.y > self.rect.y
        if self.state == "IDLE":
            if is_under:
                self.state = "SHAKING"
        elif self.state == "SHAKING":
            self.rect.x = self.start_x + random.randint(-4, 4)
            if not is_under or player.vel_y < -2:
                self.state = "FALLING"
                self.rect.x = self.start_x 
        elif self.state == "FALLING":
            self.vel_y += 0.5
            self.rect.y += self.vel_y

    def reset(self):
        self.rect.y = self.start_y
        self.rect.x = self.start_x
        self.vel_y = 0
        self.state = "IDLE"

    def draw(self, surface):
        pygame.draw.rect(surface, ORANGE, self.rect)

class InvisibleBlock:
    def __init__(self, x, y, width=40, height=40):
        self.rect = pygame.Rect(x, y, width, height)
        self.is_visible = False
        self.discovered = False

    def check_trigger(self, player_rect):
        if self.rect.colliderect(player_rect):
            self.is_visible = True
            self.discovered = True

    def reset(self):
        if not self.discovered:
            self.is_visible = False

    def draw(self, surface):
        if self.is_visible or self.discovered:
            pygame.draw.rect(surface, RED, self.rect, 2)

class Projectile:
    def __init__(self, x, y, speed_x):
        self.rect = pygame.Rect(x, y, 16, 16)
        self.speed_x = speed_x

    def update(self):
        self.rect.x += self.speed_x

    def draw(self, surface):
        pygame.draw.circle(surface, RED, self.rect.center, 8)

class ProjectileSpawner:
    def __init__(self, x, y, interval_frames, speed_x):
        self.rect = pygame.Rect(x, y, 30, 30)
        self.interval = interval_frames
        self.speed_x = speed_x
        self.timer = 0
        self.projectiles = []

    def update(self):
        self.timer += 1
        if self.timer >= self.interval:
            self.projectiles.append(Projectile(self.rect.centerx, self.rect.centery - 8, self.speed_x))
            self.timer = 0
        
        for p in self.projectiles[:]:
            p.update()
            if p.rect.right < 0 or p.rect.left > WIDTH:
                self.projectiles.remove(p)

    def check_collision(self, player_rect):
        for p in self.projectiles:
            if player_rect.colliderect(p.rect):
                return True
        return False

    def reset(self):
        self.projectiles.clear()
        self.timer = 0

    def draw(self, surface):
        pygame.draw.rect(surface, DARK_GRAY, self.rect)
        for p in self.projectiles:
            p.draw(surface)

class Goal:
    def __init__(self, x, y, width, height, is_teleporting=False, tp_x=0, tp_y=0, tp_dist=150):
        self.rect = pygame.Rect(x, y, width, height)
        self.orig_x = x
        self.orig_y = y
        self.is_teleporting = is_teleporting
        self.tp_x = tp_x
        self.tp_y = tp_y
        self.tp_dist = tp_dist
        self.has_teleported = False

    def update(self, player):
        if self.is_teleporting and not self.has_teleported:
            dist = math.hypot(self.rect.centerx - player.rect.centerx, self.rect.centery - player.rect.centery)
            if dist < self.tp_dist:
                self.rect.x = self.tp_x
                self.rect.y = self.tp_y
                self.has_teleported = True

    def reset(self):
        pass

    def draw(self, surface):
        pygame.draw.rect(surface, GREEN, self.rect)

# --- Fireworks System ---
class Particle:
    def __init__(self, x, y, color):
        self.x = x
        self.y = y
        self.color = color
        angle = random.uniform(0, 2 * math.pi)
        speed = random.uniform(2, 6)
        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed
        self.life = 255

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.vy += 0.1  # Gravity
        self.life -= 5

    def draw(self, surface):
        if self.life > 0:
            # Fade out trick using alpha not strictly needed for dots, but keeping it clean
            pygame.draw.circle(surface, self.color, (int(self.x), int(self.y)), 3)


# --- Scene Configuration ---

def load_menu():
    platforms = [pygame.Rect(0, HEIGHT - 40, WIDTH, 40)]
    # Widened doors to 120 pixels to easily fit the squares while looking proportionate
    easy_door = pygame.Rect(120, HEIGHT - 140, 120, 100)
    hard_door = pygame.Rect(560, HEIGHT - 140, 120, 100)
    return platforms, easy_door, hard_door

def load_level_1():
    platforms = [pygame.Rect(0, HEIGHT - 40, WIDTH, 40)]
    traps = [
        TrollSpike(250, HEIGHT - 80),                         
        TrollSpike(450, HEIGHT - 80, is_fake=True),          
        TrollSpike(490, HEIGHT - 80),                         
        TrollSpike(620, HEIGHT - 80)                          
    ]
    drops = [FakeOutDrop(300, HEIGHT - 300)]
    goal = Goal(730, HEIGHT - 100, 40, 60)
    return platforms, traps, [], drops, [], goal

def load_level_2():
    platforms = [
        pygame.Rect(0, HEIGHT - 40, 150, 40),
        pygame.Rect(300, HEIGHT - 80, 120, 20),
        pygame.Rect(550, HEIGHT - 160, 120, 20),
        pygame.Rect(700, HEIGHT - 260, 100, 300)
    ]
    traps = [TrollSpike(340, HEIGHT - 120)]
    blocks = [
        InvisibleBlock(200, HEIGHT - 100, 40, 40), 
        InvisibleBlock(450, HEIGHT - 150, 40, 40)  
    ]
    drops = [FakeOutDrop(590, HEIGHT - 450)]
    goal = Goal(730, HEIGHT - 320, 40, 60, is_teleporting=True, tp_x=10, tp_y=HEIGHT - 100, tp_dist=200)
    return platforms, traps, blocks, drops, [], goal

def load_level_3():
    platforms = [
        pygame.Rect(0, HEIGHT - 40, 150, 40),
        pygame.Rect(200, HEIGHT - 40, 150, 40),
        pygame.Rect(400, HEIGHT - 40, 150, 40),
        pygame.Rect(650, HEIGHT - 150, 150, 20),
        # Added cover blocks so the player has safe spots to hide behind
        pygame.Rect(320, HEIGHT - 80, 20, 40), 
        pygame.Rect(520, HEIGHT - 80, 20, 40)  
    ]
    spawners = [
        # Slowed down projectiles and increased the delay frames to make it much more manageable
        ProjectileSpawner(750, HEIGHT - 180, interval_frames=120, speed_x=-3), 
        ProjectileSpawner(750, HEIGHT - 70, interval_frames=160, speed_x=-4), 
        ProjectileSpawner(750, HEIGHT - 110, interval_frames=200, speed_x=-2) 
    ]
    traps = [TrollSpike(250, HEIGHT - 80)] 
    goal = Goal(730, HEIGHT - 210, 40, 60)
    return platforms, traps, [], [], spawners, goal

# --- Initialization ---
state = "MENU"
difficulty = "EASY"
lives = 5
current_level = 1

player = Player(WIDTH // 2, HEIGHT - 100)
menu_plats, easy_door, hard_door = load_menu()
lvl_plats, lvl_traps, lvl_blocks, lvl_drops, lvl_spawners, lvl_goal = [], [], [], [], [], None
fireworks = []

# --- Main Engine Loop ---
running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            if event.key in [pygame.K_SPACE, pygame.K_UP, pygame.K_w]:
                if state in ["MENU", "PLAYING"]:
                    player.jump()
                elif state in ["GAME_OVER", "VICTORY"]:
                    state = "MENU"
                    player = Player(WIDTH // 2, HEIGHT - 100)
                    fireworks.clear()

    # --- Engine State Logic ---
    if state == "MENU":
        player.update(menu_plats)
        
        if player.rect.colliderect(easy_door):
            difficulty = "EASY"
            lives = 5 
            current_level = 1
            lvl_plats, lvl_traps, lvl_blocks, lvl_drops, lvl_spawners, lvl_goal = load_level_1()
            player = Player(50, HEIGHT - 100)
            state = "PLAYING"
        elif player.rect.colliderect(hard_door):
            difficulty = "HARD"
            lives = 1
            current_level = 1
            lvl_plats, lvl_traps, lvl_blocks, lvl_drops, lvl_spawners, lvl_goal = load_level_1()
            player = Player(50, HEIGHT - 100)
            state = "PLAYING"

    elif state == "PLAYING":
        if difficulty == "EASY" and lives == 1:
            for trap in lvl_traps:
                if not trap.is_fake:
                    trap.discovered = True
            for b in lvl_blocks:
                b.discovered = True

        active_structures = lvl_plats + [b.rect for b in lvl_blocks if b.is_visible or b.discovered]
        player.update(active_structures)
        if lvl_goal:
            lvl_goal.update(player)
            
        player_dead = player.rect.y > HEIGHT
        
        for trap in lvl_traps:
            if trap.check_collision(player.rect): player_dead = True
        for b in lvl_blocks:
            b.check_trigger(player.rect)
        for drop in lvl_drops:
            drop.update(player)
            if player.rect.colliderect(drop.rect): player_dead = True
        for spawner in lvl_spawners:
            spawner.update()
            if spawner.check_collision(player.rect): player_dead = True

        if player_dead:
            lives -= 1
            if lives <= 0:
                state = "GAME_OVER"
            else:
                player.reset_position()
                for trap in lvl_traps: trap.reset()
                for b in lvl_blocks: b.reset()
                for drop in lvl_drops: drop.reset()
                for s in lvl_spawners: s.reset()
                if lvl_goal: lvl_goal.reset()

        if lvl_goal and player.rect.colliderect(lvl_goal.rect):
            if current_level == 1:
                current_level = 2
                lvl_plats, lvl_traps, lvl_blocks, lvl_drops, lvl_spawners, lvl_goal = load_level_2()
                player = Player(50, HEIGHT - 100)
            elif current_level == 2:
                current_level = 3
                lvl_plats, lvl_traps, lvl_blocks, lvl_drops, lvl_spawners, lvl_goal = load_level_3()
                player = Player(50, HEIGHT - 100)
            else:
                state = "VICTORY"

    elif state == "VICTORY":
        # Generate Fireworks
        if random.random() < 0.1:  # 10% chance per frame for a new explosion
            fx = random.randint(50, WIDTH - 50)
            fy = random.randint(50, HEIGHT // 2)
            color = random.choice([RED, GREEN, BLUE, ORANGE, WHITE, (255, 255, 0), (255, 0, 255)])
            for _ in range(40):
                fireworks.append(Particle(fx, fy, color))
                
        for p in fireworks[:]:
            p.update()
            if p.life <= 0:
                fireworks.remove(p)

    # --- Render Pipeline ---
    screen.fill(BLACK)
    
    if state == "MENU":
        for plat in menu_plats: pygame.draw.rect(screen, GRAY, plat)
        pygame.draw.rect(screen, GREEN, easy_door)
        pygame.draw.rect(screen, ORANGE, hard_door)
        
        title = font_large.render("TRY NOT TO DIE", True, WHITE)
        easy_lbl = font_medium.render("EASY (5)", True, WHITE)
        hard_lbl = font_medium.render("HARD (1)", True, WHITE)
        instr = font_small.render("Walk your square into a room to choose difficulty", True, LIGHT_GRAY)
        
        screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 150))
        # Position the text securely ABOVE the doors so it cannot bleed over the edges
        screen.blit(easy_lbl, (easy_door.centerx - easy_lbl.get_width() // 2, easy_door.top - 40))
        screen.blit(hard_lbl, (hard_door.centerx - hard_lbl.get_width() // 2, hard_door.top - 40))
        screen.blit(instr, (WIDTH // 2 - instr.get_width() // 2, 230))
        player.draw(screen)

    elif state == "PLAYING":
        for plat in lvl_plats: pygame.draw.rect(screen, GRAY, plat)
        for trap in lvl_traps: trap.draw(screen)
        for b in lvl_blocks: b.draw(screen)
        for drop in lvl_drops: drop.draw(screen)
        for spawner in lvl_spawners: spawner.draw(screen)
            
        if lvl_goal:
            lvl_goal.draw(screen)
            
        player.draw(screen)
        
        hud_text = font_small.render(f"Level: {current_level}  |  Lives Remaining: {lives}  |  Difficulty: {difficulty}", True, WHITE)
        screen.blit(hud_text, (20, 20))

    elif state == "GAME_OVER":
        msg = font_large.render("DIED COMPLETED.", True, RED)
        sub = font_medium.render("Press JUMP to return to main menu", True, WHITE)
        screen.blit(msg, (WIDTH // 2 - msg.get_width() // 2, HEIGHT // 3))
        screen.blit(sub, (WIDTH // 2 - sub.get_width() // 2, HEIGHT // 2))

    elif state == "VICTORY":
        # Draw Fireworks first so they fall behind the pop-up
        for p in fireworks:
            p.draw(screen)
            
        # Draw Motivating Pop-Up Box
        box_width, box_height = 500, 250
        box_rect = pygame.Rect(WIDTH//2 - box_width//2, HEIGHT//2 - box_height//2, box_width, box_height)
        pygame.draw.rect(screen, (30, 30, 50), box_rect)
        pygame.draw.rect(screen, WHITE, box_rect, 4)
        
        msg = font_large.render("YOU SURVIVED!", True, GREEN)
        motivate = font_medium.render("Incredible memory and reflexes!", True, ORANGE)
        sub = font_small.render("Press JUMP to play again", True, LIGHT_GRAY)
        
        screen.blit(msg, (WIDTH // 2 - msg.get_width() // 2, box_rect.top + 40))
        screen.blit(motivate, (WIDTH // 2 - motivate.get_width() // 2, box_rect.centery))
        screen.blit(sub, (WIDTH // 2 - sub.get_width() // 2, box_rect.bottom - 40))

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
sys.exit()
