import pygame
import random
pygame.mixer.init()

shoot_sound = pygame.mixer.Sound("laser.mp3")
shoot_sound.set_volume(0.2)

explosion_sound = pygame.mixer.Sound("boom.mp3")
explosion_sound.set_volume(0.3)

# --- Constante
SCREEN_WIDTH = 600
SCREEN_HEIGHT = 750
FPS = 60
# Culori (R, G, B)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GREEN = (0, 255, 0)
RED = (255, 0, 0)
YELLOW = (255, 255, 0)

powerups = pygame.sprite.Group()
bolts = pygame.sprite.Group()

enemy_images = []
try:
    img1 = pygame.image.load("ship1.png")
    img2 = pygame.image.load("ship2.png")
    img3 = pygame.image.load("ship3.png")
    enemy_images = [img1, img2, img3]
except:
    print("Nu am găsit imaginile inamicilor. Folosesc pătrate colorate.")

boss_images = []
try:
    b_img1 = pygame.image.load("spaceShip1.png")
    b_img2 = pygame.image.load("spaceShip2.png")
    b_img3 = pygame.image.load("spaceShip3.png")
    boss_images = [b_img1, b_img2, b_img3]
except:
    print("Nu am găsit imaginile inamicilor. Folosesc pătrate colorate.")

# --- Clasele Jocului ---

class Player(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.image = pygame.image.load("warrior1.png").convert_alpha()
        self.image = pygame.transform.scale(self.image, (80,60))
        self.rect = self.image.get_rect()
        
        # Poziția initiala (jos, centrat)
        self.rect.centerx = SCREEN_WIDTH // 2
        self.rect.bottom = SCREEN_HEIGHT - 50
        self.speed = 5
        self.max_hp = 5
        self.hp = 5
        self.power_time = 0

    def update(self):
        # Miscari tastatura
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT] and self.rect.left > 0:
            self.rect.x -= self.speed
        if keys[pygame.K_RIGHT] and self.rect.right < SCREEN_WIDTH:
            self.rect.x += self.speed
        if self.power_time > 0:
            now = pygame.time.get_ticks()
            if now > self.power_time:
                self.power_time = 0

    def shoot(self):
        if self.power_time > 0:
            bullet1 = Bullet(self.rect.left, self.rect.top)
            bullet2 = Bullet(self.rect.right, self.rect.top)
            return [bullet1, bullet2]
        # Return glont la pozitia curenta a navei
        return [Bullet(self.rect.centerx, self.rect.top)]

class Enemy(pygame.sprite.Sprite):
    def __init__(self, difficulty_hp):
        super().__init__()
        if len(enemy_images) > 0:
            self.image = random.choice(enemy_images).convert_alpha()
            self.image = pygame.transform.scale(self.image, (50, 40))
        else:
            self.image = pygame.Surface((40, 30))
            self.image.fill(RED)
            
        self.rect = self.image.get_rect()
        self.rect.x = random.randrange(0, SCREEN_WIDTH - self.rect.width)
        self.rect.y = random.randrange(-150, -50)
        self.speed_y = random.randrange(1, 3)
        
        # health
        self.max_hp = difficulty_hp
        self.current_hp = difficulty_hp

    def update(self):
        self.rect.y += self.speed_y
        if self.rect.top > SCREEN_HEIGHT + 10:
            self.kill() # daca iese din ecran, dispare

    # Desenare bara de viata
    def draw_health_bar(self, surface):
        # verificarea vietii de la 0.0 la 1.0
        ratio = self.current_hp / self.max_hp
        
        # Bara rosie
        pygame.draw.rect(surface, RED, (self.rect.x, self.rect.y - 10, self.rect.width, 5))
        # Bara verde, lung * ratio
        pygame.draw.rect(surface, GREEN, (self.rect.x, self.rect.y - 10, self.rect.width * ratio, 5))

class Boss(pygame.sprite.Sprite):
    def __init__(self, level):
        super().__init__()
        if len(boss_images) > 0:
            self.image = random.choice(boss_images).convert_alpha()
            self.image = pygame.transform.scale(self.image, (200, 120))
        else:
            self.image = pygame.Surface((40, 30))
            self.image.fill(RED)

        self.rect = self.image.get_rect() #chenar invizibil de dimensiunea imaginii
        self.rect.centerx = SCREEN_WIDTH // 2
        self.rect.y = 90
        
        self.speed_x = 3
        
        # BOSS HP
        self.max_hp = 50 * level
        self.current_hp = self.max_hp

        # TIMER PENTRU BOMBE
        self.last_shot_time = pygame.time.get_ticks()
        self.shoot_delay = 1000 # Trage la fiecare 1000ms (1 sec)

    def update(self):
        # stanga-dreapta
        self.rect.x += self.speed_x
        if self.rect.right > SCREEN_WIDTH or self.rect.left < 0:
            self.speed_x *= -1 #se loveste de pereti si se intoarce
    
    def drop_bomb(self):
        now = pygame.time.get_ticks()
        # Verificam daca a trecut o sec de la cealalta bomba
        if now - self.last_shot_time > self.shoot_delay:
            self.last_shot_time = now
            # Return o bomba din mijlocul navei
            return Bomb(self.rect.centerx, self.rect.bottom)
        return None

    def draw_health_bar(self, surface):
        if self.current_hp > 0:
            bar_width = 400
            bar_height = 20
            # centrare bara
            x = (SCREEN_WIDTH - bar_width) // 2
            y = 80
            
            # procent
            ratio = self.current_hp / self.max_hp
            
            # 1. Culoarea Dinamica
            if ratio > 0.6:
                bar_color = GREEN
            elif ratio > 0.3:
                bar_color = YELLOW
            else:
                bar_color = RED
            
            # 2. Desen fundal cu gri
            pygame.draw.rect(surface, (60, 60, 60), (x, y, bar_width, bar_height))
            
            # 3. Desen bara de viata activa
            pygame.draw.rect(surface, bar_color, (x, y, bar_width * ratio, bar_height))
            
            # 4. Desen contur cu alb, latime de 2 pixeli
            pygame.draw.rect(surface, WHITE, (x, y, bar_width, bar_height), 2)
            
            # 5. Text
            label_font = pygame.font.SysFont('Arial', 14, True)
            
            label_text = f"MOTHER SHIP [ {int(self.current_hp)} / {self.max_hp} ]"
            text_img = label_font.render(label_text, True, WHITE)
            
            # Centrare text
            text_rect = text_img.get_rect(center=(SCREEN_WIDTH // 2, y - 10))
            surface.blit(text_img, text_rect)

class Bullet(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        try:
            self.image = pygame.image.load("laser.png").convert_alpha()
        except FileNotFoundError:
            print("EROARE: Nu am găsit 'laser.png'. Asigură-te că e în folderul corect!")
            self.image = pygame.Surface((10, 30))
            self.image.fill(RED)

        self.image = pygame.transform.scale(self.image, (40, 45))
        self.rect = self.image.get_rect()
        self.rect.centerx = x
        self.rect.bottom = y
        self.speed = -10 # negativ pt a merge in sus

    def update(self):
        self.rect.y += self.speed
        # stergerea glontului daca iese din ecran
        if self.rect.bottom < 0:
            self.kill()

class Explosion(pygame.sprite.Sprite):
    def __init__(self, center_coords):
        super().__init__()
        # 1. Suprafata transparenta pe care desenam explozia
        self.image = pygame.Surface((100, 100), pygame.SRCALPHA)
        self.rect = self.image.get_rect()
        self.rect.center = center_coords
        
        # 2. Generare cercuri/particule
        self.particles = []
        # Facem 20 de bucăți
        for i in range(20):
            # [pos_x, pos_y, velocity_x, velocity_y, radius, color]
            vx = random.randrange(-6, 6) # Viteza random X
            vy = random.randrange(-6, 6) # Viteza random Y
            radius = random.randrange(4, 9) # Marime random
            
            # se incepe din mijlocul pătratului (50, 50)
            self.particles.append([50, 50, vx, vy, radius])

    def update(self):
        # Curățăm imaginea veche (o facem transparentă din nou)
        self.image.fill((0, 0, 0, 0))
        
        particles_alive = False
        
        for p in self.particles:
            # p[0] = x, p[1] = y, p[2] = vx, p[3] = vy, p[4] = radius
            
            # A. Miscare particula
            p[0] += p[2]
            p[1] += p[3]
            
            # B. micsorare in timp pt a disparea
            p[4] -= 0.2
            
            # C. daca e vizibil, o desenam
            if p[4] > 0:
                particles_alive = True
                # cularea galben daca e mare, rosu daca e mica
                color = YELLOW if p[4] > 3 else RED
                
                # desenarea cercului pe suprafata
                pygame.draw.circle(self.image, color, (int(p[0]), int(p[1])), int(p[4]))
        
        # daca toate particulele au disparut, stergem explozia
        if not particles_alive:
            self.kill()

class Bomb(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        # Desenăm o bombă rotundă (plasmă)
        self.image = pygame.Surface((20, 20), pygame.SRCALPHA)
        
        # Un cerc roșu în mijloc
        pygame.draw.circle(self.image, RED, (10, 10), 10)
        # Un cerc mai mic alb în centru (pentru efect de strălucire)
        pygame.draw.circle(self.image, WHITE, (10, 10), 5)
        
        self.rect = self.image.get_rect()
        self.rect.centerx = x
        self.rect.top = y
        self.speed_y = 7 # Cade destul de repede!

    def update(self):
        self.rect.y += self.speed_y
        if self.rect.top > SCREEN_HEIGHT:
            self.kill()

class PowerUp(pygame.sprite.Sprite):
    def __init__(self, center_coords):
        super().__init__()

        try:
            self.image = pygame.image.load("shield.png").convert_alpha()
            
            self.image = pygame.transform.scale(self.image, (50, 50))
            
        except FileNotFoundError:
            # Fallback 
            print("Eroare: Nu am găsit shield.png")
            self.image = pygame.Surface((50, 60))
            self.image.fill((0, 255, 255))

        self.rect = self.image.get_rect()
        self.rect.center = center_coords
        self.speed_y = 3 # Viteza de cadere

    def update(self):
        self.rect.y += self.speed_y
        if self.rect.top > SCREEN_HEIGHT:
            self.kill()

class Bolt(pygame.sprite.Sprite):
    def __init__(self, center_coords):
        super().__init__()

        self.image = pygame.Surface((30, 30), pygame.SRCALPHA)

        pygame.draw.polygon(self.image, YELLOW, [(15, 0), (5, 15), (15, 15), (10, 30), (25, 10), (15, 10)])
        
        self.rect = self.image.get_rect()
        self.rect.center = center_coords
        self.speed_y = 4

    def update(self):
        self.rect.y += self.speed_y
        if self.rect.top > SCREEN_HEIGHT:
            self.kill()

# --- Setup --- 
pygame.init()
SCREEN_WIDTH = 600
SCREEN_HEIGHT = 750
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))

try:
    background_img = pygame.image.load("galaxy-planets.jpg").convert()
    background_img = pygame.transform.scale(background_img, (SCREEN_WIDTH, SCREEN_HEIGHT))
    
except FileNotFoundError:
    background_img = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
    background_img.fill(BLACK)

background_rect = background_img.get_rect()

background_rect.center = (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Space Invaders Lab Project")
clock = pygame.time.Clock()
font = pygame.font.SysFont('Arial', 25, True)

# --- Grupuri de Sprite-uri ---

all_sprites = pygame.sprite.Group()
enemies = pygame.sprite.Group()
bullets = pygame.sprite.Group()
bombs = pygame.sprite.Group()

player = Player()
all_sprites.add(player)

# --- Variabile pentru Nivel (WAVES) ---
level = 1
score = 0
kills = 0
target_kills = 0

def spawn_wave(lvl):
    global target_kills
    global kills

    if lvl % 5 == 0:
        boss = Boss(lvl)
        all_sprites.add(boss)
        enemies.add(boss)
        
        target_kills = 1 
        
    else:
        num_enemies = 7 + (lvl * 2)
        target_kills = int(num_enemies * 1.5)
        enemy_hp = 10 + (lvl * 5)
        
        for i in range(num_enemies):
            e = Enemy(enemy_hp)
            all_sprites.add(e)
            enemies.add(e)

# --- GAME STATES & FONTS ---
game_state = "MENU"  

# Fonturi
title_font = pygame.font.SysFont('Arial', 60, True)
menu_font = pygame.font.SysFont('Arial', 36)

def draw_text_centered(text, font, color, y_offset):
    # Funcție centrare text
    surface = font.render(text, True, color)
    rect = surface.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + y_offset))
    screen.blit(surface, rect)

def reset_game():
    global score, level, kills, game_state, target_kills
    
    #1. Resetare variabile
    score = 0
    level = 1
    kills = 0
    
    # 2. Curatenia totala
    all_sprites.empty()
    enemies.empty()
    bullets.empty()
    powerups.empty()
    bombs.empty()
    
    # 3. Re-adaugam jucator
    all_sprites.add(player)
    
    player.rect.centerx = SCREEN_WIDTH // 2
    player.rect.bottom = SCREEN_HEIGHT - 50
    player.hp = 5 
    
    # 4. Pornim valul nou
    spawn_wave(level)
    
    # 5. Schimbăm starea
    game_state = "PLAYING"

try:
    heart_img = pygame.image.load("inimaPlina.png").convert_alpha()
    heart_img = pygame.transform.scale(heart_img, (30, 30)) # O facem micuță
except FileNotFoundError:
    heart_img = pygame.Surface((30, 30))
    heart_img.fill(RED)


#
#
#
# --- BUCLA PRINCIPALA ---
running = True
while running:
    # 1. Gestionare Event-uri
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
            
        # INPUT PENTRU MENIURI
        if event.type == pygame.KEYDOWN:
            #Cazul 1: joc + esc => pauza
            if game_state == "PLAYING":
                if event.key == pygame.K_ESCAPE:
                    game_state = "PAUSED"
                elif event.key == pygame.K_SPACE:
                    pass 

            # Cazul 2: pauza + esc => play
            elif game_state == "PAUSED":
                if event.key == pygame.K_ESCAPE:
                    game_state = "PLAYING"
                # Iesim din joc cu Q
                elif event.key == pygame.K_q:
                    game_state = "MENU"
            if game_state == "MENU":
                if event.key == pygame.K_SPACE:
                    reset_game() # Pornim jocul
                    
            elif game_state == "GAME_OVER":
                if event.key == pygame.K_r:
                    reset_game() # Restart
                elif event.key == pygame.K_q:
                    running = False # Quit

            elif game_state == "PLAYING":
                if event.key == pygame.K_SPACE:
                    new_bullets = player.shoot()
                    for b in new_bullets:
                        all_sprites.add(b)
                        bullets.add(b)
                    shoot_sound.play()

    # 2. LOGICA & DESENAREA
    
    # Desen fundalul mereu
    screen.blit(background_img, background_rect) 

    # --- STAREA 1: MENIU ---
    if game_state == "MENU":
        draw_text_centered("SPACE INVADERS", title_font, GREEN, -50)
        draw_text_centered("Press SPACE to Start", menu_font, WHITE, 50)

    # --- STAREA 2: JOCUL (PLAYING) ---
    elif game_state == "PLAYING":
        all_sprites.update()
        
        for enemy in enemies:
            if isinstance(enemy, Boss):
                # incarca bomba
                bomb = enemy.drop_bomb()
                if bomb: # daca a returnat o bomba (a trecut timpul)
                    all_sprites.add(bomb)
                    bombs.add(bomb)

        # Coliziuni gloante vs inamici
        hits = pygame.sprite.groupcollide(enemies, bullets, False, True)
        
        for enemy in hits:
            enemy.current_hp -= 10
            if enemy.current_hp <= 0:
                
                # --- LOGICA SPECIALA PENTRU BOSS ---
                if isinstance(enemy, Boss):
                    explosion_sound.set_volume(2.0) 
                    explosion_sound.play()
                    
                    for _ in range(3):
                        offset_x = random.randrange(-50, 50)
                        offset_y = random.randrange(-50, 50)
                        expl = Explosion((enemy.rect.centerx + offset_x, enemy.rect.centery + offset_y))
                        all_sprites.add(expl)
                        
                    # Drop GARANTAT de viata la Boss
                    pow = PowerUp(enemy.rect.center)
                    all_sprites.add(pow)
                    powerups.add(pow)
                    
                else:
                    explosion_sound.set_volume(0.2) # Volum normal
                    explosion_sound.play()
                    expl = Explosion(enemy.rect.center)
                    all_sprites.add(expl)

                if random.random() < 0.13:
                    pow = PowerUp(enemy.rect.center)
                    all_sprites.add(pow)
                    powerups.add(pow)

                elif random.random() < 0.1:
                    bolt = Bolt(enemy.rect.center)
                    all_sprites.add(bolt)
                    powerups.add(bolt)

                enemy.kill()
                score += 50
                kills += 1

        # --- COLIZIUNE BOMBE vs PLAYER ---
        hits_bombs = pygame.sprite.spritecollide(player, bombs, True)
        for hit in hits_bombs:
            player.hp -= 1 # Bomba scade o inimă
            
            expl = Explosion(player.rect.center) # Explozie pe nava ta
            all_sprites.add(expl)
            
            
            if player.hp <= 0:
                player.hp = 0
                player.kill()
                game_state = "GAME_OVER"

        hits_bolt = pygame.sprite.spritecollide(player, bolts, True)
        for b in hits_bolt:
            # Activeaza puterea pentru 5 secunde (5000 ms)
            player.power_time = pygame.time.get_ticks() + 5000

        hits_powerup = pygame.sprite.spritecollide(player, powerups, True)
        for p in hits_powerup:
            player.hp += 1 
            if player.hp > 5:
                player.hp = 5
            
        if len(enemies) == 0:
            if kills >= target_kills:
                level += 1
                spawn_wave(level)
            else:
                spawn_wave(level)

        hits_player = pygame.sprite.spritecollide(player, enemies, True)
        
        for hit in hits_player:
            player.hp -= 1
            
            expl = Explosion(hit.rect.center)
            all_sprites.add(expl)

            if player.hp <= 0:
                player.hp = 0 
                player.kill() 
                game_state = "GAME_OVER" 

        # Desenare Joc
        all_sprites.draw(screen)

        start_x = 10
        start_y = SCREEN_HEIGHT - 40 
    
        # Desenam exact atatea inimi cat are player.hp
        for i in range(player.hp):
            #pozitia lui x: fiecare inima o declaram
            # cu 35 pixeli fata de cealalta
            x_pos = start_x + (i * 35)
            screen.blit(heart_img, (x_pos, start_y))
        
        # Desenare Health Bars
        for enemy in enemies:
            enemy.draw_health_bar(screen)


        # --- SETUP UI (Interfață) ---
        
        # Scor/Nivel
        hud_text = f"Level: {level} | Score: {score}"
        screen.blit(font.render(hud_text, True, WHITE), (10, 10))
        
        # Minim Target
        if kills >= target_kills:
            col = GREEN
            txt = f"Target: {kills}/{target_kills} (GO!)"
        else:
            col = RED
            txt = f"Target: {kills}/{target_kills}"
        screen.blit(font.render(txt, True, col), (10, 40))

    elif game_state == "PAUSED":
        screen.blit(background_img, background_rect)
        all_sprites.draw(screen)
        
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(128) # Transparenta (0-255)
        overlay.fill(BLACK)
        screen.blit(overlay, (0,0))
        
        draw_text_centered("PAUSED", title_font, YELLOW, -20)
        draw_text_centered("Press ESC to Resume", menu_font, WHITE, 40)
        draw_text_centered("Press Q for Menu", menu_font, WHITE, 80)

    # --- STAREA 3: GAME OVER ---
    elif game_state == "GAME_OVER":
        draw_text_centered("GAME OVER", title_font, RED, -50)
        draw_text_centered(f"Final Score: {score}", menu_font, WHITE, 10)
        draw_text_centered("Press 'R' to Restart or 'Q' to Quit", menu_font, YELLOW, 60)

    # Finalizare frame
    pygame.display.flip()
    clock.tick(FPS)

pygame.quit()