stick = {
    "name": "Палка",
    "damage": 5,
}

sword = {
    "name": "Меч",
    "damage": 10,
    "bonus_against": "hell",
    "bonus_damage": 5
}

class Character:
    def __init__(self, hp, max_hp, width, height, x, y, direction, speed, jump_speed, state):
        self.hp = hp
        self.max_hp = max_hp
        self.width = width
        self.height = height
        self.x = x
        self.y = y
        self.direction = direction
        self.speed = speed
        self.jump_speed = jump_speed
        self.state = state
        self.attack_cooldown = 0
        self.super_attack_cooldown = 0
        self.stun_duration = 0
        self.blocking = False
        self.alive = True

    def take_damage(self, damage):
        self.hp -= damage
        if self.hp <= 0:
            self.alive = False
            self.hp = 0

    def update_cooldowns(self, dt):
        self.attack_cooldown = max(0, self.attack_cooldown - dt)
        self.super_attack_cooldown = max(0, self.super_attack_cooldown - dt)
        self.stun_duration = max(0, self.stun_duration - dt)




class Player(Character):
    def __init__(self, hp, max_hp, width, height, x, y, direction, speed, jump_speed, state, weapon):
        super().__init__(hp, max_hp, width, height, x, y, direction, speed, jump_speed, state)
        self.weapon = weapon
        self.hook_shot_cooldown = 0

    def movement(self, keys, pygame, dt, shift_speed, normal_speed, screen_width):
        if self.alive and self.state != "hooking":
            if keys[pygame.K_LSHIFT] and self.state == "run":
                self.speed = shift_speed
                self.state = "run"
            elif not keys[pygame.K_LSHIFT]:
                self.state = "idle"
                self.speed = normal_speed
            if keys[pygame.K_SPACE] and self.state == "jump":
                self.jump_speed = -500
                self.state = "air"
                self.state = "idle"
            if keys[pygame.K_d] and self.x < screen_width - self.width:
                self.x += self.speed * dt
                self.direction = "right"
                if self.state != "air":
                    self.state = "move"
            if keys[pygame.K_a] and self.x > 0:
                self.x -= self.speed * dt
                self.direction = "left"
                if self.state != "air":
                    self.state = "move"
            if not keys[pygame.K_d] and not keys[pygame.K_a] and self.state != "air" and self.state != "hooking":
                self.state = "idle"

    def gravitation(self, gravity, dt, ground_y):
        self.y += self.jump_speed * dt
        self.jump_speed += gravity * dt
        if player["y"] >= ground_y:
            self.jump_speed = 0
            self.y = ground_y
            self.state = "jump"
            if self.state != "move" and self.state != "hooking":
                self.state = "idle"


class Enemy(Character):
    def __init__(self, hp, max_hp, width, height, x, y, direction, speed, jump_speed, state, damage, ai_state="idle", character_type=None):
        super().__init__(hp, max_hp, width, height, x, y, direction, speed, jump_speed, state)
        self.damage = damage
        self.ai_state = ai_state
        self.character_type = character_type
        self.parry_window = 0


class Weapon:
    def __init__(self, name, damage, bonus_against=None, bonus_damage=0):
        self.name = name
        self.damage = damage
        self.bonus_against = bonus_against
        self.bonus_damage = bonus_damage



imp = Enemy(
    hp=50,
    max_hp=50,
    width=50,
    height=50,
    x=100,
    y=370,
    direction="right",
    speed=200,
    jump_speed=0,
    state="idle",
    damage=5,
    ai_state="idle",
    character_type="hell")

print(imp.super_attack_cooldown)


player = {
    "run": False,
    "jump": True,
    "jump_speed": 0,
    "width": 50,
    "height": 80,
    "x": 100,
    "y": 370,
    "speed": 200,
    "state": "idle",
    "direction": "right",
    "character_type": "player",
    "hp": 1000,
    "max_hp": 1000,
    "weapon": sword,
    "blocking": False,
    "attack_cooldown": 0.5,
    "hook_shot_cooldown": 0,
    "alive": True
}

imp = {
    "run": False,
    "jump": True,
    "jump_speed": 0,
    "width": 50,
    "height": 80,
    "x": 400,
    "y": 370,
    "speed": 200,
    "state": "idle",
    "ai_state": "idle",
    "direction": "right",
    "name": "Imp",
    "character_type": "hell",
    "hp": 50,
    "max_hp": 50,
    "damage": 5,
    "blocking": False,
    "attack_cooldown": 0.5,
    "super_attack_cooldown": 5,
    "parry_window": 0,
    "stun_duration": 0,
    "alive": True
}

wolf = {
    "name": "Wolf",
    "enemy_type": "beast",
    "hp": 50,
    "max_hp": 50,
    "damage": 5,
    "blocking": False
}

