from Monsters.BasMon import BaseMonster, StatusEffect
from Attacks.BaseAttack import BaseAttack
from Attacks import *
from pc_storage_system import PCStorageSystem, PCBox
from random import random


class Trainer:
    def __init__(self, name: str):
        self.name = name
        self.team: list[BaseMonster] = []

    def is_defeated(self) -> bool:
        return all(not mon.is_alive() for mon in self.team)
        


class Player(Trainer):
    def __init__(self, name: str):
        super().__init__(name)
        self.pc_storage = PCStorageSystem()
        self.battle_selected_monster: BaseMonster | None = None
        if len(self.team) > 0:
            self.battle_selected_monster = self.team[0]

    def add_to_team(self, monster: BaseMonster):
        if len(self.team) < 6:
            self.team.append(monster)
            if self.battle_selected_monster is None:
                self.battle_selected_monster = monster
        else:
            print("Team is full! Cannot add more monsters.")
            resp = input("Do you want to replace an existing monster? (yes/no)")
            if resp.lower() == "yes":
                for idx, mon in enumerate(self.team):
                    print(f"{idx + 1}. {mon.name} (Level {mon.level})")
                choice = int(input("Enter the number of the monster to replace: ")) - 1
                if 0 <= choice < len(self.team):
                    replaced_monster = self.team[choice]
                    self.team[choice] = monster
                    print(f"{monster.name} has been added to your team, replacing {replaced_monster.name}.")
                    self.pc_storage.last_accessed_box.add_monster(replaced_monster)
                else:
                    print("Invalid choice. No changes made to the team.")
            else:
                print("No changes made to the team.")

    def swap_monster_battle(self, currently_active: BaseMonster) -> BaseMonster:
        print("Choose a monster to swap in:")
        for idx, mon in enumerate(self.team):
            if mon != currently_active:
                print(f"{idx + 1}. {mon.name} (Level {mon.level})")
        choice = int(input("Enter the number of the monster to swap in: ")) - 1
        if 0 <= choice < len(self.team) and self.team[choice] != currently_active:
            self.battle_selected_monster = self.team[choice]
            return self.team[choice]
        else:
            print("Invalid choice. No swap performed.")
            return currently_active

    def player_turn(self, opponent: BaseMonster):
        print("-----------------------------")
        assert isinstance(self.battle_selected_monster, BaseMonster), "No monster selected for battle!"
        if self.battle_selected_monster.status_effect == StatusEffect.FREEZE:
            print(f"{self.battle_selected_monster.name} is frozen solid and cannot move!")
            return
        elif self.battle_selected_monster.status_effect == StatusEffect.SLEEP:
            print(f"{self.battle_selected_monster.name} is asleep and cannot move!")
            return
        elif self.battle_selected_monster.status_effect == StatusEffect.PARALYZE:
            random_value = random()
            if random_value < 0.25:
                print(f"{self.battle_selected_monster.name} is paralyzed and cannot move!")
                return
        elif self.battle_selected_monster.status_effect == StatusEffect.CONFUSION:
            random_value = random()
            if random_value < 0.5:
                print(f"{self.battle_selected_monster.name} is confused and hurts itself in confusion!")
                self.battle_selected_monster.take_damage(int(self.battle_selected_monster.max_hp * 0.12))  # Self-inflicted damage for confusion
                return
        
        print(f"Your turn! {self.battle_selected_monster.name} (HP: {self.battle_selected_monster.current_hp}/{self.battle_selected_monster.max_hp}) vs {opponent.name} (HP: {opponent.current_hp}/{opponent.max_hp})")
        print("Choose an action:")
        print("1. Attack")
        print("2. Flee")
        print("3. Swap Monsters")
        choice = input("Enter the number of your choice: ")
        if choice == "1":
            self.player_attack(self.battle_selected_monster, opponent)
        elif choice == "2":
            return 31
            # LOGGER.debug("Dodge mechanic not implemented yet")
            # if self.battle_selected_monster.dodge():
            #     print(f"{self.battle_selected_monster.name} successfully dodged the attack!")
            # else:
            #     print(f"{self.battle_selected_monster.name} failed to dodge the attack.")
        elif choice == "3":
            self.battle_selected_monster = self.swap_monster_battle(currently_active=self.battle_selected_monster)
            print(f"You switched to {self.battle_selected_monster.name}!")
        else:
            print("Invalid choice. Skipping turn.")

    def player_attack(self, player_monster: BaseMonster, opponent: BaseMonster):
        assert isinstance(self.battle_selected_monster, BaseMonster), "No monster selected for battle!"
        print("-----------------------------")
        print("Choose an attack:")
        for idx, attack in enumerate(self.battle_selected_monster.attacks):
            print(f"{idx + 1}. {attack.name} (Power: {attack.power}, Accuracy: {attack.accuracy}%)")
        attack_choice = input("Enter the number of the attack you want to use: ")
        try:
            attack_idx = int(attack_choice) - 1
            if 0 <= attack_idx < len(self.battle_selected_monster.attacks):
                selected_attack = self.battle_selected_monster.attacks[attack_idx]
                if selected_attack.category == "status":
                    self.battle_selected_monster.attack_status(selected_attack, opponent)
                else:
                    self.battle_selected_monster.attack_enemy(selected_attack, opponent)
            else:
                print("Invalid attack choice. Skipping turn.")
        except ValueError:
            print("Invalid input. Skipping turn.")