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
    def __init__(self, hp, max_hp, width, height, x, y, direction, speed, state):
        self.hp = hp
        self.max_hp = max_hp
        self.width = width
        self.height = height
        self.x = x
        self.y = y
        self.direction = direction
        self.speed = speed
        self.state = state
        self.jump_speed = 0
        self.attack_cooldown = 0
        self.super_attack_cooldown = 0
        self.stun_duration = 0
        self.blocking = False
        self.alive = True
        self.jump = False

    def take_damage(self, damage):
        self.hp -= damage
        if self.hp <= 0:
            self.alive = False
            self.hp = 0

    def update_cooldowns(self, dt):
        self.attack_cooldown = max(0, self.attack_cooldown - dt)
        self.super_attack_cooldown = max(0, self.super_attack_cooldown - dt)
        self.stun_duration = max(0, self.stun_duration - dt)

    def draw_character(self, screen, screen_height, pygame):
        draw_width = self.width
        draw_x = self.x
        draw_y = self.y
        draw_height = self.height
        color = self.get_color()
        if self.jump:
            draw_height = self.height + (self.height / 4)
            draw_width = draw_width - (draw_width / 6)
            draw_y = draw_y - (self.height / 4)
            draw_x = (self.x + self.width / 2) - (draw_width / 2)
        if not self.alive:
            draw_y = screen_height - self.width
            draw_width = self.height
            draw_height = self.width
        pygame.draw.rect(
            screen,
            color,
            (draw_x, draw_y, draw_width, draw_height)
        )

    def draw_hp(self, screen, pygame):
        if self.alive:
            if self.hp < self.max_hp / 2:
                color = (200, 0, 0)
            elif self.hp < self.max_hp * 0.75:
                color = (200, 200, 0)
            elif self.hp >= self.max_hp * 0.75:
                color = (0, 200, 0)
            hp_percent = self.hp / self.max_hp
            hp_height = 5
            hp_width = self.width / 1.5
            hp_x = (self.x + self.width / 2) - (hp_width / 2)
            hp_y = self.y - hp_height * 5
            pygame.draw.rect(
                screen,
                (20, 20, 20),
                (hp_x, hp_y, hp_width, hp_height)
            )
            pygame.draw.rect(
                screen,
                color,
                (hp_x, hp_y, hp_width * hp_percent, hp_height)
            )


class Player(Character):
    def __init__(self, hp, max_hp, width, height, x, y, direction, speed, state, weapon):
        super().__init__(hp, max_hp, width, height, x, y, direction, speed, state)
        self.weapon = weapon
        self.hook_shot_cooldown = 0

    def get_color(self):
        if not self.alive:
            return (20, 20, 20)
        elif self.state == "move":
            if self.direction == "left":
                return (255, 0, 0)
            elif self.direction == "right":
                return (0, 0, 255)
        elif self.jump:
            return (200, 150, 55)
        elif self.state == "stun":
            return (0, 150, 0)
        else:
            return (150, 150, 0)

    def movement(self, keys, pygame, dt, shift_speed, normal_speed, screen_width):
        if self.alive and self.state != "hooking":
            if keys[pygame.K_LSHIFT]:
                self.speed = shift_speed
                self.state = "move"
            elif not keys[pygame.K_LSHIFT]:
                self.state = "idle"
                self.speed = normal_speed
            if keys[pygame.K_SPACE] and not self.jump:
                self.jump_speed = -500
                self.jump = True
            if keys[pygame.K_d] and self.x < screen_width - self.width:
                self.x += self.speed * dt
                self.direction = "right"
                self.state = "move"
            if keys[pygame.K_a] and self.x > 0:
                self.x -= self.speed * dt
                self.direction = "left"
                self.state = "move"
            if not keys[pygame.K_d] and not keys[pygame.K_a] and not self.jump and self.state != "hooking":
                self.state = "idle"

    def gravitation(self, gravity, dt, ground_y):
        self.y += self.jump_speed * dt
        self.jump_speed += gravity * dt
        if self.y >= ground_y:
            self.jump_speed = 0
            self.y = ground_y
            self.jump = False

class Enemy(Character):
    def __init__(self, hp, max_hp, width, height, x, y, direction, speed, state, damage, ai_state="idle", character_type=None):
        super().__init__(hp, max_hp, width, height, x, y, direction, speed,  state)
        self.damage = damage
        self.ai_state = ai_state
        self.character_type = character_type
        self.parry_window = 0
    
    def get_color(self):
        if not self.alive:
            return (20, 20, 20)
        elif self.state == "move":
            if self.direction == "left":
                return (255, 100, 0)
            elif self.direction == "right":
                return (0, 100, 255)
        elif self.state == "air":
            return (200, 150, 55)
        elif self.state == "stun":
            return (150, 150, 0)
        else:
            return (0, 150, 0)


class Weapon:
    def __init__(self, name, damage, bonus_against=None, bonus_damage=0):
        self.name = name
        self.damage = damage
        self.bonus_against = bonus_against
        self.bonus_damage = bonus_damage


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

##    for event in pygame.event.get():
#        if event.type == pygame.QUIT:
#            running = False
#        if event.type == pygame.KEYDOWN:
#            if event.key == pygame.K_f:
#                if imp["alive"] and player["alive"]:
#                    if check_distance(player, imp) <= 80 and player["attack_cooldown"] <= 0:
#                        damage = calculate_damage(player, imp)
#                        deal_damage(imp, damage)
#                        player["attack_cooldown"] = 0.5