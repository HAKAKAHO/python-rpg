class Environment:
    def __init__(self, x, y, width, height):
        self.x = x
        self.y = y
        self.width = width
        self.height = height

    def draw_environment(self, screen, screen_height, pygame):
        draw_width = self.width
        draw_x = self.x
        draw_y = self.y
        draw_height = self.height
        color = self.color
        pygame.draw.rect(
            screen,
            color,
            (draw_x, draw_y, draw_width, draw_height)
        )

class Platform(Environment):
    def __init__(self, x, y, width, height):
        super().__init__(x, y, width, height)
        self.color = (200, 30, 30)
    def collision(self, player):
        if player.y <= self.y - self.height and player.x > self.x and player.x < self.x + self.width:
            player.platform = self
            player.on_platform = True
        else:
            player.on_platform = False
