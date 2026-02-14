from __future__ import annotations

import random
import logging
import math
from typing import Optional, Type, Callable

from Attacks.BaseAttack import BaseAttack, StatusEffect


LOGGER = logging.getLogger(__name__)
LOGGER.setLevel(logging.DEBUG)

class BaseMonster:
    
    name: str
    type_primary: str
    type_secondary: str

    level: int

    base_stat_hp: int
    base_stat_attack: int
    base_stat_defense: int
    base_stat_sp_attack: int
    base_stat_sp_defense: int
    base_stat_speed: int

    max_hp: int = 1
    current_hp: int = 1
    attack: int = 1
    defense: int = 1
    sp_attack: int = 1
    sp_defense: int = 1
    speed: int = 1

    attacks: list[BaseAttack] = []
    movepool: dict[int, list[BaseAttack]] = {}

    # Evolution-related metadata
    evolves_to: Optional[Type["BaseMonster"]] = None
    evolution_level: Optional[int] = None
    evolution_condition: Optional[Callable[["BaseMonster"], bool]] = None
    evolution_method: str = "level"

    status_effect: StatusEffect = StatusEffect.NONE


    def __init__(self, level: int = 1, **kwargs: int | str):
        self.name =                     str(kwargs.get("name", "BaseMonster"))
        self.type_primary =             str(kwargs.get("type_primary", "BaseType"))
        self.type_secondary =           str(kwargs.get("type_secondary", "BaseType"))
        self.base_stat_hp =             int(kwargs.get("hp", 50))
        self.base_stat_attack =         int(kwargs.get("attack", 50))
        self.base_stat_defense =        int(kwargs.get("defense",  50))
        self.base_stat_sp_attack =      int(kwargs.get("sp_attack", 50))
        self.base_stat_sp_defense =     int(kwargs.get("sp_defense", 50))
        self.base_stat_speed =          int(kwargs.get("speed", 50))
        self.level =                    level
        # IVs/EVs/Nature support (optional). Keys: hp, attack, defense, sp_attack, sp_defense, speed
        raw_ivs = kwargs.get("ivs", {})
        raw_evs = kwargs.get("evs", {})
        self.ivs: dict[str, int] = {k: int(raw_ivs.get(k, 0)) for k in ("hp", "attack", "defense", "sp_attack", "sp_defense", "speed")}
        self.evs: dict[str, int] = {k: int(raw_evs.get(k, 0)) for k in ("hp", "attack", "defense", "sp_attack", "sp_defense", "speed")}
        raw_nature = kwargs.get("nature", {})
        if isinstance(raw_nature, dict):
            self.nature: dict[str, float] = {k: float(raw_nature.get(k, 1.0)) for k in ("attack", "defense", "sp_attack", "sp_defense", "speed")}
        else:
            self.nature = {k: 1.0 for k in ("attack", "defense", "sp_attack", "sp_defense", "speed")}
        self.calc_stats()
        self.current_hp = self.max_hp
        self.attacks = self.init_attacks()


    def calc_stats(self):
        lvl = max(1, int(self.level))

        # HP: floor(((2 * base + IV + (EV/4)) * level) / 100) + level + 10
        b = int(self.base_stat_hp)
        iv = int(self.ivs.get("hp", 0))
        ev = int(self.evs.get("hp", 0))
        self.max_hp = math.floor(((2 * b + iv + (ev // 4)) * lvl) / 100) + lvl + 10

        # Other stats: floor((floor(((2 * base + IV + (EV/4)) * level) / 100) + 5) * nature)
        def calc_stat(base_stat_name: str, stat_key: str) -> int:
            b = int(getattr(self, base_stat_name))
            iv = int(self.ivs.get(stat_key, 0))
            ev = int(self.evs.get(stat_key, 0))
            pre = math.floor(((2 * b + iv + (ev // 4)) * lvl) / 100) + 5
            nature_mult = float(self.nature.get(stat_key, 1.0))
            return max(1, math.floor(pre * nature_mult))

        self.attack = calc_stat("base_stat_attack", "attack")
        self.defense = calc_stat("base_stat_defense", "defense")
        self.sp_attack = calc_stat("base_stat_sp_attack", "sp_attack")
        self.sp_defense = calc_stat("base_stat_sp_defense", "sp_defense")
        self.speed = calc_stat("base_stat_speed", "speed")

        if getattr(self, "current_hp", None) is None:
            self.current_hp = self.max_hp
        elif self.current_hp > self.max_hp:
            self.current_hp = self.max_hp

    def level_up(self) -> BaseMonster:
        _hp, _atk, _def, _sp_atk, _sp_def, _spd = self.max_hp, self.attack, self.defense, self.sp_attack, self.sp_defense, self.speed
        hp_ratio = (self.current_hp / self.max_hp) if self.max_hp > 0 else 0
        self.level += 1
        self.calc_stats()
        self.current_hp = int(self.max_hp * hp_ratio)
        LOGGER.debug(f"{self.name} leveled up to {self.level}!")
        LOGGER.debug(f"Stats increased: HP: {_hp} -> {self.max_hp}, Attack: {_atk} -> {self.attack}, Defense: {_def} -> {self.defense}, Sp. Attack: {_sp_atk} -> {self.sp_attack}, Sp. Defense: {_sp_def} -> {self.sp_defense}, Speed: {_spd} -> {self.speed}")
        if self.can_evolve():
            self = self.evolve()
        self.learn_new_attacks()
        return self

    def take_damage(self, damage: int):
        if damage > self.current_hp:
            self.current_hp = 0
        else:
            self.current_hp -= damage
        # LOGGER.debug(f"{self.name} took {damage} damage. Remaining hp: {self.current_hp}")

    def attack_enemy(self, move: BaseAttack, opponent: "BaseMonster"):
        damage = self.calculate_damage(move, opponent)
        opponent.take_damage(damage)
        # LOGGER.debug(f"{self.name} attacks {opponent.name} and deals {damage} hp damage!")

    # def take_physical_damage(self, damage: int) -> int:
    #     effective_damage = max(1, damage - self.defense)
    #     self.take_damage(effective_damage)
    #     # LOGGER.debug(f"{self.name} takes {effective_damage} physical damage after defense.")
    #     return effective_damage

    # def take_special_damage(self, damage: int) -> int:
    #     effective_damage = max(1, damage - self.sp_defense)
    #     self.take_damage(effective_damage)
    #     # LOGGER.debug(f"{self.name} takes {effective_damage} special damage after special defense.")
    #     return effective_damage

    # def attack_physical(self, move: BaseAttack, opponent: "BaseMonster"):
    #     damage = self.calculate_damage(move, opponent)
    #     actual_damage: int = opponent.take_physical_damage(damage)
    #     LOGGER.debug(f"{self.name} attacks {opponent.name} and deals {actual_damage} hp damage!")
        
    # def attack_special(self, move: BaseAttack, opponent: "BaseMonster"):
    #     damage = self.calculate_damage(move, opponent)
    #     actual_damage: int = opponent.take_damage(damage)
    #     LOGGER.debug(f"{self.name} uses a special attack on {opponent.name} and deals {actual_damage} hp damage!")

    def attack_status(self, move: BaseAttack, opponent: "BaseMonster"):
        text: str = ""
        for effect in move.status_effects:
            match effect:
                case StatusEffect.LWR_ENEMY_DEFENSE:
                    opponent.defense = (int(opponent.defense * 0.9))
                    text = (f"{self.name} lowers {opponent.name}'s defense by 10 % to {opponent.defense}")

                case StatusEffect.LWR_ENEMY_ATTACK:
                    opponent.attack = (int(opponent.attack * 0.9))
                    text = (f"{self.name} lowers {opponent.name}'s attack by 10 % to {opponent.attack}")

                case StatusEffect.LWR_ENEMY_SPEED:
                    opponent.speed = (int(opponent.speed * 0.9))
                    text = (f"{self.name} lowers {opponent.name}'s speed by 10 % to {opponent.speed}")

                case StatusEffect.LWR_ENEMY_SP_ATTACK:
                    opponent.sp_attack = (int(opponent.sp_attack * 0.9))
                    text = (f"{self.name} lowers {opponent.name}'s special attack by 10 % to {opponent.sp_attack}")

                case StatusEffect.LWR_ENEMY_SP_DEFENSE:
                    opponent.sp_defense = (int(opponent.sp_defense * 0.9))
                    text = (f"{self.name} lowers {opponent.name}'s special defense by 10 % to {opponent.sp_defense}")

                case StatusEffect.BST_OWN_DEFENSE:
                    self.defense = (int(self.defense * 1.1))
                    text = (f"{self.name} boosts its own defense by 10 % to {self.defense}")

                case StatusEffect.BST_OWN_ATTACK:
                    self.attack = (int(self.attack * 1.1))
                    text = (f"{self.name} boosts its own attack by 10 % to {self.attack}")

                case StatusEffect.BST_OWN_SPEED:
                    self.speed = (int(self.speed * 1.1))
                    text = (f"{self.name} boosts its own speed by 10 % to {self.speed}")

                case StatusEffect.BST_OWN_SP_ATTACK:
                    self.sp_attack = (int(self.sp_attack * 1.1))
                    text = (f"{self.name} boosts its own special attack by 10 % to {self.sp_attack}")

                case StatusEffect.BST_OWN_SP_DEFENSE:
                    self.sp_defense = (int(self.sp_defense * 1.1))
                    text = (f"{self.name} boosts its own special defense by 10 % to {self.sp_defense}")
            
                case StatusEffect.POISON:
                    opponent.status_effect = StatusEffect.POISON
                    text = (f"{self.name} poisons {opponent.name}!")

                case StatusEffect.BURN:
                    opponent.status_effect = StatusEffect.BURN
                    text = (f"{self.name} burns {opponent.name}!")

                case StatusEffect.PARALYZE:
                    opponent.status_effect = StatusEffect.PARALYZE
                    text = (f"{self.name} paralyzes {opponent.name}!")

                case StatusEffect.FREEZE:
                    opponent.status_effect = StatusEffect.FREEZE
                    text = (f"{self.name} freezes {opponent.name}!")

                case StatusEffect.SLEEP:
                    opponent.status_effect = StatusEffect.SLEEP
                    text = (f"{self.name} puts {opponent.name} to sleep!")

                case StatusEffect.CONFUSION:
                    opponent.status_effect = StatusEffect.CONFUSION
                    text = (f"{self.name} confuses {opponent.name}!")

                case StatusEffect.LEECH_SEED:
                    opponent.status_effect = StatusEffect.LEECH_SEED
                    text = (f"{self.name} plants a leech seed on {opponent.name}!")
            
            print(text)
        

    def dodge(self) -> bool:
        dodge_chance = self.speed / 200.0
        result = random.random() < dodge_chance
        LOGGER.debug(f"{self.name} attempts to dodge with a {dodge_chance:.2%} chance and {'succeeds' if result else 'fails'}.")
        return result

    def heal(self, amount: int):
        if self.current_hp + amount > self.max_hp:
            self.current_hp = self.max_hp
        else:
            self.current_hp += amount
        # LOGGER.debug(f"Healed {self.name} by {amount} to {self.current_hp} hp")

    def is_alive(self) -> bool:
        return self.current_hp > 0

    def init_attacks(self) -> list[BaseAttack]:
        available_attacks: list[BaseAttack] = []
        for lvl, attacks in self.movepool.items():
            if self.level >= lvl:
                available_attacks.extend(attacks)
        return available_attacks[-6:]  # Return the last 6 attacks (most recent ones)

    def learn_new_attacks(self):
        """
        This function is called after leveling up to check if the monster can learn any new attacks based on its movepool.
        """
        levels = sorted(self.movepool.keys())
        if self.level in levels:
            new_attacks = self.movepool[self.level]
            for attack in new_attacks:
                if len(self.attacks) >= 6:
                    resp: str = input(f"{self.name} can learn {attack.name}. Y for yes, N for no: ")
                    if resp.lower() == "y":
                        print(f"{self.name} already knows 6 attacks. Please choose one to forget:")
                        for idx, atk in enumerate(self.attacks):
                            print(f"{idx + 1}: {atk.name}")
                        try:
                            choice = int(input("Enter the number of the attack to forget (or 0 to cancel): "))
                            if choice == 0:
                                print("Cancelled learning new attack.")
                                continue
                            elif 1 <= choice <= len(self.attacks):
                                forgotten_attack = self.attacks.pop(choice - 1)
                                LOGGER.debug(f"{self.name} forgot {forgotten_attack.name} and learned {attack.name}.")
                                self.attacks.append(attack)
                            else:
                                print("Invalid choice. Skipping learning new attack.")
                        except ValueError:
                            print("Invalid input. Skipping learning new attack.")
                    else:
                        self.attacks.append(attack)
                        LOGGER.debug(f"{self.name} learned {attack.name}.")

    def can_evolve(self) -> bool:
        if self.evolves_to is None:
            return False
        if self.evolution_condition is not None:
            try:
                return bool(self.evolution_condition(self))
            except Exception:
                return False
        if self.evolution_level is not None:
            return self.level >= self.evolution_level
        return False

    def evolve(self) -> "BaseMonster":
        if not self.can_evolve():
            LOGGER.debug(f"{self.name} cannot evolve.")
            return self

        target_cls = self.evolves_to
        if target_cls is None:
            LOGGER.error(f"No target class for evolution of {self.name}")
            return self

        try:
            hp_ratio = (self.current_hp / self.max_hp) if self.max_hp > 0 else 0
            new_mon: BaseMonster = target_cls(level=self.level)
            new_mon.calc_stats()
            new_mon.current_hp = max(1, int(new_mon.max_hp * hp_ratio))
            new_mon.attacks = self.attacks.copy()
            LOGGER.debug(f"{self.name} evolved into {new_mon.name} at level {self.level}")
            return new_mon
        except Exception as exc:
            LOGGER.error(f"Failed to evolve {self.name}: {exc}")
            return self
    
    def _type_multiplier(self, attack_type: str, defender: "BaseMonster") -> float:
        # Minimal type chart. Unlisted interactions default to 1.0.
        chart: dict[str, dict[str, float]] = {
            "Normal": {"Rock": 0.5, "Ghost": 0.0, "Steel": 0.5},
            "Fire": {"Fire": 0.5, "Water": 0.5, "Grass": 2.0, "Ice": 2.0, "Bug": 2.0, "Rock": 0.5, "Dragon": 0.5, "Steel": 2.0},
            "Water": {"Fire": 2.0, "Water": 0.5, "Grass": 0.5, "Ground": 2.0, "Rock": 2.0, "Dragon": 0.5},
            "Electric": {"Water": 2.0, "Electric": 0.5, "Grass": 0.5, "Ground": 0.0, "Flying": 2.0, "Dragon": 0.5},
            "Flying": {"Fighting": 2.0, "Bug": 2.0, "Grass": 2.0, "Rock": 0.5, "Steel": 0.5},
            "Grass": {"Water": 2.0, "Fire": 0.5, "Grass": 0.5, "Poison": 0.5, "Ground": 2.0, "Flying": 0.5, "Bug": 0.5, "Dragon": 0.5, "Steel": 0.5},
        }

        def single_mult(att_t: str, def_t: str) -> float:
            return chart.get(att_t, {}).get(def_t, 1.0)

        mult = single_mult(attack_type, defender.type_primary)
        if getattr(defender, "type_secondary", None):
            mult *= single_mult(attack_type, defender.type_secondary)
        return mult

    def calculate_damage(self, attack: BaseAttack, defender: "BaseMonster", *, critical: bool | None = None) -> int:
        """
        Berechnet den zu verursachenden Schaden näherungsweise nach der Pokémon-Formel.

        Formel (vereinfacht):
        base = (((2 * level) / 5 + 2) * Power * (A / D)) / 50 + 2
        Damage = floor(base * Modifier)
        Modifier = STAB * TypeEffectiveness * Critical * Random(0.85..1.0)
        """
        if attack.power <= 0 or attack.is_status():
            return 0

        level = max(1, getattr(self, "level", 1))
        power = max(1, int(attack.power))

        if attack.is_physical():
            atk = max(1, self.attack)
            dfnse = max(1, defender.defense)
        else:
            atk = max(1, self.sp_attack)
            dfnse = max(1, defender.sp_defense)

        base = (((2 * level) / 5 + 2) * power * (atk / dfnse)) / 50 + 2

        # STAB
        stab = 1.5 if attack.typing in (self.type_primary, getattr(self, "type_secondary", None)) else 1.0

        # Type effectiveness
        type_eff = self._type_multiplier(attack.typing, defender)

        # Critical hit
        if critical is None:
            # ~6.25% standard chance
            is_crit = random.random() < 0.0625
        else:
            is_crit = critical
        crit_mult = 1.5 if is_crit else 1.0

        # Random factor
        rand = random.uniform(0.85, 1.0)

        modifier = stab * type_eff * crit_mult * rand

        dmg = int(base * modifier)

        if is_crit and type_eff == 1.0:
            print(f"{self.name} lands a critical hit with {attack.name} on {defender.name} dealing {dmg} damage!")
        elif not is_crit and type_eff > 1.0:
            print(f"{self.name} uses {attack.name} on {defender.name}. It's super effective and deals {dmg} damage!")
        elif not is_crit and type_eff < 1.0:
            print(f"{self.name} uses {attack.name} on {defender.name}. It's not very effective and deals only {dmg} damage...")
        elif is_crit and type_eff > 1.0:
            print(f"{self.name} lands a super effective critical hit with {attack.name} on {defender.name} dealing {dmg} damage!")
        elif is_crit and type_eff < 1.0:
            print(f"{self.name} lands a critical hit with {attack.name} on {defender.name}, but it's not very effective and deals only {dmg} damage...")
        else:
             print(f"{self.name} uses {attack.name} on {defender.name} dealing {dmg} damage!") 

        return max(1, dmg)
    



  
