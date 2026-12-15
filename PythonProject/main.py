import platform

import pygame
from characters import Player, Enemy
from weapon import Weapon
from environment import Platform
pygame.init()

clock = pygame.time.Clock()

screen = pygame.display.set_mode((800, 450))
pygame.display.set_caption("My RPG")

running = True
screen_height = 450
screen_width = 800

normal_speed = 200
shift_speed = 400

ATTACK_COOLDOWN = 0.65
DISTANCE_TO_ATTACK = 100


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

platform_1 = Platform(x=200,
                      y=350,
                      width=100,
                      height=20)

gravity = 1200
ground_y = screen_height - player.height


def check_distance(character_1, character_2):
    distance = abs((character_1.x + character_1.width / 2) - (character_2.x + character_2.width / 2))
    return distance

def calculate_damage(attacker, defender):
    if getattr(attacker, "weapon", None):
        damage = attacker.weapon.damage
        if attacker.weapon.bonus_against:
            if attacker.weapon.bonus_against == defender.character_type:
                damage += attacker.weapon.bonus_damage
        return damage
    else:
        damage = attacker.damage
        return damage

def can_attack(attacker, defender, distance):
    if defender.alive and attacker.alive:
        if attacker.attack_cooldown == 0 and distance <= DISTANCE_TO_ATTACK:
            return True

def deal_damage(keys, defender, attacker, can_attacking):
    if keys[pygame.K_f] and can_attacking:
        defender.take_damage(damage)
        attacker.attack_cooldown = ATTACK_COOLDOWN

while running:
    dt = clock.tick(60) / 1000

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    keys = pygame.key.get_pressed()

    screen.fill((30, 30, 30))

    damage = calculate_damage(player, imp)
    distance = check_distance(player, imp)

    can_attacking = can_attack(player, imp, distance)
    ai_can_attack = imp.can_attack()
    ai_can_super_attack = imp.can_super_attack()


    player.draw_character(screen, screen_height, pygame)
    player.movement(keys, pygame, dt, shift_speed, normal_speed, screen_width)
    player.gravitation(gravity, dt, ground_y)
    player.draw_hp(screen, pygame)
    player.hook_shot(keys, pygame, imp, dt)
    player.hooking(imp, shift_speed, dt)
    player.parry(keys, pygame, imp)
    player.update_cooldowns(dt)
    player.player_update_cooldowns(dt)
    deal_damage(keys, imp, player, can_attacking)


    imp.draw_character(screen, screen_height, pygame)
    imp.draw_hp(screen, pygame)
    imp.distance_to_player(distance)
    imp.ai_chasing(player, dt)
    imp.ai_attacking(imp, player, calculate_damage, ai_can_attack)
    imp.update_cooldowns(dt)
    imp.ai_prepare_super_attack(ai_can_super_attack)
    imp.ai_super_attack(imp, player, calculate_damage, distance, dt)

    platform_1.draw_environment(screen, screen_height, pygame)
    platform_1.collision(player)

    pygame.display.update()

pygame.quit()