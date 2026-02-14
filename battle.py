from random import random, choice
from Monsters.BasMon import BaseMonster
from Monsters import *
import logging
import time

logging.basicConfig(
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        # logging.FileHandler("debug.log"),
        logging.StreamHandler()
    ]
)

LOGGER = logging.getLogger(__name__)
LOGGER.setLevel(logging.DEBUG)



def battle(player_monster: BaseMonster, ai_monster: BaseMonster):
    # LOGGER.debug(f"Battle starts between {player_monster.name} and {ai_monster.name}!")
    while player_monster.is_alive() and ai_monster.is_alive():
        if player_monster.speed >= ai_monster.speed:
            exit_code = player_turn(player_monster, ai_monster)
            if exit_code == 31:
                print(f"{player_monster.name} fled the battle!")
                return 31  # Player fled
            if not ai_monster.is_alive():
                print(f"{ai_monster.name} has been defeated!")
                break
            time.sleep(1)  # Add a small delay for better readability
            ai_turn(player_monster, ai_monster)
            if not player_monster.is_alive():
                print(f"{player_monster.name} has been defeated!")
                break
            time.sleep(3)  # Add a small delay for better readability
        else:
            ai_turn(player_monster, ai_monster)
            if not player_monster.is_alive():
                print(f"{player_monster.name} has been defeated!")
                break
            time.sleep(3)  # Add a small delay for better readability
            exit_code = player_turn(player_monster, ai_monster)
            if exit_code == 31:
                print(f"{player_monster.name} fled the battle!")
                return 31  # Player fled
            if not ai_monster.is_alive():
                print(f"{ai_monster.name} has been defeated!")
                break
            time.sleep(1)  # Add a small delay for better readability

        if player_monster.status_effect != StatusEffect.NONE or ai_monster.status_effect != StatusEffect.NONE:
            print("-----------------------------")
            check_status_effects(player_monster, opponent=ai_monster)
            check_status_effects(ai_monster, opponent=player_monster)

    if not player_monster.is_alive() and not ai_monster.is_alive():
        return 2  # Both monsters fainted, it's a draw
    elif not player_monster.is_alive() and ai_monster.is_alive():
        return 1  # AI wins
    elif player_monster.is_alive() and not ai_monster.is_alive():
        return 0  # Player wins
    else:
        return 31  # Player fled or battle ended in a draw due to status effects
        



def player_turn(monster: BaseMonster, opponent: BaseMonster):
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
    print(f"{ai_monster.name} is taking its turn.")
    if ai_monster.attacks:
        selected_attack = choice(ai_monster.attacks)
        print(f"{ai_monster.name} chooses to use {selected_attack.name}.")
        if selected_attack.category == "physical":
            ai_monster.attack_enemy(selected_attack, player_monster)
        elif selected_attack.category == "special":
            ai_monster.attack_enemy(selected_attack, player_monster)
        else:
            ai_monster.attack_status(selected_attack, player_monster)
    else:
        print(f"{ai_monster.name} has no attacks to use.")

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



if __name__ == "__main__":
    # Example usage
    monster_a = Squirtle(level=15)
    # LOGGER.debug(f"Created player monster: {monster_a.name} at level {monster_a.level} with HP {monster_a.current_hp}/{monster_a.max_hp}")
    # LOGGER.debug(f"Attacks: {[attack.name for attack in monster_a.attacks]}")

    monster_b = Charizard(level=16)
    # LOGGER.debug(f"Created AI monster: {monster_b.name} at level {monster_b.level} with HP {monster_b.current_hp}/{monster_b.max_hp}")
    # LOGGER.debug(f"Attacks: {[attack.name for attack in monster_b.attacks]}")

    # LOGGER.debug(f"{monster_a.name}s attacks after leveling up: {[attack.name for attack in monster_a.attacks]}")
    # LOGGER.debug(f"{monster_b.name}s attacks after leveling up: {[attack.name for attack in monster_b.attacks]}")
    print("-----------------------------")
    print("Welcome to the battle!")
    print(f"You have chosen {monster_a.name} (Level {monster_a.level}) with HP {monster_a.current_hp}/{monster_a.max_hp}.")
    print(f"Your opponent is {monster_b.name} (Level {monster_b.level}) with HP {monster_b.current_hp}/{monster_b.max_hp}.")
    print("Good luck and let the battle begin!")

    exit_code = battle(monster_a, monster_b)
    print("-----------------------------")
    if exit_code == 0:
        print(f"Congratulations! {monster_a.name} wins the battle!")
    elif exit_code == 1:
        print(f"Game Over! {monster_b.name} wins the battle!")
    elif exit_code == 2:
        print("It's a draw! Both monsters have fainted!")    
    elif exit_code == 31:
        print("You fled the battle... coward!")
    time.sleep(3)  # Add a small delay before exiting
