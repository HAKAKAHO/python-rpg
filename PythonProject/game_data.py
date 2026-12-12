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
        self.super_attack_cooldown = 2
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
        self.parry_cooldown = 0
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
            if keys[pygame.K_LSHIFT] and not self.jump:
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

    def parry(self, keys, pygame, enemy):
        if keys[pygame.K_e] and enemy.state == "parry_window" and self.parry_cooldown == 0:
            enemy.state = "stun"
            enemy.ai_state = "stun"
            enemy.stun_duration = 2
            enemy.super_attack_cooldown = 7
            self.parry_cooldown = 3

    def hook_shot(self, keys, pygame, enemy, dt):
        if keys[pygame.K_q] and enemy.alive and self.alive:
            if self.hook_shot_cooldown == 0:
                self.state = "hooking"
                self.hook_shot_cooldown = 5

    def hooking(self, enemy, shift_speed, dt):
        distance = (self.x + self.width / 2) - (enemy.x + enemy.width / 2)
        if self.state == "hooking" and enemy.alive and self.alive:
            speed = shift_speed * dt * 1.5
            if distance > 0:
                if distance > 70:
                    self.x -= speed
                    self.direction = "left"
                    distance -= speed
                    if speed > distance:
                        speed -= speed - distance
                    if distance <= 70:
                        self.state = "idle"
                else:
                    self.state = "idle"
            elif distance < 0:
                if distance < -70:
                    self.x += speed
                    self.direction = "right"
                    distance += speed
                    if -speed < distance:
                        speed += speed + distance
                    if distance >= -70:
                        self.state = "idle"
                else:
                    self.state = "idle"
            else:
                self.state = "idle"

    def player_update_cooldowns(self, dt):
        self.parry_cooldown = max(0, self.parry_cooldown - dt)
        self.hook_shot_cooldown = max(0, self.hook_shot_cooldown - dt)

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
        elif self.state == "parry_window":
            return (255, 0, 0)
        else:
            return (0, 150, 0)

    def distance_to_player(self, distance):
        if self.alive:
            if self.stun_duration <= 0 and self.ai_state != "parry_window":
                if distance <= 80 and self.super_attack_cooldown <= 0:
                    self.ai_state = "super_attacking"
                elif distance <= 80:
                    self.ai_state = "attacking"
                elif distance <= 200:
                    self.ai_state = "chasing"
                else:
                    self.ai_state = "idle"
                    self.state = "idle"
        else:
            self.ai_state = "idle"

    def ai_chasing(self, player, dt):
        distance = (self.x + self.width / 2) - (player.x + player.width / 2)
        if player.alive:
            if self.ai_state == "chasing":
                if distance < 0:
                    self.x += self.speed * dt
                    self.direction = "right"
                    if self.state != "air":
                        self.state = "move"
                if distance > 0:
                    self.x -= self.speed * dt
                    self.direction = "left"
                    if self.state != "air":
                        self.state = "move"

    def can_attack(self):
        if self.ai_state == "attacking":
            if self.attack_cooldown <= 0:
                return True

    def can_super_attack(self):
        if self.ai_state == "super_attacking" and self.ai_state != "parry_window":
            if self.super_attack_cooldown <= 0:
                return True

    def ai_attacking(self, enemy, player, calculate_damage, can_attack):
        if can_attack:
            damage = calculate_damage(enemy, player)
            player.take_damage(damage)
            self.attack_cooldown = 1

    def ai_prepare_super_attack(self, ai_can_super_attack):
        if ai_can_super_attack:
            self.ai_state = "parry_window"
            self.state = "parry_window"
            self.parry_window = 1

    def ai_super_attack(self, enemy, player, calculate_damage, distance, dt):
        if self.ai_state == "parry_window":
            if distance < 80:
                if self.parry_window <= 0:
                    self.parry_window = 0
                    damage = calculate_damage(enemy, player) * 4
                    player.take_damage(damage)
                    self.super_attack_cooldown = 5
                    self.ai_state = "idle"
                    self.state = "idle"
                else:
                    self.parry_window -= dt
            elif self.parry_window <= 0:
                self.parry_window = 0
                self.super_attack_cooldown = 5
                self.ai_state = "idle"
                self.state = "idle"
            else:
                self.parry_window -= dt

class Weapon:
    def __init__(self, name, damage, bonus_against=None, bonus_damage=0):
        self.name = name
        self.damage = damage
        self.bonus_against = bonus_against
        self.bonus_damage = bonus_damage