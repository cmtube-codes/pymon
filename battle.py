from random import random, choice, shuffle
from Monsters.BasMon import BaseMonster
from Monsters import *
import logging
import time
from player import Player, Trainer


logging.basicConfig(
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        # logging.FileHandler("debug.log"),
        logging.StreamHandler()
    ]
)

LOGGER = logging.getLogger(__name__)
LOGGER.setLevel(logging.DEBUG)



def battle(player_monster: BaseMonster, ai_monster: BaseMonster, player: Player) -> int:
    # LOGGER.debug(f"Battle starts between {player_monster.name} and {ai_monster.name}!")
    while player.battle_selected_monster.is_alive() and ai_monster.is_alive():
        if player.battle_selected_monster.speed >= ai_monster.speed:
            player.player_turn(ai_monster)

            # exit_code = player_turn(player_monster, ai_monster, player)
            # if exit_code == 31:
            #     print(f"{player_monster.name} fled the battle!")
            #     return 31  # Player fled
            if not ai_monster.is_alive():
                print(f"{ai_monster.name} has been defeated!")
                break
            time.sleep(1)  # Add a small delay for better readability
            ai_turn(player.battle_selected_monster, ai_monster)
            if not player.battle_selected_monster.is_alive():
                print(f"{player.battle_selected_monster.name} has been defeated!")
                break
            time.sleep(3)  # Add a small delay for better readability
        else:
            ai_turn(player.battle_selected_monster, ai_monster)
            if not player.battle_selected_monster.is_alive():
                print(f"{player.battle_selected_monster.name} has been defeated!")
                break
            time.sleep(3)  # Add a small delay for better readability
            player.player_turn(ai_monster)
            # exit_code = player_turn(player_monster, ai_monster, player)
            # if exit_code == 31:
            #     print(f"{player_monster.name} fled the battle!")
            #     return 31  # Player fled
            if not ai_monster.is_alive():
                print(f"{ai_monster.name} has been defeated!")
                break
            time.sleep(1)  # Add a small delay for better readability

        if player.battle_selected_monster.status_effect != StatusEffect.NONE or ai_monster.status_effect != StatusEffect.NONE:
            print("-----------------------------")
            check_status_effects(player.battle_selected_monster, opponent=ai_monster)
            check_status_effects(ai_monster, opponent=player.battle_selected_monster)

    if not player.battle_selected_monster.is_alive() and not ai_monster.is_alive():
        return 2  # Both monsters fainted, it's a draw
    elif not player.battle_selected_monster.is_alive() and ai_monster.is_alive():
        return 1  # AI wins
    elif player.battle_selected_monster.is_alive() and not ai_monster.is_alive():
        return 0  # Player wins
    else:
        return 31  # Player fled or battle ended in a draw due to status effects
        



def player_turn(monster: BaseMonster, opponent: BaseMonster, player: Player):
    print("-----------------------------")
    if monster.status_effect == StatusEffect.FREEZE:
        print(f"{monster.name} is frozen solid and cannot move!")
        return
    elif monster.status_effect == StatusEffect.SLEEP:
        print(f"{monster.name} is asleep and cannot move!")
        return
    elif monster.status_effect == StatusEffect.PARALYZE:
        random_value = random()
        if random_value < 0.25:
            print(f"{monster.name} is paralyzed and cannot move!")
            return
    elif monster.status_effect == StatusEffect.CONFUSION:
        random_value = random()
        if random_value < 0.5:
            print(f"{monster.name} is confused and hurts itself in confusion!")
            monster.take_damage(int(monster.max_hp * 0.12))  # Self-inflicted damage for confusion
            return
    
    print(f"Your turn! {monster.name} (HP: {monster.current_hp}/{monster.max_hp}) vs {opponent.name} (HP: {opponent.current_hp}/{opponent.max_hp})")
    print("Choose an action:")
    print("1. Attack")
    print("2. Flee")
    print("3. Swap Monsters")
    choice = input("Enter the number of your choice: ")
    if choice == "1":
       player_attack(monster, opponent)
    elif choice == "2":
        return 31
        # LOGGER.debug("Dodge mechanic not implemented yet")
        # if monster.dodge():
        #     print(f"{monster.name} successfully dodged the attack!")
        # else:
        #     print(f"{monster.name} failed to dodge the attack.")
    elif choice == "3":
        monster = player.swap_monster_battle(currently_active=monster)
        print(f"You switched to {monster.name}!")
    else:
        print("Invalid choice. Skipping turn.")

def player_attack(player_monster: BaseMonster, opponent: BaseMonster):
    print("-----------------------------")
    print("Choose an attack:")
    for idx, attack in enumerate(player_monster.attacks):
        print(f"{idx + 1}. {attack.name} (Power: {attack.power}, Accuracy: {attack.accuracy}%)")
    attack_choice = input("Enter the number of the attack you want to use: ")
    try:
        attack_idx = int(attack_choice) - 1
        if 0 <= attack_idx < len(player_monster.attacks):
            selected_attack = player_monster.attacks[attack_idx]
            if selected_attack.category == "physical":
                player_monster.attack_enemy(selected_attack, opponent)
            elif selected_attack.category == "special":
                player_monster.attack_enemy(selected_attack, opponent)
            else:
                player_monster.attack_status(selected_attack, opponent)
        else:
            print("Invalid attack choice. Skipping turn.")
    except ValueError:
        print("Invalid input. Skipping turn.")

def ai_turn(player_monster: BaseMonster, ai_monster: BaseMonster):
    print("-----------------------------")
    print(f"Enemy {ai_monster.name} is taking its turn.")
    if ai_monster.attacks:
        selected_attack = choice(ai_monster.attacks)
        print(f"Enemy {ai_monster.name} chooses to use {selected_attack.name}.")
        if selected_attack.category == "physical":
            ai_monster.attack_enemy(selected_attack, player_monster)
        elif selected_attack.category == "special":
            ai_monster.attack_enemy(selected_attack, player_monster)
        else:
            ai_monster.attack_status(selected_attack, player_monster)
    else:
        print(f"Enemy {ai_monster.name} has no attacks to use.")

def check_status_effects(monster: BaseMonster, opponent: BaseMonster):
    if monster.status_effect in {StatusEffect.CONFUSION, StatusEffect.SLEEP, StatusEffect.FREEZE}:
        random_value = random()
        if random_value < 0.25:
            print(f"{monster.name} is no longer affected by {monster.status_effect.name.lower()}!")
            monster.status_effect = StatusEffect.NONE
    if monster.status_effect in {StatusEffect.BURN, StatusEffect.POISON, StatusEffect.TOXIC}:
        burn_poison_damage = int(monster.max_hp * 0.1)
        print(f"{monster.name} takes {burn_poison_damage} damage from {monster.status_effect.name.lower()}!")
        monster.take_damage(burn_poison_damage)
        if monster.status_effect == StatusEffect.TOXIC:
            # Increase toxic damage each turn
            burn_poison_damage = int(burn_poison_damage * 1.5)
            print(f"{monster.name}'s toxic damage increases to {burn_poison_damage}!")
            monster.take_damage(burn_poison_damage)
    if monster.status_effect == StatusEffect.LEECH_SEED:
        leech_seed_damage = int(monster.max_hp * 0.12)
        print(f"{monster.name} takes {leech_seed_damage} damage from leech seed!")
        monster.take_damage(leech_seed_damage)
        print(f"{opponent.name} heals for {leech_seed_damage} HP from leech seed!")
        opponent.heal(leech_seed_damage)


def battle_trainers(player: Player, opponent: Trainer):
    print("-----------------------------")
    print(f"You are battling against {opponent.name}!")
    for idx, monster in enumerate(opponent.team):
        print(f"{idx + 1}. {monster.name} (Level {monster.level})")

    player_selected_monster = player.team[0] 
    opponent_selected_monster = opponent.team[0]  
    print(f"\n{player.name} sends out {player_selected_monster.name}!")
    print(f"{opponent.name} sends out {opponent_selected_monster.name}!")
    while not player.is_defeated() and not opponent.is_defeated():
        battle(player_monster=player_selected_monster, ai_monster=opponent_selected_monster, player=player)
        if not player_selected_monster.is_alive() and any(mon.is_alive() for mon in player.team):
            print(f"{player_selected_monster.name} has fainted! Choose another monster from your team.")
            player_selected_monster = select_after_faint(player)
        if not opponent_selected_monster.is_alive() and any(mon.is_alive() for mon in opponent.team):
            print(f"{opponent_selected_monster.name} has fainted!")
            opponent_selected_monster = next(mon for mon in opponent.team if mon.is_alive())
            print(f"{opponent.name} sends out {opponent_selected_monster.name}!")

    if player.is_defeated():
        print(f"Game Over! {opponent.name} wins the battle!")
    else:
        print(f"Congratulations! You defeated {opponent.name}!")



def select_after_faint(player: Player) -> BaseMonster:
    for idx, monster in enumerate(player.team):
        if monster.is_alive():
            print(f"{idx + 1}. {monster.name} (Level {monster.level})")
    choice = input("Enter the number of the monster you want to switch to: ")
    try:
        monster_idx = int(choice) - 1
        if 0 <= monster_idx < len(player.team) and player.team[monster_idx].is_alive():
            player_selected_monster = player.team[monster_idx]
            print(f"You switched to {player_selected_monster.name}!")
            return player_selected_monster
        else:
            print("Invalid choice. Automatically switching to the next available monster.")
            for monster in player.team:
                if monster.is_alive():
                    player_selected_monster = monster
                    print(f"You switched to {player_selected_monster.name}!")
                    return player_selected_monster
    except ValueError:
        print("Invalid input. Automatically switching to the next available monster.")
        for monster in player.team:
            if monster.is_alive():
                player_selected_monster = monster
                print(f"You switched to {player_selected_monster.name}!")
                return player_selected_monster
            

if __name__ == "__main__":
    # Example usage
    monster_a = Venusaur(level=50)
    monster_b = Charizard(level=50)
    monster_c = Blastoise(level=50)

    ash = Player(name="Ash")
    ash.add_to_team(monster_a)
    ash.add_to_team(monster_b)
    ash.add_to_team(monster_c)

    gary = Trainer(name="Gary")
    monster_d = Venusaur(level=50)
    monster_e = Charizard(level=50)
    monster_f = Blastoise(level=50)
    gary.team = [monster_d, monster_e, monster_f]
    shuffle(gary.team)  # Shuffle opponent's team for added randomness

    print("-----------------------------")
    print("Welcome to the battle!")
    print(f"You are {ash.name} and your opponent is {gary.name}.")
    print("Your team: " + ", ".join(f"{mon.name} (Level {mon.level})" for mon in ash.team))
    print("Opponent's team: " + ", ".join(f"{mon.name} (Level {mon.level})" for mon in gary.team))
    print("Good luck and let the battle begin!")

    battle_trainers(ash, gary)
