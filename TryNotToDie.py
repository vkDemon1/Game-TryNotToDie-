import pygame
import sys
import random
import math
import array
import json
import os

# Initialize pygame
pygame.init()

# Screen dimensions and settings
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Try Not To Die 🎮")
clock = pygame.time.Clock()

# Virtual game surface for screen shake & rendering
game_surf = pygame.Surface((WIDTH, HEIGHT))

# Color Palette
WHITE = (255, 255, 255)
BLACK = (15, 15, 25)
DARK_BG = (22, 22, 35)
GRID_COLOR = (30, 32, 50)
BLUE = (50, 150, 255)       # Player
RED = (255, 60, 60)         # Hazards
GREEN = (50, 255, 120)      # Goal / Easy Mode
ORANGE = (255, 165, 0)      # Falling Traps / Hard Mode
CYAN = (0, 230, 255)        # Moving / Special Platforms
PURPLE = (180, 70, 255)     # Spring Pads / Gravity Flip
GRAY = (90, 95, 110)        # Solid Platforms
DARK_GRAY = (50, 55, 65)    # Spawners / Cover
ICE_BLUE = (175, 225, 255)  # Ice Platforms
LIGHT_GRAY = (190, 195, 205)
GOLD = (255, 215, 0)

# Fonts
font_large = pygame.font.SysFont(None, 64)
font_medium = pygame.font.SysFont(None, 36)
font_small = pygame.font.SysFont(None, 24)

# --- Save Data Management ---
SAVE_FILE = "save_data.json"

def load_save_data():
    default_data = {"best_times": {}, "best_total_time": None, "total_deaths": 0, "total_coins": 0}
    if os.path.exists(SAVE_FILE):
        try:
            with open(SAVE_FILE, "r") as f:
                data = json.load(f)
                if "total_coins" not in data: data["total_coins"] = 0
                return data
        except Exception:
            return default_data
    return default_data

def save_game_data(data):
    try:
        with open(SAVE_FILE, "w") as f:
            json.dump(data, f, indent=2)
    except Exception as e:
        print(f"Error saving data: {e}")

save_data = load_save_data()

# --- Audio SFX Synthesis ---
sound_enabled = False
jump_sound = None
death_sound = None
victory_sound = None
click_sound = None
bounce_sound = None
crumble_sound = None
coin_sound = None
dash_sound = None

try:
    pygame.mixer.init(frequency=22050, size=-16, channels=1)
    sound_enabled = True
except Exception as e:
    print(f"Warning: Audio device not available. SFX disabled. Error: {e}")

def play_sfx(sound):
    if sound_enabled and sound:
        try:
            sound.play()
        except Exception:
            pass

def generate_jump_sound():
    sample_rate = 22050
    duration = 0.15
    num_samples = int(sample_rate * duration)
    data = array.array('h')
    for i in range(num_samples):
        t = float(i) / num_samples
        freq = 150 + t * 380
        val = math.sin(2 * math.pi * freq * (float(i) / sample_rate))
        decay = 1.0 - t
        amplitude = 32767 * 0.2 * decay
        data.append(int(val * amplitude))
    return pygame.mixer.Sound(buffer=data)

def generate_death_sound():
    sample_rate = 22050
    duration = 0.35
    num_samples = int(sample_rate * duration)
    data = array.array('h')
    for i in range(num_samples):
        t = float(i) / num_samples
        freq = 420 - t * 370
        val = 1.0 if math.sin(2 * math.pi * freq * (float(i) / sample_rate)) > 0 else -1.0
        decay = 1.0 - t
        amplitude = 32767 * 0.18 * decay
        data.append(int(val * amplitude))
    return pygame.mixer.Sound(buffer=data)

def generate_victory_sound():
    sample_rate = 22050
    duration = 0.6
    num_samples = int(sample_rate * duration)
    data = array.array('h')
    notes = [261.63, 329.63, 392.00, 523.25, 659.25]
    for i in range(num_samples):
        t = float(i) / num_samples
        note_idx = min(int(t * len(notes)), len(notes) - 1)
        freq = notes[note_idx]
        val = math.sin(2 * math.pi * freq * (float(i) / sample_rate))
        decay = 1.0 - t
        amplitude = 32767 * 0.22 * decay
        data.append(int(val * amplitude))
    return pygame.mixer.Sound(buffer=data)

def generate_click_sound():
    sample_rate = 22050
    duration = 0.05
    num_samples = int(sample_rate * duration)
    data = array.array('h')
    for i in range(num_samples):
        t = float(i) / num_samples
        val = 1.0 if math.sin(2 * math.pi * 1000 * (float(i) / sample_rate)) > 0 else -1.0
        decay = 1.0 - t
        amplitude = 32767 * 0.1 * decay
        data.append(int(val * amplitude))
    return pygame.mixer.Sound(buffer=data)

def generate_bounce_sound():
    sample_rate = 22050
    duration = 0.2
    num_samples = int(sample_rate * duration)
    data = array.array('h')
    for i in range(num_samples):
        t = float(i) / num_samples
        freq = 300 + math.sin(t * math.pi) * 350
        val = math.sin(2 * math.pi * freq * (float(i) / sample_rate))
        decay = 1.0 - t
        amplitude = 32767 * 0.25 * decay
        data.append(int(val * amplitude))
    return pygame.mixer.Sound(buffer=data)

def generate_crumble_sound():
    sample_rate = 22050
    duration = 0.25
    num_samples = int(sample_rate * duration)
    data = array.array('h')
    for i in range(num_samples):
        t = float(i) / num_samples
        val = random.uniform(-1.0, 1.0)
        decay = 1.0 - t
        amplitude = 32767 * 0.12 * decay
        data.append(int(val * amplitude))
    return pygame.mixer.Sound(buffer=data)

def generate_coin_sound():
    sample_rate = 22050
    duration = 0.1
    num_samples = int(sample_rate * duration)
    data = array.array('h')
    for i in range(num_samples):
        t = float(i) / num_samples
        freq = 800 + t * 400
        val = math.sin(2 * math.pi * freq * (float(i) / sample_rate))
        decay = 1.0 - t
        amplitude = 32767 * 0.15 * decay
        data.append(int(val * amplitude))
    return pygame.mixer.Sound(buffer=data)

def generate_dash_sound():
    sample_rate = 22050
    duration = 0.15
    num_samples = int(sample_rate * duration)
    data = array.array('h')
    for i in range(num_samples):
        t = float(i) / num_samples
        freq = 300 - t * 200
        val = random.uniform(-1.0, 1.0) * 0.5 + math.sin(2 * math.pi * freq * (float(i) / sample_rate)) * 0.5
        decay = 1.0 - t
        amplitude = 32767 * 0.1 * decay
        data.append(int(val * amplitude))
    return pygame.mixer.Sound(buffer=data)


if sound_enabled:
    try:
        jump_sound = generate_jump_sound()
        death_sound = generate_death_sound()
        victory_sound = generate_victory_sound()
        click_sound = generate_click_sound()
        bounce_sound = generate_bounce_sound()
        crumble_sound = generate_crumble_sound()
        coin_sound = generate_coin_sound()
        dash_sound = generate_dash_sound()
    except Exception as e:
        print(f"Error synthesizing sound: {e}")
        sound_enabled = False

# --- Player Class ---
class Player:
    def __init__(self, x, y):
        self.rect = pygame.Rect(x, y, 30, 30)
        self.start_x = x
        self.start_y = y
        self.x = float(x)
        self.y = float(y)
        self.vel_x = 0.0
        self.vel_y = 0.0
        self.speed = 5.0
        self.accel = 0.45
        self.friction = 0.8
        self.gravity_dir = 1  # 1 for normal down, -1 for upside down
        self.on_ground = False
        self.coyote_timer = 0
        self.jump_buffer_timer = 0
        self.squish_x = 1.0
        self.squish_y = 1.0
        self.blink_timer = random.randint(100, 200)
        self.is_blinking = False
        self.riding_platform = None
        self.dash_cooldown = 0
        self.is_dashing = False
        self.dash_timer = 0
        self.facing_right = True

    def move(self, dx, dy, platforms, invisible_blocks=[]):
        # Apply riding platform velocity horizontally & vertically if on one
        if self.riding_platform:
            dx += self.riding_platform.dx
            if (self.gravity_dir == 1 and self.riding_platform.dy > 0) or (self.gravity_dir == -1 and self.riding_platform.dy < 0):
                self.y += self.riding_platform.dy
                self.rect.y = round(self.y)

        # Horizontal movement and collision
        self.x += dx
        self.rect.x = round(self.x)
        for plat in platforms:
            p_rect = plat.rect if hasattr(plat, 'rect') else plat
            if self.rect.colliderect(p_rect):
                if dx > 0: 
                    self.rect.right = p_rect.left
                    self.x = float(self.rect.x)
                    self.vel_x = 0.0
                if dx < 0: 
                    self.rect.left = p_rect.right
                    self.x = float(self.rect.x)
                    self.vel_x = 0.0
        
        # Vertical movement and collision
        self.y += dy
        self.rect.y = round(self.y)
        was_on_ground = self.on_ground
        self.on_ground = False
        self.riding_platform = None
        on_ice = False

        for plat in platforms:
            p_rect = plat.rect if hasattr(plat, 'rect') else plat
            if self.rect.colliderect(p_rect):
                if self.gravity_dir == 1 and dy >= 0: 
                    self.rect.bottom = p_rect.top
                    self.y = float(self.rect.y)
                    self.vel_y = 0.0
                    self.on_ground = True
                    if getattr(plat, 'is_ice', False): on_ice = True
                    if hasattr(plat, 'dx'): self.riding_platform = plat
                    if not was_on_ground: self.squish_x = 1.35; self.squish_y = 0.7
                elif self.gravity_dir == -1 and dy <= 0:
                    self.rect.top = p_rect.bottom
                    self.y = float(self.rect.y)
                    self.vel_y = 0.0
                    self.on_ground = True
                    if getattr(plat, 'is_ice', False): on_ice = True
                    if hasattr(plat, 'dx'): self.riding_platform = plat
                    if not was_on_ground: self.squish_x = 1.35; self.squish_y = 0.7
                elif self.gravity_dir == 1 and dy < 0:
                    self.rect.top = p_rect.bottom
                    self.y = float(self.rect.y)
                    self.vel_y = 0.0
                elif self.gravity_dir == -1 and dy > 0:
                    self.rect.bottom = p_rect.top
                    self.y = float(self.rect.y)
                    self.vel_y = 0.0

        # Adjust friction on ice
        if on_ice:
            self.friction = 0.96
        else:
            self.friction = 0.8

        # Handle invisible blocks collision when moving up in normal gravity
        if self.gravity_dir == 1 and dy < 0:
            for block in invisible_blocks:
                if not (block.is_visible or block.discovered):
                    if self.rect.colliderect(block.rect):
                        if (self.rect.top - dy) >= block.rect.bottom:
                            block.is_visible = True
                            block.discovered = True
                            self.rect.top = block.rect.bottom
                            self.y = float(self.rect.y)
                            self.vel_y = 0.0
                            play_sfx(click_sound)
                            global screen_shake
                            screen_shake = max(screen_shake, 6)

    def update(self, platforms, invisible_blocks=[]):
        # Lerp squish deformation back to 1.0
        self.squish_x += (1.0 - self.squish_x) * 0.15
        self.squish_y += (1.0 - self.squish_y) * 0.15

        # Eye blink logic
        self.blink_timer -= 1
        if self.blink_timer <= 0:
            self.is_blinking = True
            if self.blink_timer <= -8:
                self.is_blinking = False
                self.blink_timer = random.randint(120, 240)

        keys = pygame.key.get_pressed()
        target_dx = 0
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            target_dx = -self.speed
            self.facing_right = False
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            target_dx = self.speed
            self.facing_right = True

        if self.dash_cooldown > 0:
            self.dash_cooldown -= 1
            
        if (keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT] or keys[pygame.K_z]) and self.dash_cooldown == 0 and not self.is_dashing:
            self.is_dashing = True
            self.dash_timer = 12
            self.dash_cooldown = 60
            self.vel_y = 0
            play_sfx(dash_sound)
            
        if self.is_dashing:
            target_dx = 15.0 if self.facing_right else -15.0
            self.vel_y = 0
            self.dash_timer -= 1
            if self.dash_timer <= 0:
                self.is_dashing = False

        if target_dx != 0:
            self.vel_x += (target_dx - self.vel_x) * self.accel
        else:
            self.vel_x *= self.friction
            if abs(self.vel_x) < 0.1:
                self.vel_x = 0.0

        # Gravity implementation
        self.vel_y += 0.5 * self.gravity_dir
        if self.gravity_dir == 1 and self.vel_y > 15.0:
            self.vel_y = 15.0
        elif self.gravity_dir == -1 and self.vel_y < -15.0:
            self.vel_y = -15.0

        # Timers
        if self.on_ground:
            self.coyote_timer = 6
        elif self.coyote_timer > 0:
            self.coyote_timer -= 1

        if self.jump_buffer_timer > 0:
            self.jump_buffer_timer -= 1

        if self.jump_buffer_timer > 0 and self.on_ground:
            self.do_jump()
            self.jump_buffer_timer = 0

        self.move(self.vel_x, self.vel_y, platforms, invisible_blocks)

    def jump(self):
        if self.on_ground or self.coyote_timer > 0:
            self.do_jump()
        else:
            self.jump_buffer_timer = 6

    def do_jump(self):
        self.vel_y = -10.5 * self.gravity_dir
        self.coyote_timer = 0
        self.on_ground = False
        self.squish_x = 0.7
        self.squish_y = 1.35
        play_sfx(jump_sound)

    def reset_position(self):
        self.rect.x = self.start_x
        self.rect.y = self.start_y
        self.x = float(self.start_x)
        self.y = float(self.start_y)
        self.vel_x = 0.0
        self.vel_y = 0.0
        self.gravity_dir = 1
        self.on_ground = False
        self.coyote_timer = 0
        self.jump_buffer_timer = 0
        self.squish_x = 1.0
        self.squish_y = 1.0
        self.riding_platform = None
        self.dash_cooldown = 0
        self.is_dashing = False
        self.dash_timer = 0
        
    def draw(self, surface):
        w = int(self.rect.width * self.squish_x)
        h = int(self.rect.height * self.squish_y)
        cx = self.rect.centerx
        cy = self.rect.bottom if self.gravity_dir == 1 else self.rect.top
        
        if self.gravity_dir == 1:
            draw_rect = pygame.Rect(cx - w // 2, cy - h, w, h)
        else:
            draw_rect = pygame.Rect(cx - w // 2, cy, w, h)
            
        # Player Body
        pygame.draw.rect(surface, BLUE, draw_rect, border_radius=4)
        pygame.draw.rect(surface, WHITE, draw_rect, 2, border_radius=4)
        
        # Expressive Eyes
        if not self.is_blinking:
            eye_off_x = int(max(-3, min(3, self.vel_x * 0.6)))
            eye_y = draw_rect.top + 8 if self.gravity_dir == 1 else draw_rect.bottom - 8
            pygame.draw.circle(surface, WHITE, (draw_rect.centerx - 6 + eye_off_x, eye_y), 4)
            pygame.draw.circle(surface, WHITE, (draw_rect.centerx + 6 + eye_off_x, eye_y), 4)
            pygame.draw.circle(surface, BLACK, (draw_rect.centerx - 6 + eye_off_x, eye_y), 2)
            pygame.draw.circle(surface, BLACK, (draw_rect.centerx + 6 + eye_off_x, eye_y), 2)
        else:
            eye_y = draw_rect.top + 8 if self.gravity_dir == 1 else draw_rect.bottom - 8
            pygame.draw.line(surface, WHITE, (draw_rect.centerx - 9, eye_y), (draw_rect.centerx - 3, eye_y), 2)
            pygame.draw.line(surface, WHITE, (draw_rect.centerx + 3, eye_y), (draw_rect.centerx + 9, eye_y), 2)

# --- Dynamic Hazard & Mechanic Systems ---

class TrollSpike:
    def __init__(self, x, y, width=40, height=40, is_fake=False):
        self.orig_y = y
        self.rect = pygame.Rect(x, y + height, width, height)
        self.trigger_rect = pygame.Rect(x - 20, y - 60, width + 40, height + 60)
        self.is_fake = is_fake
        self.state = "HIDDEN"
        self.discovered = False
        self.width = width
        self.height = height
        
        self.surf_opaque = pygame.Surface((width, height), pygame.SRCALPHA)
        color = GREEN if is_fake else RED
        points = [(0, height), (width//2, 0), (width, height)]
        pygame.draw.polygon(self.surf_opaque, (*color, 255), points)
        pygame.draw.polygon(self.surf_opaque, (255, 255, 255, 200), points, 2)
        
        self.surf_semi = pygame.Surface((width, height), pygame.SRCALPHA)
        pygame.draw.polygon(self.surf_semi, (*color, 100), points)

    def update(self, player):
        if self.state == "HIDDEN" and not self.is_fake:
            if self.trigger_rect.colliderect(player.rect) and not player.is_dashing:
                self.state = "POPPING"
                play_sfx(click_sound)
        
        if self.state == "POPPING":
            self.rect.y -= 12
            if self.rect.y <= self.orig_y:
                self.rect.y = self.orig_y
                self.state = "UP"

    def check_collision(self, player_rect):
        if not self.is_fake and (self.state == "POPPING" or self.state == "UP"):
            # Shrink collision box slightly to make it fairer
            hitbox = self.rect.inflate(-8, -8)
            if hitbox.colliderect(player_rect):
                self.discovered = True
                return True
        return False

    def reset(self):
        if not self.is_fake:
            self.state = "HIDDEN"
            self.rect.y = self.orig_y + self.height
            self.discovered = False

    def draw(self, surface):
        if self.is_fake:
            surface.blit(self.surf_opaque, (self.rect.x, self.orig_y))
        elif self.state != "HIDDEN" or self.discovered:
            if self.discovered:
                surface.blit(self.surf_semi, (self.rect.x, self.orig_y))
            else:
                surface.blit(self.surf_opaque, self.rect.topleft)

class Coin:
    def __init__(self, x, y):
        self.rect = pygame.Rect(x, y, 20, 20)
        self.collected = False
        self.start_y = y
        self.timer = random.uniform(0, 10)
        
    def update(self, player):
        if not self.collected:
            self.timer += 0.1
            self.rect.y = self.start_y + math.sin(self.timer) * 5
            if self.rect.colliderect(player.rect):
                self.collected = True
                play_sfx(coin_sound)
                global save_data
                save_data["total_coins"] = save_data.get("total_coins", 0) + 1
                return True
        return False
        
    def reset(self):
        self.collected = False
        self.rect.y = self.start_y
        
    def draw(self, surface):
        if not self.collected:
            w = 20 * abs(math.cos(self.timer * 0.5))
            if w > 2:
                pygame.draw.ellipse(surface, GOLD, (self.rect.centerx - w/2, self.rect.y, w, 20))
                pygame.draw.ellipse(surface, WHITE, (self.rect.centerx - w/2, self.rect.y, w, 20), 2)

class FakeOutDrop:
    def __init__(self, x, y, width=40, height=40):
        self.rect = pygame.Rect(x, y, width, height)
        self.start_y = y
        self.start_x = x
        self.state = "IDLE" 
        self.vel_y = 0.0
        
    def update(self, player):
        is_under = abs(player.rect.centerx - self.rect.centerx) < 50 and player.rect.y > self.rect.y
        if self.state == "IDLE":
            if is_under:
                self.state = "SHAKING"
                play_sfx(click_sound)
                global screen_shake
                screen_shake = max(screen_shake, 5)
        elif self.state == "SHAKING":
            self.rect.x = self.start_x + random.randint(-4, 4)
            if not is_under or player.vel_y < -2:
                self.state = "FALLING"
                self.rect.x = self.start_x 
                play_sfx(click_sound)
                screen_shake = max(screen_shake, 8)
        elif self.state == "FALLING":
            self.vel_y += 0.5
            self.rect.y += round(self.vel_y)

    def reset(self):
        self.rect.y = self.start_y
        self.rect.x = self.start_x
        self.vel_y = 0.0
        self.state = "IDLE"

    def draw(self, surface):
        pygame.draw.rect(surface, ORANGE, self.rect, border_radius=4)
        pygame.draw.rect(surface, WHITE, self.rect, 2, border_radius=4)

class InvisibleBlock:
    def __init__(self, x, y, width=40, height=40):
        self.rect = pygame.Rect(x, y, width, height)
        self.is_visible = False
        self.discovered = False

    def reset(self):
        if not self.discovered:
            self.is_visible = False

    def draw(self, surface):
        if self.is_visible or self.discovered:
            pygame.draw.rect(surface, RED, self.rect, 2, border_radius=4)

class IcePlatform:
    def __init__(self, x, y, width=120, height=20):
        self.rect = pygame.Rect(x, y, width, height)
        self.is_ice = True

    def draw(self, surface):
        pygame.draw.rect(surface, ICE_BLUE, self.rect, border_radius=4)
        pygame.draw.rect(surface, WHITE, self.rect, 2, border_radius=4)

class GravityZone:
    def __init__(self, x, y, width=60, height=60, grav_dir=-1):
        self.rect = pygame.Rect(x, y, width, height)
        self.grav_dir = grav_dir

    def check_trigger(self, player):
        if self.rect.colliderect(player.rect):
            if player.gravity_dir != self.grav_dir:
                player.gravity_dir = self.grav_dir
                player.vel_y = 0.0
                play_sfx(bounce_sound)
                global screen_shake
                screen_shake = max(screen_shake, 8)

    def draw(self, surface):
        color = PURPLE if self.grav_dir == -1 else GREEN
        s = pygame.Surface((self.rect.width, self.rect.height), pygame.SRCALPHA)
        pygame.draw.rect(s, (*color, 70), (0, 0, self.rect.width, self.rect.height), border_radius=8)
        pygame.draw.rect(s, (*color, 220), (0, 0, self.rect.width, self.rect.height), 2, border_radius=8)
        arrow_y = 15 if self.grav_dir == -1 else self.rect.height - 15
        arrow_tip = 5 if self.grav_dir == -1 else self.rect.height - 5
        pts = [(self.rect.width//2 - 10, arrow_y), (self.rect.width//2, arrow_tip), (self.rect.width//2 + 10, arrow_y)]
        pygame.draw.polygon(s, WHITE, pts)
        surface.blit(s, self.rect.topleft)

class Projectile:
    def __init__(self, x, y, speed_x):
        self.rect = pygame.Rect(x, y, 16, 16)
        self.speed_x = speed_x

    def update(self):
        self.rect.x += self.speed_x

    def draw(self, surface):
        pygame.draw.circle(surface, RED, self.rect.center, 8)
        pygame.draw.circle(surface, WHITE, self.rect.center, 8, 2)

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
        pygame.draw.rect(surface, DARK_GRAY, self.rect, border_radius=4)
        pygame.draw.rect(surface, WHITE, self.rect, 2, border_radius=4)
        for p in self.projectiles:
            p.draw(surface)

class CrumblingPlatform:
    def __init__(self, x, y, width=100, height=20):
        self.rect = pygame.Rect(x, y, width, height)
        self.start_x = x
        self.state = "SOLID"
        self.timer = 0

    def update(self, player):
        if self.state == "SOLID":
            if player.on_ground and self.rect.left <= player.rect.centerx <= self.rect.right:
                self.state = "SHAKING"
                self.timer = 35
                play_sfx(crumble_sound)
        elif self.state == "SHAKING":
            self.timer -= 1
            self.rect.x = self.start_x + random.randint(-2, 2)
            if self.timer <= 0:
                self.state = "BROKEN"
                self.rect.x = self.start_x
                self.timer = 120
        elif self.state == "BROKEN":
            self.timer -= 1
            if self.timer <= 0:
                self.state = "SOLID"

    def reset(self):
        self.state = "SOLID"
        self.rect.x = self.start_x
        self.timer = 0

    def draw(self, surface):
        if self.state == "SOLID":
            pygame.draw.rect(surface, (150, 100, 60), self.rect, border_radius=4)
            pygame.draw.rect(surface, WHITE, self.rect, 2, border_radius=4)
        elif self.state == "SHAKING":
            pygame.draw.rect(surface, ORANGE, self.rect, border_radius=4)
            pygame.draw.rect(surface, RED, self.rect, 2, border_radius=4)

class SpringPad:
    def __init__(self, x, y, width=50, height=20, power=-17.0):
        self.rect = pygame.Rect(x, y, width, height)
        self.power = power
        self.anim = 0

    def check_trigger(self, player):
        # 100% Reliable Trigger: inflate rect slightly to ensure overlap when standing on platform
        trigger_box = self.rect.inflate(4, 10)
        if trigger_box.colliderect(player.rect):
            if player.on_ground or (player.gravity_dir == 1 and player.vel_y >= -1.0) or (player.gravity_dir == -1 and player.vel_y <= 1.0):
                player.vel_y = self.power * player.gravity_dir
                player.y += self.power * player.gravity_dir  # Immediately displace player upwards!
                player.rect.y = round(player.y)
                player.on_ground = False
                player.squish_x = 0.6
                player.squish_y = 1.5
                self.anim = 14
                play_sfx(bounce_sound)
                global screen_shake
                screen_shake = max(screen_shake, 8)
                return True
        return False

    def update(self):
        if self.anim > 0:
            self.anim -= 1

    def reset(self):
        self.anim = 0

    def draw(self, surface):
        h = self.rect.height - (self.anim // 2)
        draw_rect = pygame.Rect(self.rect.x, self.rect.bottom - h, self.rect.width, h)
        
        pygame.draw.rect(surface, PURPLE, draw_rect, border_radius=4)
        pygame.draw.rect(surface, GOLD, draw_rect, 2, border_radius=4)

class MovingPlatform:
    def __init__(self, x1, y1, x2, y2, width=100, height=20, speed=2.0, is_ice=False):
        self.rect = pygame.Rect(x1, y1, width, height)
        self.x1, self.y1 = float(x1), float(y1)
        self.x2, self.y2 = float(x2), float(y2)
        self.curr_x, self.curr_y = self.x1, self.y1
        self.target_first = False
        self.speed = speed
        self.dx = 0.0
        self.dy = 0.0
        self.is_ice = is_ice

    def update(self):
        tx = self.x2 if not self.target_first else self.x1
        ty = self.y2 if not self.target_first else self.y1
        dist = math.hypot(tx - self.curr_x, ty - self.curr_y)
        if dist < self.speed:
            self.target_first = not self.target_first
            self.dx = 0.0
            self.dy = 0.0
        else:
            self.dx = ((tx - self.curr_x) / dist) * self.speed
            self.dy = ((ty - self.curr_y) / dist) * self.speed
            self.curr_x += self.dx
            self.curr_y += self.dy
            self.rect.x = round(self.curr_x)
            self.rect.y = round(self.curr_y)

    def reset(self):
        self.curr_x, self.curr_y = self.x1, self.y1
        self.rect.x = round(self.x1)
        self.rect.y = round(self.y1)
        self.target_first = False
        self.dx = 0.0
        self.dy = 0.0

    def draw(self, surface):
        color = ICE_BLUE if self.is_ice else CYAN
        pygame.draw.rect(surface, color, self.rect, border_radius=4)
        pygame.draw.rect(surface, WHITE, self.rect, 2, border_radius=4)

class MimicGoal:
    def __init__(self, x, y, width=40, height=60):
        self.rect = pygame.Rect(x, y, width, height)
        self.is_triggered = False

    def update(self, player):
        dist = math.hypot(self.rect.centerx - player.rect.centerx, self.rect.centery - player.rect.centery)
        if dist < 45:
            if not self.is_triggered:
                self.is_triggered = True
                play_sfx(click_sound)
                global screen_shake
                screen_shake = max(screen_shake, 12)

    def check_collision(self, player_rect):
        if self.is_triggered and self.rect.colliderect(player_rect):
            return True
        return False

    def reset(self):
        self.is_triggered = False

    def draw(self, surface):
        if not self.is_triggered:
            pygame.draw.rect(surface, GREEN, self.rect, border_radius=6)
            pygame.draw.rect(surface, WHITE, self.rect, 2, border_radius=6)
        else:
            pygame.draw.rect(surface, RED, self.rect, border_radius=4)
            points = [
                (self.rect.left, self.rect.top),
                (self.rect.centerx, self.rect.centery),
                (self.rect.right, self.rect.top),
                (self.rect.right, self.rect.bottom),
                (self.rect.centerx, self.rect.centery),
                (self.rect.left, self.rect.bottom)
            ]
            pygame.draw.polygon(surface, WHITE, points)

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
        self.angle = 0

    def update(self, player):
        self.angle += 3
        if self.is_teleporting and not self.has_teleported:
            dist = math.hypot(self.rect.centerx - player.rect.centerx, self.rect.centery - player.rect.centery)
            if dist < self.tp_dist:
                self.rect.x = self.tp_x
                self.rect.y = self.tp_y
                self.has_teleported = True
                play_sfx(click_sound)
                global screen_shake
                screen_shake = max(screen_shake, 8)

    def reset(self):
        self.rect.x = self.orig_x
        self.rect.y = self.orig_y
        self.has_teleported = False

    def draw(self, surface):
        pygame.draw.rect(surface, GREEN, self.rect, border_radius=6)
        pygame.draw.rect(surface, WHITE, self.rect, 2, border_radius=6)
        pulse = int(4 * math.sin(self.angle * 0.05))
        core_rect = self.rect.inflate(-12 + pulse, -12 + pulse)
        pygame.draw.rect(surface, CYAN, core_rect, border_radius=4)

# --- Visual Juice & Particles ---

class AmbientParticle:
    def __init__(self):
        self.x = random.randint(0, WIDTH)
        self.y = random.randint(0, HEIGHT)
        self.speed_y = random.uniform(-0.2, -0.8)
        self.size = random.randint(2, 4)
        self.alpha = random.randint(40, 100)

    def update(self):
        self.y += self.speed_y
        if self.y < 0:
            self.y = HEIGHT
            self.x = random.randint(0, WIDTH)

    def draw(self, surface):
        s = pygame.Surface((self.size, self.size), pygame.SRCALPHA)
        s.fill((180, 200, 255, self.alpha))
        surface.blit(s, (int(self.x), int(self.y)))

class DeathParticle:
    def __init__(self, x, y):
        self.x = float(x)
        self.y = float(y)
        angle = random.uniform(0, 2 * math.pi)
        speed = random.uniform(2.5, 8.0)
        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed - 2.5
        self.size = random.randint(4, 8)
        self.life = 255

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.vy += 0.22
        self.vx *= 0.98
        self.life -= 6

    def draw(self, surface):
        if self.life > 0:
            s = pygame.Surface((self.size, self.size), pygame.SRCALPHA)
            pygame.draw.rect(s, (50, 150, 255, max(0, self.life)), (0, 0, self.size, self.size))
            surface.blit(s, (int(self.x), int(self.y)))

class TrailParticle:
    def __init__(self, rect, color):
        self.rect = pygame.Rect(rect)
        self.color = color
        self.alpha = 130

    def update(self):
        self.alpha -= 14

    def draw(self, surface):
        if self.alpha > 0:
            s = pygame.Surface((self.rect.width, self.rect.height), pygame.SRCALPHA)
            pygame.draw.rect(s, (*self.color, self.alpha), (0, 0, self.rect.width, self.rect.height), border_radius=4)
            surface.blit(s, self.rect.topleft)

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
        self.vy += 0.1
        self.life -= 5

    def draw(self, surface):
        if self.life > 0:
            pygame.draw.circle(surface, self.color, (int(self.x), int(self.y)), 3)

# --- Level Configurations (8 Levels) ---

LEVEL_NAMES = [
    "LEVEL 1: LEAP OF FAITH",
    "LEVEL 2: TRUST ISSUES",
    "LEVEL 3: BULLET HELL",
    "LEVEL 4: WATCH YOUR STEP",
    "LEVEL 5: THE MIMIC TRAP",
    "LEVEL 6: SLIPPERY SLOPES",
    "LEVEL 7: GRAVITY SHIFT",
    "LEVEL 8: THE GRAND FINALE"
]

def load_menu():
    platforms = [pygame.Rect(0, HEIGHT - 40, WIDTH, 40)]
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
    coins = [Coin(400, HEIGHT - 120), Coin(600, HEIGHT - 120)]
    return platforms, traps, [], drops, [], [], [], [], [], None, goal, coins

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
    coins = [Coin(350, HEIGHT - 120), Coin(600, HEIGHT - 200)]
    return platforms, traps, blocks, drops, [], [], [], [], [], None, goal, coins

def load_level_3():
    platforms = [
        pygame.Rect(0, HEIGHT - 40, 150, 40),
        pygame.Rect(200, HEIGHT - 40, 150, 40),
        pygame.Rect(400, HEIGHT - 40, 150, 40),
        pygame.Rect(650, HEIGHT - 150, 150, 20),
        pygame.Rect(320, HEIGHT - 80, 20, 40), 
        pygame.Rect(520, HEIGHT - 80, 20, 40)  
    ]
    spawners = [
        ProjectileSpawner(750, HEIGHT - 180, interval_frames=120, speed_x=-3), 
        ProjectileSpawner(750, HEIGHT - 70, interval_frames=160, speed_x=-4), 
        ProjectileSpawner(750, HEIGHT - 110, interval_frames=200, speed_x=-2) 
    ]
    traps = [TrollSpike(250, HEIGHT - 80)] 
    goal = Goal(730, HEIGHT - 210, 40, 60)
    coins = [Coin(260, HEIGHT - 80), Coin(460, HEIGHT - 80)]
    return platforms, traps, [], [], spawners, [], [], [], [], None, goal, coins

def load_level_4():
    platforms = [
        pygame.Rect(0, HEIGHT - 40, 140, 40),
        pygame.Rect(600, HEIGHT - 250, 200, 40)  
    ]
    moving_plats = [
        MovingPlatform(160, HEIGHT - 100, 340, HEIGHT - 100, width=90, height=20, speed=2.2),
        MovingPlatform(440, HEIGHT - 240, 440, HEIGHT - 100, width=90, height=20, speed=2.5)
    ]
    crumbling = [
        CrumblingPlatform(340, HEIGHT - 180, width=90, height=20)
    ]
    springs = [
        SpringPad(110, HEIGHT - 55, width=40, height=15, power=-16.5)
    ]
    traps = [
        TrollSpike(110, 150),  
        TrollSpike(260, HEIGHT - 80)
    ]
    goal = Goal(710, HEIGHT - 310, 40, 60)
    coins = [Coin(220, HEIGHT - 150), Coin(550, HEIGHT - 180)]
    return platforms, traps, [], [], [], moving_plats, crumbling, springs, [], None, goal, coins

def load_level_5():
    platforms = [
        pygame.Rect(0, HEIGHT - 40, 140, 40),
        pygame.Rect(540, HEIGHT - 100, 90, 20),               # Dedicated middle Spring Platform
        pygame.Rect(680, HEIGHT - 40, 120, 40),               # Far right floor platform for Mimic Goal
        pygame.Rect(260, HEIGHT - 320, 260, 20)              # Overhead secret platform for Real Goal
    ]
    moving_plats = [
        MovingPlatform(160, HEIGHT - 100, 320, HEIGHT - 100, width=90, height=20, speed=2.5)
    ]
    crumbling = [
        CrumblingPlatform(380, HEIGHT - 100, width=120, height=20)
    ]
    springs = [
        SpringPad(560, HEIGHT - 115, width=50, height=15, power=-17.0) # SpringPad safely isolated in the middle!
    ]
    mimic = MimicGoal(720, HEIGHT - 100, 40, 60)              # Mimic Goal on far right floor
    real_goal = Goal(370, HEIGHT - 380, 40, 60)              # Real Goal on top secret platform
    traps = [
        TrollSpike(420, HEIGHT - 140)
    ]
    coins = [Coin(430, HEIGHT - 180)]
    return platforms, traps, [], [], [], moving_plats, crumbling, springs, [], mimic, real_goal, coins

def load_level_6():
    platforms = [
        pygame.Rect(0, HEIGHT - 40, 120, 40),
        IcePlatform(160, HEIGHT - 80, 140, 20),
        IcePlatform(360, HEIGHT - 160, 140, 20),
        pygame.Rect(560, HEIGHT - 220, 240, 40)
    ]
    drops = [
        FakeOutDrop(230, HEIGHT - 320),
        FakeOutDrop(420, HEIGHT - 460)
    ]
    traps = [
        TrollSpike(460, HEIGHT - 200) 
    ]
    goal = Goal(710, HEIGHT - 280, 40, 60)
    coins = [Coin(230, HEIGHT - 120), Coin(420, HEIGHT - 200)]
    return platforms, traps, [], drops, [], [], [], [], [], None, goal, coins

def load_level_7():
    platforms = [
        pygame.Rect(0, HEIGHT - 40, 140, 40),
        pygame.Rect(180, 60, 160, 30),        
        pygame.Rect(420, 60, 160, 30),        
        pygame.Rect(650, HEIGHT - 40, 150, 40) 
    ]
    grav_zones = [
        GravityZone(110, HEIGHT - 100, 60, 60, grav_dir=-1), 
        GravityZone(580, 90, 60, 60, grav_dir=1)            
    ]
    traps = [
        TrollSpike(250, 90), 
        TrollSpike(480, 90)
    ]
    spawners = [
        ProjectileSpawner(750, 80, interval_frames=130, speed_x=-3.5)
    ]
    goal = Goal(710, HEIGHT - 100, 40, 60)
    coins = [Coin(340, 40), Coin(600, 70)]
    return platforms, traps, [], [], spawners, [], [], [], grav_zones, None, goal, coins

def load_level_8():
    platforms = [
        pygame.Rect(0, HEIGHT - 40, 120, 40),
        pygame.Rect(320, 60, 160, 30),          
        pygame.Rect(640, HEIGHT - 40, 160, 40),
        pygame.Rect(300, HEIGHT - 450, 180, 20),
        pygame.Rect(260, HEIGHT - 40, 60, 40)    # Support for SpringPad
    ]
    moving_plats = [
        MovingPlatform(140, HEIGHT - 80, 260, HEIGHT - 80, width=90, height=20, speed=2.2, is_ice=True)
    ]
    crumbling = [
        CrumblingPlatform(370, 90, width=100, height=20)
    ]
    springs = [
        SpringPad(270, HEIGHT - 55, width=40, height=15, power=-17.0)
    ]
    grav_zones = [
        GravityZone(260, HEIGHT - 240, 60, 60, grav_dir=-1), 
        GravityZone(500, 90, 60, 60, grav_dir=1)             
    ]
    mimic = MimicGoal(700, HEIGHT - 100, 40, 60)
    real_goal = Goal(370, HEIGHT - 510, 40, 60)
    traps = [
        TrollSpike(410, 110),
        TrollSpike(410, HEIGHT - 80)
    ]
    spawners = [
        ProjectileSpawner(750, 180, interval_frames=140, speed_x=-4)
    ]
    coins = [Coin(400, 70), Coin(390, HEIGHT - 120)]
    return platforms, traps, [], [], spawners, moving_plats, crumbling, springs, grav_zones, mimic, real_goal, coins

# --- Initialization ---
state = "MENU"
difficulty = "EASY"
lives = 5
current_level = 1
total_deaths_session = 0

player = Player(WIDTH // 2, HEIGHT - 100)
menu_plats, easy_door, hard_door = load_menu()
lvl_plats, lvl_traps, lvl_blocks, lvl_drops, lvl_spawners, lvl_moving, lvl_crumbling, lvl_springs, lvl_grav, lvl_mimic, lvl_goal, lvl_coins = [], [], [], [], [], [], [], [], [], None, None, []

fireworks = []
death_particles = []
trail_particles = []
ambient_particles = [AmbientParticle() for _ in range(25)]
screen_shake = 0
transition_state = None
transition_timer = 0
transition_target = None

# Timers
level_start_time = 0
level_elapsed_time = 0
total_run_time = 0
level_times = {}

banner_text = ""
banner_timer = 0

def load_level(lvl_num):
    global lvl_plats, lvl_traps, lvl_blocks, lvl_drops, lvl_spawners, lvl_moving, lvl_crumbling, lvl_springs, lvl_grav, lvl_mimic, lvl_goal, lvl_coins
    global level_start_time, level_elapsed_time, banner_text, banner_timer
    
    if lvl_num == 1:
        lvl_plats, lvl_traps, lvl_blocks, lvl_drops, lvl_spawners, lvl_moving, lvl_crumbling, lvl_springs, lvl_grav, lvl_mimic, lvl_goal, lvl_coins = load_level_1()
    elif lvl_num == 2:
        lvl_plats, lvl_traps, lvl_blocks, lvl_drops, lvl_spawners, lvl_moving, lvl_crumbling, lvl_springs, lvl_grav, lvl_mimic, lvl_goal, lvl_coins = load_level_2()
    elif lvl_num == 3:
        lvl_plats, lvl_traps, lvl_blocks, lvl_drops, lvl_spawners, lvl_moving, lvl_crumbling, lvl_springs, lvl_grav, lvl_mimic, lvl_goal, lvl_coins = load_level_3()
    elif lvl_num == 4:
        lvl_plats, lvl_traps, lvl_blocks, lvl_drops, lvl_spawners, lvl_moving, lvl_crumbling, lvl_springs, lvl_grav, lvl_mimic, lvl_goal, lvl_coins = load_level_4()
    elif lvl_num == 5:
        lvl_plats, lvl_traps, lvl_blocks, lvl_drops, lvl_spawners, lvl_moving, lvl_crumbling, lvl_springs, lvl_grav, lvl_mimic, lvl_goal, lvl_coins = load_level_5()
    elif lvl_num == 6:
        lvl_plats, lvl_traps, lvl_blocks, lvl_drops, lvl_spawners, lvl_moving, lvl_crumbling, lvl_springs, lvl_grav, lvl_mimic, lvl_goal, lvl_coins = load_level_6()
    elif lvl_num == 7:
        lvl_plats, lvl_traps, lvl_blocks, lvl_drops, lvl_spawners, lvl_moving, lvl_crumbling, lvl_springs, lvl_grav, lvl_mimic, lvl_goal, lvl_coins = load_level_7()
    elif lvl_num == 8:
        lvl_plats, lvl_traps, lvl_blocks, lvl_drops, lvl_spawners, lvl_moving, lvl_crumbling, lvl_springs, lvl_grav, lvl_mimic, lvl_goal, lvl_coins = load_level_8()

    banner_text = LEVEL_NAMES[lvl_num - 1]
    banner_timer = 120
    level_start_time = pygame.time.get_ticks()
    level_elapsed_time = 0

def format_time(ms):
    total_seconds = ms / 1000.0
    minutes = int(total_seconds // 60)
    seconds = total_seconds % 60
    return f"{minutes:02d}:{seconds:05.2f}"

# --- Main Engine Loop ---
running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_m:
                sound_enabled = not sound_enabled
            if event.key in [pygame.K_ESCAPE, pygame.K_p]:
                if state == "PLAYING":
                    state = "PAUSED"
                elif state == "PAUSED":
                    state = "PLAYING"
            if event.key == pygame.K_r and state == "PLAYING":
                # Quick restart level hotkey
                total_deaths_session += 1
                save_data["total_deaths"] += 1
                save_game_data(save_data)
                player.reset_position()
                for trap in lvl_traps: trap.reset()
                for b in lvl_blocks: b.reset()
                for drop in lvl_drops: drop.reset()
                for s in lvl_spawners: s.reset()
                for m in lvl_moving: m.reset()
                for c in lvl_crumbling: c.reset()
                for sp in lvl_springs: sp.reset()
                if lvl_mimic: lvl_mimic.reset()
                if lvl_goal: lvl_goal.reset()
                for c in lvl_coins: c.reset()
                play_sfx(click_sound)

            if event.key in [pygame.K_SPACE, pygame.K_UP, pygame.K_w]:
                if state in ["MENU", "PLAYING"]:
                    player.jump()
                elif state in ["GAME_OVER", "VICTORY"]:
                    state = "MENU"
                    player = Player(WIDTH // 2, HEIGHT - 100)
                    fireworks.clear()
                    death_particles.clear()
                    trail_particles.clear()
                    screen_shake = 0

    # --- Engine State Logic ---
    if state == "MENU":
        player.update(menu_plats)
        
        if player.rect.colliderect(easy_door):
            difficulty = "EASY"
            lives = 5 
            current_level = 1
            total_deaths_session = 0
            total_run_time = 0
            level_times.clear()
            load_level(1)
            player = Player(50, HEIGHT - 100)
            state = "PLAYING"
            trail_particles.clear()
            death_particles.clear()
            screen_shake = 0
            play_sfx(victory_sound)
        elif player.rect.colliderect(hard_door):
            difficulty = "HARD"
            lives = 1
            current_level = 1
            total_deaths_session = 0
            total_run_time = 0
            level_times.clear()
            load_level(1)
            player = Player(50, HEIGHT - 100)
            state = "PLAYING"
            trail_particles.clear()
            death_particles.clear()
            screen_shake = 0
            play_sfx(victory_sound)

    elif state == "PLAYING":
        level_elapsed_time = pygame.time.get_ticks() - level_start_time
        if banner_timer > 0:
            banner_timer -= 1

        if difficulty == "EASY" and lives == 1:
            for trap in lvl_traps:
                if not trap.is_fake:
                    trap.discovered = True
            for b in lvl_blocks:
                b.discovered = True

        # 1. Update interactive platform mechanisms
        for m in lvl_moving: m.update()
        for c in lvl_crumbling: c.update(player)

        active_structures = lvl_plats + [b.rect for b in lvl_blocks if b.is_visible or b.discovered] + [m for m in lvl_moving] + [c for c in lvl_crumbling if c.state != "BROKEN"]
        
        # 2. Update player physics and ground snapping
        player.update(active_structures, lvl_blocks)

        # 3. Check SpringPad and GravityZone triggers AFTER player movement & ground snapping
        for sp in lvl_springs: 
            sp.update()
            sp.check_trigger(player)
        for gz in lvl_grav:
            gz.check_trigger(player)
        
        if lvl_goal: lvl_goal.update(player)
        if lvl_mimic: lvl_mimic.update(player)
        for c in lvl_coins: c.update(player)
            
        player_dead = player.rect.y > HEIGHT or player.rect.bottom < 0
        
        for trap in lvl_traps:
            trap.update(player)
            if trap.check_collision(player.rect): player_dead = True
        for drop in lvl_drops:
            drop.update(player)
            if player.rect.colliderect(drop.rect): player_dead = True
        for spawner in lvl_spawners:
            spawner.update()
            if spawner.check_collision(player.rect): player_dead = True
        if lvl_mimic and lvl_mimic.check_collision(player.rect):
            player_dead = True

        # Movement trails
        if abs(player.vel_x) > 1.5 or not player.on_ground:
            if random.random() < 0.4:
                trail_particles.append(TrailParticle(player.rect, BLUE))

        # Update visual juice
        for tp in trail_particles[:]:
            tp.update()
            if tp.alpha <= 0:
                trail_particles.remove(tp)

        for dp in death_particles[:]:
            dp.update()
            if dp.life <= 0:
                death_particles.remove(dp)

        if player_dead and transition_state is None:
            lives -= 1
            total_deaths_session += 1
            save_data["total_deaths"] += 1
            save_game_data(save_data)
            
            play_sfx(death_sound)
            screen_shake = 16
            for _ in range(35):
                death_particles.append(DeathParticle(player.rect.centerx, player.rect.centery))
                
            transition_state = "FADE_OUT"
            transition_timer = 40
            if lives <= 0:
                transition_target = "GAME_OVER"
            else:
                transition_target = "RESTART"

        if lvl_goal and player.rect.colliderect(lvl_goal.rect) and transition_state is None:
            play_sfx(victory_sound)
            level_times[current_level] = level_elapsed_time
            total_run_time += level_elapsed_time
            
            # Save level best time
            str_lvl = str(current_level)
            if str_lvl not in save_data["best_times"] or level_elapsed_time < save_data["best_times"][str_lvl]:
                save_data["best_times"][str_lvl] = level_elapsed_time
            save_game_data(save_data)

            transition_state = "FADE_OUT"
            transition_timer = 40
            if current_level < 8:
                transition_target = "NEXT_LEVEL"
            else:
                transition_target = "VICTORY"

        if transition_state == "FADE_OUT":
            transition_timer -= 1
            if transition_timer <= 0:
                if transition_target == "NEXT_LEVEL":
                    current_level += 1
                    load_level(current_level)
                    player = Player(50, HEIGHT - 100)
                    trail_particles.clear()
                    transition_state = "FADE_IN"
                    transition_timer = 40
                elif transition_target == "RESTART":
                    player.reset_position()
                    for trap in lvl_traps: trap.reset()
                    for b in lvl_blocks: b.reset()
                    for drop in lvl_drops: drop.reset()
                    for s in lvl_spawners: s.reset()
                    for m in lvl_moving: m.reset()
                    for c in lvl_crumbling: c.reset()
                    for sp in lvl_springs: sp.reset()
                    if lvl_mimic: lvl_mimic.reset()
                    if lvl_goal: lvl_goal.reset()
                    for c in lvl_coins: c.reset()
                    transition_state = "FADE_IN"
                    transition_timer = 40
                elif transition_target == "GAME_OVER":
                    state = "GAME_OVER"
                    transition_state = None
                elif transition_target == "VICTORY":
                    if save_data["best_total_time"] is None or total_run_time < save_data["best_total_time"]:
                        save_data["best_total_time"] = total_run_time
                    save_game_data(save_data)
                    state = "VICTORY"
                    transition_state = None
        elif transition_state == "FADE_IN":
            transition_timer -= 1
            if transition_timer <= 0:
                transition_state = None

    elif state == "VICTORY":
        if random.random() < 0.12:
            fx = random.randint(50, WIDTH - 50)
            fy = random.randint(50, HEIGHT // 2)
            color = random.choice([RED, GREEN, BLUE, ORANGE, WHITE, GOLD, PURPLE, CYAN])
            for _ in range(40):
                fireworks.append(Particle(fx, fy, color))
                
        for p in fireworks[:]:
            p.update()
            if p.life <= 0:
                fireworks.remove(p)

    # --- Render Pipeline ---
    game_surf.fill(DARK_BG)

    # Render Grid Backdrop
    for x in range(0, WIDTH, 40):
        pygame.draw.line(game_surf, GRID_COLOR, (x, 0), (x, HEIGHT))
    for y in range(0, HEIGHT, 40):
        pygame.draw.line(game_surf, GRID_COLOR, (0, y), (WIDTH, y))

    # Render Ambient Particles
    for ap in ambient_particles:
        ap.update()
        ap.draw(game_surf)

    if state in ["MENU", "PAUSED"]:
        for plat in menu_plats: 
            pygame.draw.rect(game_surf, GRAY, plat, border_radius=4)
            pygame.draw.rect(game_surf, WHITE, plat, 2, border_radius=4)
        pygame.draw.rect(game_surf, GREEN, easy_door, border_radius=6)
        pygame.draw.rect(game_surf, WHITE, easy_door, 3, border_radius=6)
        pygame.draw.rect(game_surf, ORANGE, hard_door, border_radius=6)
        pygame.draw.rect(game_surf, WHITE, hard_door, 3, border_radius=6)
        
        title = font_large.render("TRY NOT TO DIE 🎮", True, WHITE)
        easy_lbl = font_medium.render("EASY (5 Lives)", True, WHITE)
        hard_lbl = font_medium.render("HARD (1 Life)", True, WHITE)
        instr = font_small.render("Walk your square into a room to select difficulty", True, LIGHT_GRAY)
        
        # Display Stats on Menu
        best_total = save_data.get("best_total_time")
        best_str = format_time(best_total) if best_total else "N/A"
        stats_lbl = font_small.render(f"Best Total Time: {best_str}  |  Lifetime Deaths: {save_data.get('total_deaths', 0)}", True, GOLD)

        game_surf.blit(title, (WIDTH // 2 - title.get_width() // 2, 120))
        game_surf.blit(easy_lbl, (easy_door.centerx - easy_lbl.get_width() // 2, easy_door.top - 40))
        game_surf.blit(hard_lbl, (hard_door.centerx - hard_lbl.get_width() // 2, hard_door.top - 40))
        game_surf.blit(instr, (WIDTH // 2 - instr.get_width() // 2, 200))
        game_surf.blit(stats_lbl, (WIDTH // 2 - stats_lbl.get_width() // 2, 245))
        player.draw(game_surf)

    elif state == "PLAYING":
        for plat in lvl_plats: 
            plat_rect = plat.rect if hasattr(plat, 'rect') else plat
            if getattr(plat, 'is_ice', False):
                plat.draw(game_surf)
            else:
                pygame.draw.rect(game_surf, GRAY, plat_rect, border_radius=4)
                pygame.draw.line(game_surf, LIGHT_GRAY, plat_rect.topleft, plat_rect.topright, 2)
        for gz in lvl_grav: gz.draw(game_surf)
        for m in lvl_moving: m.draw(game_surf)
        for c in lvl_crumbling: c.draw(game_surf)
        for sp in lvl_springs: sp.draw(game_surf)
        for trap in lvl_traps: trap.draw(game_surf)
        for b in lvl_blocks: b.draw(game_surf)
        for drop in lvl_drops: drop.draw(game_surf)
        for spawner in lvl_spawners: spawner.draw(game_surf)
        if lvl_mimic: lvl_mimic.draw(game_surf)
        if lvl_goal: lvl_goal.draw(game_surf)
        for c in lvl_coins: c.draw(game_surf)
            
        for tp in trail_particles: tp.draw(game_surf)
        for dp in death_particles: dp.draw(game_surf)

        player.draw(game_surf)
        
        # Level Title Banner
        if banner_timer > 0:
            alpha = min(255, banner_timer * 4)
            banner_surf = font_medium.render(banner_text, True, GOLD)
            banner_surf.set_alpha(alpha)
            game_surf.blit(banner_surf, (WIDTH // 2 - banner_surf.get_width() // 2, 80))

        # Detailed HUD
        time_str = format_time(level_elapsed_time)
        hud_text = font_small.render(f"Level: {current_level}/8  |  Time: {time_str}  |  Lives: {lives}  |  Deaths: {total_deaths_session}  |  Coins: {save_data.get('total_coins', 0)}  |  [R] Restart", True, WHITE)
        game_surf.blit(hud_text, (20, 20))

    elif state == "PAUSED":
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        game_surf.blit(overlay, (0, 0))
        
        pause_title = font_large.render("GAME PAUSED", True, WHITE)
        r1 = font_medium.render("Press ESC / P to Resume", True, GREEN)
        r2 = font_medium.render("Press R to Restart Level", True, ORANGE)
        r3 = font_medium.render("Press M to Toggle Audio", True, CYAN)
        r4 = font_medium.render("Press W/Space to Return to Menu", True, LIGHT_GRAY)
        
        game_surf.blit(pause_title, (WIDTH // 2 - pause_title.get_width() // 2, 150))
        game_surf.blit(r1, (WIDTH // 2 - r1.get_width() // 2, 240))
        game_surf.blit(r2, (WIDTH // 2 - r2.get_width() // 2, 290))
        game_surf.blit(r3, (WIDTH // 2 - r3.get_width() // 2, 340))
        game_surf.blit(r4, (WIDTH // 2 - r4.get_width() // 2, 390))

    elif state == "GAME_OVER":
        msg = font_large.render("DIED COMPLETED.", True, RED)
        sub = font_medium.render("Press JUMP (W/Space) to return to menu", True, WHITE)
        game_surf.blit(msg, (WIDTH // 2 - msg.get_width() // 2, HEIGHT // 3))
        game_surf.blit(sub, (WIDTH // 2 - sub.get_width() // 2, HEIGHT // 2))

    elif state == "VICTORY":
        for p in fireworks: p.draw(game_surf)
            
        box_width, box_height = 540, 320
        box_rect = pygame.Rect(WIDTH//2 - box_width//2, HEIGHT//2 - box_height//2, box_width, box_height)
        pygame.draw.rect(game_surf, (25, 25, 45), box_rect, border_radius=12)
        pygame.draw.rect(game_surf, GOLD, box_rect, 4, border_radius=12)
        
        msg = font_large.render("VICTORY! YOU SURVIVED!", True, GREEN)
        total_time_str = format_time(total_run_time)
        stats1 = font_medium.render(f"Total Run Time: {total_time_str}", True, WHITE)
        stats2 = font_medium.render(f"Total Deaths: {total_deaths_session}", True, ORANGE)
        sub = font_small.render("Press JUMP (W/Space) to play again", True, LIGHT_GRAY)
        
        game_surf.blit(msg, (WIDTH // 2 - msg.get_width() // 2, box_rect.top + 30))
        game_surf.blit(stats1, (WIDTH // 2 - stats1.get_width() // 2, box_rect.top + 100))
        game_surf.blit(stats2, (WIDTH // 2 - stats2.get_width() // 2, box_rect.top + 150))
        game_surf.blit(sub, (WIDTH // 2 - sub.get_width() // 2, box_rect.bottom - 40))

    if state == "PLAYING" and transition_state:
        alpha = int(255 * (1.0 - (transition_timer / 40.0))) if transition_state == "FADE_OUT" else int(255 * (transition_timer / 40.0))
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, alpha))
        game_surf.blit(overlay, (0, 0))

    # Apply Screen Shake
    if screen_shake > 0:
        shake_x = random.randint(-5, 5)
        shake_y = random.randint(-5, 5)
        screen_shake -= 1
    else:
        shake_x = 0
        shake_y = 0

    screen.fill(BLACK)
    screen.blit(game_surf, (shake_x, shake_y))
    pygame.display.flip()
    clock.tick(60)

pygame.quit()
sys.exit()
