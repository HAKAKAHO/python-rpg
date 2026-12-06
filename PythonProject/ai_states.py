def distance_to_player(character, distance):
    if character["stun_duration"] <= 0 and character["ai_state"] != "parry_window":
        if distance <=80 and character["super_attack_cooldown"] <=0:
            character["ai_state"] = "super_attacking"
        elif distance <= 80:
            character["ai_state"] = "attacking"
        elif distance <= 200:
            character["ai_state"] = "chasing"
        else:
            character["ai_state"] = "idle"
            character["state"] = "idle"

def ai_chasing(character, player, dt):
    distance = (character["x"] + character["width"] / 2) - (player["x"] + player["width"] / 2)
    if character["alive"] and player["alive"]:
        if character["ai_state"] == "chasing":
            if distance < 0:
                character["x"] += character["speed"] * dt
                character["direction"] = "right"
                if character["state"] != "air":
                    character["state"] = "move"
            if distance > 0:
                character["x"] -= character["speed"] * dt
                character["direction"] = "left"
                if character["state"] != "air":
                    character["state"] = "move"

def can_attack(character):
    if character["alive"]:
        if character["ai_state"] == "attacking":
            if character["attack_cooldown"] <= 0:
                return True

def can_super_attack(character):
        if character["ai_state"] == "super_attacking" and character["ai_state"] != "parry_window":
            if character["super_attack_cooldown"] <= 0:
                return True

def ai_attacking(character, player, calculate_damage, deal_damage, can_attack):
    if can_attack(character):
        damage = calculate_damage(character, player)
        deal_damage(player, damage)
        character["attack_cooldown"] = 0.75

def ai_prepare_super_attack(can_super_attack, character, dt):
    if can_super_attack(character):
        character["ai_state"] = "parry_window"
        character["state"] = "parry_window"
        character["parry_window"] = 1

def ai_super_attack(character, player, calculate_damage, deal_damage, dt):
    if character["ai_state"] == "parry_window":
        if character["parry_window"] <= 0:
            character["parry_window"] = 0
            damage = calculate_damage(character, player) * 4
            deal_damage(player, damage)
            character["super_attack_cooldown"] = 5
            character["ai_state"] = "idle"
            character["state"] = "idle"
        else:
            character["parry_window"] -= dt