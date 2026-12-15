class Weapon:
    def __init__(self, name, damage, bonus_against=None, bonus_damage=0):
        self.name = name
        self.damage = damage
        self.bonus_against = bonus_against
        self.bonus_damage = bonus_damage