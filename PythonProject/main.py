import pygame
from game_data import Player, Enemy, Weapon

pygame.init()

clock = pygame.time.Clock()

screen = pygame.display.set_mode((800, 450))
pygame.display.set_caption("My RPG")

running = True
screen_height = 450
screen_width = 800

normal_speed = 200
shift_speed = 400

Attack_cooldown = 0.65
Distance_to_attack = 100


sword = Weapon(name="sword",
               damage=10)

player = Player(hp=100,
                max_hp=100,
                width=50,
                height=80,
                x=100,
                y=370,
                direction="left",
                speed=normal_speed,
                state="idle",
                weapon=sword)

imp = Enemy(hp=50,
            max_hp=50,
            width=50,
            height=80,
            x=400,
            y=370,
            direction="right",
            speed=normal_speed,
            state="idle",
            damage=7,
            ai_state="idle",
            character_type="hell")

gravity = 1200
ground_y = screen_height - player.height



def check_distance(character_1, character_2):
    distance = abs((character_1.x + character_1.width / 2) - (character_2.x + character_2.width / 2))
    return distance

def calculate_damage(attacker, defender):
    if attacker.weapon:
        damage = attacker.weapon.damage
        if attacker.weapon.bonus_against:
            if attacker.weapon.bonus_against == defender.character_type:
                damage += attacker.weapon.bonus_damage
        return damage
    else:
        damage = attacker.damage
        return damage

def deal_damage(keys, defender, attacker, distance, damage):
    if keys[pygame.K_f] and defender.alive and attacker.alive:
        if attacker.attack_cooldown == 0 and distance <= Distance_to_attack:
            defender.take_damage(damage)
            attacker.attack_cooldown = Attack_cooldown

def parry(keys, character):
    if keys[pygame.K_e] and character["state"] == "parry_window":
        character["state"] = "stun"
        character["ai_state"] = "stun"
        character["stun_duration"] = 2
        character["super_attack_cooldown"] = 7

def hook_shot(player, enemy, dt):
    if keys[pygame.K_q] and enemy["alive"] and player["alive"]:
        if player["hook_shot_cooldown"] == 0:
            player["state"] = "hooking"
            player["hook_shot_cooldown"] = 5

def hooking(player, enemy, dt):
    distance = (player["x"] + player["width"] / 2) - (enemy["x"] + enemy["width"] / 2)
    print(distance)
    if player["state"] == "hooking" and enemy["alive"] and player["alive"]:
        speed = shift_speed * dt * 1.5
        if distance > 0:
            if distance > 70:
                player["x"] -= speed
                player["direction"] = "left"    # 200 -120
                distance -= speed
                if speed > distance:
                    speed -= speed - distance
                if distance <= 70:
                    player["state"] = "idle"
            else:
                player["state"] = "idle"
        elif distance < 0:
            if distance < -70:
                player["x"] += speed
                player["direction"] = "right"
                distance += speed
                if -speed < distance:
                    speed += speed + distance
                if distance >= -70:
                    player["state"] = "idle"
            else:
                player["state"] = "idle"
        else:
            player["state"] = "idle"

while running:
    dt = clock.tick(60) / 1000

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    keys = pygame.key.get_pressed()

    screen.fill((30, 30, 30))

    damage = calculate_damage(player, imp)
    distance = check_distance(player, imp)

    player.draw_character(screen, screen_height, pygame)
    player.movement(keys, pygame, dt, shift_speed, normal_speed, screen_width)
    player.gravitation(gravity, dt, ground_y)
    player.draw_hp(screen, pygame)
    player.update_cooldowns(dt)

    deal_damage(keys, imp, player, distance, damage)

    imp.draw_character(screen, screen_height, pygame)
    imp.draw_hp(screen, pygame)

    pygame.display.update()

pygame.quit()