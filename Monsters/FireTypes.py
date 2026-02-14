from Monsters.BasMon import BaseMonster
from Attacks import *

class Charmander(BaseMonster):
    def __init__(self, level: int = 1):
         
        self.movepool = {
            1: [Scratch, Growl],
            7: [Ember],
            # 10: [Smokescreen],
            # 16: [DragonRage],
            # 19: [ScaryFace],
            25: [FireFang],
            # 28: [FlameBurst],
            # 34: [Slash],
            # 37: [Flamethrower],
            # 43: [FireSpin],
            46: [Inferno]
        }
        self.evolves_to = Charmeleon
        self.evolution_level = 16
        
        super().__init__(
            name="Charmander",
            type_primary="Fire",
            hp=39,
            attack=52,
            defense=43,
            sp_attack=60,
            sp_defense=50,
            speed=65,
            level=level
        )
       

class Charmeleon(BaseMonster):
    def __init__(self, level: int = 1):
        self.movepool = {
            1: [Scratch, Growl],
            7: [Ember],
            25: [FireFang],
            34: [FlameThrower],
            46: [Inferno]
        }

        self.evolves_to = Charizard
        self.evolution_level = 36

        super().__init__(
            name="Charmeleon",
            type_primary="Fire",
            hp=58,
            attack=64,
            defense=58,
            sp_attack=80,
            sp_defense=65,
            speed=80,
            level=level
        )


class Charizard(BaseMonster):
    def __init__(self, level: int = 1):
        self.movepool = {
            1: [Scratch, Growl],
            7: [Ember],
            25: [FireFang],
            34: [FlameThrower],
            46: [Inferno],
            50: [BlazingPunch]
        }

        super().__init__(
            name="Charizard",
            type_primary="Fire",
            type_secondary="Flying",
            hp=78,
            attack=84,
            defense=78,
            sp_attack=109,
            sp_defense=85,
            speed=100,
            level=level
        )

