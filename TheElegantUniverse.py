'''
Name:Luca Meredith-Jones
Date: Tuesday, November 3rd, 2026
SUPA COOL SPACE GAME: The Elegant Universe
'''

#Import library
import pygame
import random
import math
import pdb
#Screens
LOADING = "loading"
ROOM1 = "room1"
ROOM2 = "room2"
ROOM3 = "room3"
GAME_OVER = "game_over"
LEVEL_COMPLETE = "level_complete"
INSTRUCTIONS = "instructions"
CUSTOMIZATION = "customization"
current_screen = INSTRUCTIONS
WIN = "win"
#Define colours
black = (0,0,0)
white = (255,255,255)
green = (0,255,0)
red = (255,0,0)
yellow = (255,255,0)
gray = (150,150,150)
ship_colour = (120,180,255)
laser_colour = (255,70, 90)
game_difficulty = 2

#Initialize Pygame
pygame.init()

#Set the width and height of the screen
size = (800,500)
screen = pygame.display.set_mode(size)

#Start Button
start_button = pygame.Rect(300,400,200,80)
font = pygame.font.SysFont(None,48)
title_font = pygame.font.SysFont(None, 56)
instructions_button = pygame.Rect(600,380,150,60)
#Loop until the user clicks the close button
done = False

#Manage how fast the screen updates
clock = pygame.time.Clock()
def point_line_distance(point, start, end):
    line = end - start
    length = line.length()
    if length == 0:
        return (point - start).length()

    t = max(0, min(1, (point - start).dot(line) / (length * length)))
    projection = start + t * line
    return (point - projection).length()

def draw_sun(surface, pos, base_radius):
    x, y = pos
    layers = 35
    for i in range(layers):
        r = base_radius - i * (base_radius // layers)

        #Yellow → orange → white core
        color = (
            255,
            180 + i * 2,
            60 + i * 3
        )

        pygame.draw.circle(surface, color, (x, y), r)
def draw_gradient_planet(surface, pos, radius, base_color):
    x, y = int(pos.x), int(pos.y)
    layers = max(radius, 20)  
    for i in range(layers):
        r = int(radius * (1 - i / layers)) 
        if r <= 0:
            continue
        #brighten toward the center
        factor = 0.6 + 0.4 * (i / layers) 
        color = (
            min(255, int(base_color[0] * factor)),
            min(255, int(base_color[1] * factor)),
            min(255, int(base_color[2] * factor))
        )
        pygame.draw.circle(surface, color, (x, y), r)
class Planet:
    def __init__(self, pos, velocity, radius, color, mass=1):
        self.pos = pygame.Vector2(pos)
        self.vel = pygame.Vector2(velocity)
        self.radius = radius
        self.color = color
        self.mass = mass

    def update(self, sun_pos, sun_mass):
        direction = sun_pos - self.pos
        distance = direction.length()

        if distance == 0:
            return
        

        #Normalize direction
        distance = max(distance,20)
        direction = direction.normalize()

        #Gravitational force
        G = 0.6
        force = G * sun_mass * self.mass / (distance ** 2)

        #Apply acceleration
        self.vel += direction * force
        self.pos += self.vel
    

        

    def draw(self, surface):
       draw_gradient_planet(surface, self.pos, self.radius, self.color)
class Spaceship:
    def __init__(self, pos):
        self.pos = pygame.Vector2(pos)
        self.vel = pygame.Vector2(0, 0)
        self.angle = 0
        self.gravity_strength = 0.04

        self.thrust_power = 0.2     
        self.drag = 0.99            
        self.turn_speed = 3
        self.cooldown = 0

    def update(self, keys, sun_pos, bullets, apply_gravity = True):
        if apply_gravity and sun_pos is not None:
            direction = sun_pos - self.pos
            distance = direction.length()
        
            if distance > 0:
                direction = direction.normalize()
            
                gravity = self.gravity_strength * (200/max(distance,80))
                self.vel += direction * gravity
        #Rotation
        if keys[pygame.K_a]:
            self.angle += self.turn_speed
        if keys[pygame.K_d]:
            self.angle -= self.turn_speed

        #Thrust
        if keys[pygame.K_w]:
            direction = pygame.Vector2(1, 0).rotate(-self.angle)
            self.vel += direction * self.thrust_power

        #Apply drag
        self.vel *= self.drag

        #Move
        self.pos += self.vel

        #Screen wrap
        if self.pos.x > 800: self.pos.x = 0
        if self.pos.x < 0: self.pos.x = 800
        if self.pos.y > 500: self.pos.y = 0
        if self.pos.y < 0: self.pos.y = 500
        if self.cooldown > 0:
            self.cooldown -= 1
        if keys[pygame.K_SPACE] and self.cooldown == 0:
            direction = pygame.Vector2(1,0).rotate(-self.angle)
            bullet_speed = 8
            
            bullet_vel = direction * bullet_speed + self.vel
            bullets.append(Bullet(self.pos + direction * 15, bullet_vel))
            
            self.cooldown = 15
    def draw(self, surface):
        #Triangle ship
        points = [
            pygame.Vector2(15, 0),
            pygame.Vector2(-10, 8),
            pygame.Vector2(-10, -8)
        ]

        rotated = [p.rotate(-self.angle) + self.pos for p in points]
        pygame.draw.polygon(surface, ship_colour, rotated)
class Bullet:
    def __init__(self, pos, velocity):
        self.pos = pygame.Vector2(pos)
        self.vel = pygame.Vector2(velocity)
        self.radius = 4

    def update(self):
        self.pos += self.vel

    def draw(self, surface):
        pygame.draw.circle(surface, laser_colour, self.pos, self.radius)

    def off_screen(self):
        return (
            self.pos.x < 0 or self.pos.x > 800 or
            self.pos.y < 0 or self.pos.y > 500
        )

#Asteroids for ROOM1
def get_asteroid_settings():
    if game_difficulty ==1:
        return 3, (1,1.5)
    elif game_difficulty == 2:
        return 5, (1,2)
    else:
        return 8, (2,3)
asteroids = []
def spawn_asteroids(count, speed_range=(1, 2)):
    asteroids.clear()
    for _ in range(count):
        asteroids.append({
            "pos": pygame.Vector2(random.randint(0, 800), random.randint(0, 500)),
            "size": random.randint(20, 40),
            "vel": pygame.Vector2(
                random.uniform(-speed_range[1], speed_range[1]),
                random.uniform(-speed_range[1], speed_range[1])
            )
        })


def spawn_alien():
    global alien, alien_bullets
    alien = {
        "pos": pygame.Vector2(400, 80),
        "vel": {1:2,2:3,3:5}[game_difficulty],
        "cooldown": {1:90, 2:60, 3:30}[game_difficulty],
        "alive": True
    }
    alien_bullets.clear()

#Global Variables

room1_score = 0
lives = 3
game_over_alpha = 0
game_over_active = False
red_flash_alpha = 0
room1_level = 1
alien = None
alien_bullets = []
level_complete_score = 0
continue_button = pygame.Rect(250,300,180,60)
back_button = pygame.Rect(430,300,120,60)
laser_timer = 0
LASER_TIME_LIMIT = 10 * 60
lasers = []
room3_phase = "fight"
boss_pos = pygame.Vector2(400,200)
boss_hp = 300
boss_max_hp = 300
boss_bullets = []


bomb_available = True
bomb_damage = 120
laser_damage = 5

escape_meter = 0
escape_goal = 100
pull_strength = 0.6
boss_vel = pygame.Vector2(3,2)

ship_shield = 100
ship_shield_max = 100
shield_radius = 20

sun_pos = pygame.Vector2(screen.get_rect().center)
sun_mass = 2000
ship = Spaceship((400,250))
bullets = []
planets = [
    Planet(
        pos=(sun_pos.x + 150, sun_pos.y),
        velocity=(0, -3.2),   # sideways
        radius=25,
        color=(100, 150, 255),
        mass=1
    ),
    Planet(
        pos=(sun_pos.x + 250, sun_pos.y),
        velocity=(0, -2.2),
        radius=35,
        color=(200, 100, 100),
        mass=2
    ),
    Planet(
        pos=(sun_pos.x - 250, sun_pos.y),
        velocity=(0, -3.4),
        radius=40,
        color=(255,0,0),
        mass = 2
    )
]

starlist = []
for i in range(50):
    x = random.randrange(0,800)
    y = random.randrange(0,500)
    starlist.append([x,y])
image = pygame.image.load("space.png")
image2 = pygame.transform.scale(image,(800,500))
def spawn_lasers(count):
    lasers.clear()
    for _ in range(count):
        lasers.append({
            "pos": pygame.Vector2(
                random.randint(0, 800),
                random.randint(0, 500)
            ),
            "vel": pygame.Vector2(
                random.choice([-4, -3, 3, 4]),
                random.choice([-4, -3, 3, 4])
            ) * {1:0.7, 2:1.0, 3:1.4}[game_difficulty],
            "length": 60
        })
def win_screen():
    screen.fill((0, 0, 20))

    title = title_font.render("CONGRATULATIONS!", True, green)
    screen.blit(title, title.get_rect(center=(400, 150)))

    msg = font.render("You escaped the Black Hole", True, white)
    screen.blit(msg, msg.get_rect(center=(400, 220)))

    thanks = font.render("Thanks for playing!", True, white)
    screen.blit(thanks, thanks.get_rect(center=(400, 270)))

    restart = font.render("Click to Restart", True, yellow)
    screen.blit(restart, restart.get_rect(center=(400, 340)))

def instruction_screen():
    screen.fill((5, 5, 30))

    title = title_font.render("Welcome to The Elegant Universe", True, white)
    screen.blit(title, title.get_rect(center=(400, 80)))

    controls = [
        "W - Thrust",
        "A / D - Rotate",
        "SPACE - Shoot",
        "B - Bomb (Boss Fight)",
        "",
        "Survive all three rooms",
        "Defeat the Black Hole",
        "Escape to win!"
    ]

    for i, text in enumerate(controls):
        line = font.render(text, True, white)
        screen.blit(line, (220, 150 + i * 35))

    pygame.draw.rect(screen, green, instructions_button)
    pygame.draw.rect(screen, white, instructions_button, 3)

    btn_text = font.render("START", True, black)
    screen.blit(btn_text, btn_text.get_rect(center=instructions_button.center))

def level_complete_screen():
    global continue_button, back_button
    screen.fill((0, 0, 30))  

    # Title
    title = title_font.render("Congratulations!", True, white)
    screen.blit(title, title.get_rect(center=(400, 100)))

    # Score display
    score_text = font.render(f"Your Score: {level_complete_score}", True, white)
    screen.blit(score_text, score_text.get_rect(center=(400, 200)))

    # Draw buttons
    pygame.draw.rect(screen, green, continue_button)
    pygame.draw.rect(screen, white, continue_button, 3)

    pygame.draw.rect(screen, red, back_button)
    pygame.draw.rect(screen, white, back_button, 3)

    # Button text
    cont_text = font.render("Continue", True, black)
    back_text = font.render("Back", True, black)

    screen.blit(cont_text, cont_text.get_rect(center=continue_button.center))
    screen.blit(back_text, back_text.get_rect(center=back_button.center))
def draw_slider(x,y,width,value,max_value, colour):

    pygame.draw.rect(screen,(70,70,90), (x,y,width,8), border_radius = 4)

    knob_x = x + int((value / max_value) * width)

    pygame.draw.rect(screen, colour, (x,y,knob_x - x, 8), border_radius=4)

    pygame.draw.circle(screen, white, (knob_x, y+4), 10)
def customization_screen():
    global ship_colour, laser_colour, game_difficulty

    mouse_x, mouse_y = pygame.mouse.get_pos()

    if pygame.mouse.get_pressed()[0]:
        for i in range(3):
            y = 160 + i * 50

            if pygame.Rect(60, y - 10, 270, 28).collidepoint(mouse_x, mouse_y):
                value = int((mouse_x - 70) / 250 * 255)
                value = max(0, min(255,value))

                colours = list(ship_colour)
                colours[i] = value
                ship_colour = tuple(colours)

            if pygame.Rect(470,y-10,270,28).collidepoint(mouse_x,mouse_y):
                value = int((mouse_x - 480) / 250*255)
                value = max(0, min(255, value))

                colours = list(laser_colour)
                colours[i] = value
                laser_colour = tuple(colours)
            if pygame.mouse.get_pressed()[0]:
                if pygame.Rect(240,370,320,28).collidepoint(mouse_x,mouse_y):
                    value = round((mouse_x - 250)/ 150) + 1
                    game_difficulty = max(1, min(3,value))

    screen.fill((10,15,30))

    title = font.render("SHIP CUSTOMIZATION", True, white)
    screen.blit(title, title.get_rect(center=(400,50)))

    pygame.draw.rect(screen,(40,120,200), (275,430,250,50), border_radius=10)

    start_text = font.render("START GAME", True, white)
    screen.blit(start_text, start_text.get_rect(center=(400,455)))

    ship_label = font.render("Ship Colour", True, white)
    screen.blit(ship_label, (70,100))

    draw_slider(70, 160, 250, ship_colour[0], 255, (255,0,0))
    draw_slider(70, 210, 250, ship_colour[1], 255, (0,255,0))
    draw_slider(70, 260, 250, ship_colour[2], 255, (0,0,255))

    laser_label = font.render("Bullet Colour", True, white)
    screen.blit(laser_label, (480,100))
    
    draw_slider(480, 160, 250, laser_colour[0], 255, (255,0,0))
    draw_slider(480, 210, 250, laser_colour[1], 255, (0,255,0))
    draw_slider(480, 260, 250, laser_colour[2], 255, (0,0,255))

    pygame.draw.polygon(screen, ship_colour, [
        (230,310),
        (170,290),
        (170,330)
    ])

    pygame.draw.circle(screen, laser_colour,(605,310), 12)

    difficulty_label =  font.render("Difficulty", True, white)
    screen.blit(difficulty_label, difficulty_label.get_rect(center=(400,350)))

    draw_slider(250, 380, 300, game_difficulty - 1, 2, (255,180,50))

    small_font = pygame.font.SysFont(None, 24)

    screen.blit(small_font.render("Easy", True, white), (230,395))
    screen.blit(small_font.render("Normal", True, white), (370,395))
    screen.blit(small_font.render("Hard", True, white), (530,395))
def loading_screen():
    #Blit the background
    screen.blit(image2,(0,0))
    title = title_font.render("The Elegant Universe", True, white)
    title_rect = title.get_rect(center=(400, 40))
    screen.blit(title, title_rect)

    #Create the stars
    for i in range(len(starlist)):
        pygame.draw.circle(screen,white,starlist[i],random.randrange(2,5))
    #Boundary for Stars
    if starlist[i][1] > 500:
        y = random.randrange(-50,-10)
        starlist[i][1] = y
            
        x = random.randrange(0,800)
        starlist[i][0] = x
        
        
    #Drawing code here
    pulse = math.sin(pygame.time.get_ticks() * 0.002) * 3
    sun_radius = 60 + pulse
    
    draw_sun(screen, (800 // 2, 500 // 2), int(sun_radius))
    for planet in planets:
        planet.update(sun_pos, sun_mass)
        planet.draw(screen)
    #Start Button
    pygame.draw.rect(screen,white,start_button)
    pygame.draw.rect(screen,black,start_button, 3)
        
    text = font.render("START", True, black)
    screen.blit(text,(start_button.x + 50, start_button.y + 22))
    
    #Spaceship
    keys = pygame.key.get_pressed()
    ship.update(keys, sun_pos, bullets)
    ship.draw(screen)
    #Bullets
    for bullet in bullets[:]:
        bullet.update()
        bullet.draw(screen)
        if bullet.off_screen():
            bullets.remove(bullet)

def room1_screen():
    global room1_score,lives, room1_level, current_screen, alien, alien_bullets,level_complete_score, current_screen
    screen.fill((0, 0, 20))  
    #Draw stars
    for star in starlist:
        pygame.draw.circle(screen, white, star, random.randint(2,5))

    #Update and draw asteroids
    for asteroid in asteroids[:]:
        asteroid["pos"] += asteroid["vel"]

        #Screen wrap
        if asteroid["pos"].x > 800: asteroid["pos"].x = 0
        if asteroid["pos"].x < 0: asteroid["pos"].x = 800
        if asteroid["pos"].y > 500: asteroid["pos"].y = 0
        if asteroid["pos"].y < 0: asteroid["pos"].y = 500

        #Check collisions with bullets
        destroyed = False

        for bullet in bullets[:]:
            distance = (asteroid["pos"] - bullet.pos).length()

            if distance < asteroid["size"] + bullet.radius:
                asteroids.remove(asteroid)
                bullets.remove(bullet)
                room1_score += 100
                destroyed = True
                break
        if destroyed:
            continue 
        #Check collision with ship
        distance_to_ship = (asteroid["pos"] - ship.pos).length()
        if distance_to_ship < asteroid["size"] + 12:  
            lives -= 1

            #Respawn ship in center
            ship.pos = pygame.Vector2(400, 250)
            ship.vel = pygame.Vector2(0, 0)

            #Remove asteroid so you don't instantly die again
            asteroids.remove(asteroid)

            if lives <= 0:
                global current_screen, game_over_active, game_over_alpha
                game_over_active = True
                game_over_alpha = 0
                current_screen = GAME_OVER
                
            break

        #Draw asteroid
        pygame.draw.circle(screen, gray, (int(asteroid["pos"].x), int(asteroid["pos"].y)), asteroid["size"])
        pygame.draw.circle(screen, white, (int(asteroid["pos"].x), int(asteroid["pos"].y)), asteroid["size"], 2)

    #Update & draw spaceship
    keys = pygame.key.get_pressed()
    ship.update(keys, None, bullets, apply_gravity=False)
    ship.draw(screen)

    #Update bullets
    for bullet in bullets[:]:
        bullet.update()
        bullet.draw(screen)
        if bullet.off_screen():
            bullets.remove(bullet)
    #ALIEN LEVEL
    if room1_level == 3 and alien and alien["alive"]:

        #Move alien
        alien["pos"].x += alien["vel"]
        if alien["pos"].x < 40 or alien["pos"].x > 760:
            alien["vel"] *= -1

        #Shoot
        if alien["cooldown"] <= 0:
            alien_bullets.append(
                Bullet(alien["pos"] + pygame.Vector2(0, 20), pygame.Vector2(0, 6))
            )
            alien["cooldown"] = {1:90, 2:60, 3:30}[game_difficulty]
        else:
            alien["cooldown"] -= 1

        #Draw alien
        pygame.draw.rect(
            screen,
            green,
            (alien["pos"].x - 20, alien["pos"].y - 10, 40, 20)
        )
        pygame.draw.rect(screen,(100,255,255),(alien["pos"].x - 10, alien["pos"].y - 15,20,8))
        #Alien bullets
        for bullet in alien_bullets[:]:
            bullet.update()
            bullet.draw(screen)

            #Hit ship
            if (bullet.pos - ship.pos).length() < 14:
                lives -= 1
                alien_bullets.remove(bullet)

                ship.pos = pygame.Vector2(400, 250)
                ship.vel = pygame.Vector2(0, 0)

                if lives <= 0:
                    current_screen = GAME_OVER
                break

            if bullet.off_screen():
                alien_bullets.remove(bullet)

        #Ship hits alien
        for bullet in bullets[:]:
            if abs(bullet.pos.x - alien["pos"].x) < 20 and abs(bullet.pos.y - alien["pos"].y) < 10:
                alien["alive"] = False
                bullets.remove(bullet)
                alien_bullets.clear()
                bullets.clear()
                level_complete_score = room1_score
                #ROOM 1 COMPLETE
                current_screen = LEVEL_COMPLETE
                return

    #Draw score
    score_text = font.render(f"Score: {room1_score}", True, white)
    screen.blit(score_text, (10, 10))
    lives_text = font.render(f"Lives: {lives}", True, white)
    screen.blit(lives_text, (10, 50))
    if lives == 1:
        pulse = (math.sin(pygame.time.get_ticks() * 0.01) + 1)/2
        red_flash_alpha = int(120*pulse)
        
        red_overlay = pygame.Surface((800,500))
        red_overlay.fill((255,0,0))
        red_overlay.set_alpha(red_flash_alpha)
        screen.blit(red_overlay,(0,0))
    if len(asteroids) == 0:
        
        if room1_level == 1:
            room1_level = 2
            if game_difficulty == 1:
                spawn_asteroids(6,(1,2))
            elif game_difficulty == 2:
                spawn_asteroids(9,(2,3))
            else:
                spawn_asteroids(12,(3,4))
        
        elif room1_level == 2:
            room1_level = 3
            spawn_alien()
def room2_screen():
    global laser_timer, current_screen, lives
    global room3_phase, boss_hp, bomb_available, escape_meter
    global boss_pos, boss_vel, ship_shield, pull_strength

    screen.fill((5, 5, 20))

    #Start timer
    laser_timer += 1
    #Draw score
    lives_text = font.render(f"Lives: {lives}", True, white)
    screen.blit(lives_text,(10,50))
    #Draw timer
    seconds_left = max(0, (LASER_TIME_LIMIT - laser_timer) // 60)
    timer_text = font.render(f"Time Left: {seconds_left}", True, white)
    screen.blit(timer_text, (10, 10))

    #Move ship
    keys = pygame.key.get_pressed()
    ship.update(keys, None, bullets, apply_gravity=False)
    ship.draw(screen)

    #Lasers
    for laser in lasers:
        laser["pos"] += laser["vel"]

        #Bounce off walls
        if laser["pos"].x < 0 or laser["pos"].x > 800:
            laser["vel"].x *= -1
        if laser["pos"].y < 0 or laser["pos"].y > 500:
            laser["vel"].y *= -1

        start = laser["pos"]
        end = laser["pos"] + laser["vel"].normalize() * laser["length"]

        pygame.draw.line(screen, red, start, end, 4)

        #Collision check
        distance = point_line_distance(ship.pos, start, end)
        if distance < 12:
            lives -= 1
            ship.pos = pygame.Vector2(400, 250)
            ship.vel = pygame.Vector2(0, 0)

            if lives <= 0:
                current_screen = GAME_OVER
            else:
                laser_timer = 0
                spawn_lasers({1:3, 2:5, 3:8}[game_difficulty])
            return

    #WIN CONDITION
    if laser_timer >= LASER_TIME_LIMIT:
        laser_timer = 0
        room3_phase = "fight"
        boss_hp = boss_max_hp
        boss_pos = pygame.Vector2(400,200)
        boss_vel = pygame.Vector2(3,2)
        ship_shield = ship_shield_max
        bomb_available = True
        escape_meter = 0
        pull_strength = 0.6
        bullets.clear()
        ship.pos = pygame.Vector2(400,350)
        ship.vel = pygame.Vector2(0,0)
        current_screen = ROOM3
    if lives == 1:
        pulse = (math.sin(pygame.time.get_ticks() * 0.01) + 1)/2
        red_flash_alpha = int(120*pulse)
        
        red_overlay = pygame.Surface((800,500))
        red_overlay.fill((255,0,0))
        red_overlay.set_alpha(red_flash_alpha)
        screen.blit(red_overlay,(0,0))
def room3_screen():
    global boss_hp, bomb_available, room3_phase, boss_vel, boss_pos, pull_strength, boss_bullets
    global escape_meter, current_screen, lives, ship_shield, ship_shield_max, shield_radius
    global boss_last_shot
    boss_last_shot = 0
    screen.fill((5, 0, 20))

    keys = pygame.key.get_pressed()

    #Fight Phase
    if room3_phase == "fight":

        #Move & draw ship
        ship.update(keys, boss_pos, bullets)
        if ship_shield > 0:
            pygame.draw.circle(screen,(0,150,255), ship.pos, shield_radius, 2)
        ship.draw(screen)
        boss_pos += boss_vel
        if boss_pos.x < 60 or boss_pos.x > 740:
            boss_vel.x *= -1
        if boss_pos.y < 60 or boss_pos.y > 300:
            boss_vel.y *= -1
        glow_intensity = 120 + 80*math.sin(pygame.time.get_ticks() * 0.01)
        pygame.draw.circle(screen, (glow_intensity, 0, 200), boss_pos, 50)
        
        pygame.draw.circle(screen, black, boss_pos, 32)
        
        pygame.draw.circle(screen, red, boss_pos + pygame.Vector2(-10,-8),4)
        pygame.draw.circle(screen, red, boss_pos + pygame.Vector2(10,-8),4)
        
        if pygame.time.get_ticks() % {1:200, 2:120, 3:80}[game_difficulty] == 0:
            for angle in range(0,360,60):
                rad = math.radians(angle)
                bullet_vel = pygame.Vector2(math.cos(rad), math.sin(rad)) * 5
                boss_bullets.append({"pos": boss_pos.copy(), "vel": bullet_vel})
        
        for r in range(55,40,-3):
            pygame.draw.circle(screen, (100, 0, 140), boss_pos, r)
        
        pygame.draw.circle(screen, black, boss_pos, 32)
        
        pygame.draw.circle(screen,red,boss_pos + pygame.Vector2(-10,-8), 4)
        pygame.draw.circle(screen,red,boss_pos + pygame.Vector2(10,-8), 4)
        
        for b in boss_bullets[:]:
            b["pos"] += b["vel"]
            pygame.draw.circle(screen, yellow, b["pos"], 6)

            #Collision with ship
            if (b["pos"] - ship.pos).length() < 12:
                if ship_shield > 0:
                    ship_shield -= 15
                else:
                    lives -= 1
                ship.pos = pygame.Vector2(400, 250)
                ship.vel = pygame.Vector2(0, 0)
                boss_bullets.remove(b)
                if lives <= 0:
                    current_screen = GAME_OVER
            #Remove off-screen bullets
            elif b["pos"].x < 0 or b["pos"].x > 800 or b["pos"].y < 0 or b["pos"].y > 500:
                boss_bullets.remove(b)


        #Boss HP bar
        bar_width = 240
        hp_ratio = max(0, boss_hp / boss_max_hp)
        pygame.draw.rect(screen, red, (280, 20, bar_width, 14))
        pygame.draw.rect(screen, green, (280, 20, bar_width * hp_ratio, 14))
        #Shield Bar
        pygame.draw.rect(screen,gray,(10,50,104,14))
        shield_ratio = max(0, ship_shield/ship_shield_max)
        pygame.draw.rect(screen,(0,150,255),(10,50,100*shield_ratio, 14))
        shield_text = font.render("Shield", True, white)
        screen.blit(shield_text,(10,30))
        #Bomb hint
        if bomb_available:
            bomb_text = font.render("Press B to use BOMB", True, yellow)
            screen.blit(bomb_text, (260, 45))

        #Bomb activation
        if keys[pygame.K_b] and bomb_available:
            boss_hp -= bomb_damage
            bomb_available = False

        #Bullets
        for bullet in bullets[:]:
            bullet.update()
            bullet.draw(screen)

            if (bullet.pos - boss_pos).length() < 45:
                boss_hp -= laser_damage
                bullets.remove(bullet)

            elif bullet.off_screen():
                bullets.remove(bullet)

        #Boss defeated/escape phase
        if boss_hp <= 0:
            room3_phase = "escape"
            escape_meter = 0
            bullets.clear()

    #Escape Phase
    elif room3_phase == "escape":
        pull_strength += 0.002
        #Pull ship toward black hole
        direction = boss_pos - ship.pos
        if direction.length() > 0:
            ship.pos += direction.normalize() * pull_strength

        ship.update(keys, None, bullets, apply_gravity=False)
        ship.draw(screen)

        #Spacebar mash
        if keys[pygame.K_SPACE]:
            escape_meter += 1

        #Escape bar
        pygame.draw.rect(screen, white, (200, 420, 400, 16))
        pygame.draw.rect(screen, green, (200, 420, 4 * escape_meter, 16))

        escape_text = font.render("ESCAPE! Mash SPACE!", True, white)
        screen.blit(escape_text, escape_text.get_rect(center=(400, 380)))

        #Win condition
        if escape_meter >= escape_goal:
            current_screen = WIN   

def hyperspace_transition(next_screen, duration=30):
    global current_screen
    shake_strength = 15  # pixels
    for i in range(duration):
        alpha = int(255 * (i / duration)) if i < duration // 2 else int(255 * (1 - (i - duration//2)/(duration//2)))
        flash = pygame.Surface((800, 500))
        flash.fill((255, 255, 255))
        flash.set_alpha(alpha)

        offset_x = random.randint(-shake_strength, shake_strength)
        offset_y = random.randint(-shake_strength, shake_strength)

        #Redraw current screen with offset
        temp_screen = pygame.Surface((800, 500))
        if current_screen == LOADING:
            loading_screen()
        elif current_screen == ROOM1:
            room1_screen()
        temp_screen.blit(screen, (offset_x, offset_y))
        screen.blit(temp_screen, (0, 0))

        #Overlay flash
        screen.blit(flash, (0, 0))

        pygame.display.flip()
        pygame.time.delay(15)  

    current_screen = next_screen  
def game_over_screen():
    global game_over_alpha

    #Dark overlay
    overlay = pygame.Surface((800, 500))
    overlay.fill((0, 0, 0))

    #Increase alpha for fade-in
    if game_over_alpha < 255:
        game_over_alpha += 2  # speed of fade

    overlay.set_alpha(game_over_alpha)
    screen.blit(overlay, (0, 0))

    #Text
    game_over_text = title_font.render("GAME OVER", True, red)
    score_text = font.render(f"Final Score: {room1_score}", True, white)
    restart_text = font.render("Click to Restart", True, white)

    screen.blit(game_over_text, game_over_text.get_rect(center=(400, 200)))
    screen.blit(score_text, score_text.get_rect(center=(400, 260)))
    screen.blit(restart_text, restart_text.get_rect(center=(400, 320)))

    
#Main Program Loop
while not done: 
    #Main event loop
    #If user clicks close, it will end the main loop
    for event in pygame.event.get(): 
        if event.type == pygame.QUIT: 
            done = True
        if event.type == pygame.MOUSEBUTTONDOWN:
            if current_screen == INSTRUCTIONS:
                if instructions_button.collidepoint(event.pos):
                    current_screen = LOADING
            
            elif current_screen == LOADING:
                if start_button.collidepoint(event.pos):
                    lives = 3
                    room1_score = 0
                    room1_level = 1
                    spawn_asteroids(5,(1,2))
                    current_screen = CUSTOMIZATION
                    alien = None
                    alien_bullets.clear()
            elif current_screen == CUSTOMIZATION:
                if pygame.Rect(275,430,250,50).collidepoint(event.pos):
                    count, speed = get_asteroid_settings()
                    spawn_asteroids(count,speed)
                    hyperspace_transition(ROOM1)
        
            elif current_screen == GAME_OVER:
                lives = 3
                room1_score = 0
                asteroids.clear()
                count, speed = get_asteroid_settings()
                spawn_asteroids(count,speed)
                ship.pos = pygame.Vector2(400, 250)
                ship.vel = pygame.Vector2(0, 0)
                alien = None
                alien_bullets.clear()
                room1_level = 1
                current_screen = LOADING
            elif current_screen == LEVEL_COMPLETE:
                if continue_button.collidepoint(event.pos):
                    ship.pos = pygame.Vector2(400,250)
                    ship.vel = pygame.Vector2(0,0)
                    laser_timer = 0
                    spawn_lasers(5)
                    current_screen = ROOM2
                if back_button.collidepoint(event.pos):
                    current_screen = LOADING
            elif current_screen == WIN:
                lives = 3
                room1_score = 0
                room1_level = 1
                ship.pos = pygame.Vector2(400,250)
                ship.vel = pygame.Vector2(0,0)
                current_screen = INSTRUCTIONS
    if current_screen == INSTRUCTIONS:
        instruction_screen()
    elif current_screen == LOADING:
        loading_screen()
    elif current_screen == CUSTOMIZATION:
        customization_screen()
    elif current_screen == ROOM1:
        room1_screen()
    elif current_screen == GAME_OVER:
        game_over_screen()
    elif current_screen == LEVEL_COMPLETE:
        level_complete_screen()
    elif current_screen == ROOM2:
        room2_screen()
    elif current_screen == ROOM3:
        room3_screen()
    elif current_screen == WIN:
        win_screen()
    #Update the screen
    pygame.display.flip()
    
    #Set number of frames per second
    clock.tick(60)



#Close the window and quit
pygame.quit()