from Monsters.BasMon import BaseMonster
from Attacks import *


class Bulbasaur(BaseMonster):
    def __init__(self, level: int = 1):
        self.movepool = {
            1: [Tackle, Growl],
            3: [VineWhip],
            7: [LeechSeed],
            9: [RazorLeaf],
            13: [SleepPowder],
            15: [SeedBomb],
            19: [TakeDown],
            21: [SweetScent],
            25: [Synthesis],
            27: [WorrySeed],
            31: [DoubleEdge],
            33: [SolarBeam]
        }
        self.evolves_to = Ivysaur
        self.evolution_level = 16
        
        super().__init__(
            name="Bulbasaur",
            type_primary="Grass",
            type_secondary="Poison",
            hp=45,
            attack=49,
            defense=49,
            sp_attack=65,
            sp_defense=65,
            speed=45,
            level=level
        )

class Ivysaur(BaseMonster):
    def __init__(self, level: int = 1):
        self.movepool = {
            1: [Tackle, Growl],
            3: [VineWhip],
            7: [LeechSeed],
            9: [RazorLeaf],
            13: [SleepPowder],
            15: [SeedBomb],
            19: [TakeDown],
            21: [SweetScent],
            25: [Synthesis],
            27: [WorrySeed],
            31: [DoubleEdge],
            33: [SolarBeam]
        }

        self.evolves_to = Venusaur
        self.evolution_level = 32

        super().__init__(
            name="Ivysaur",
            type_primary="Grass",
            type_secondary="Poison",
            hp=60,
            attack=62,
            defense=63,
            sp_attack=80,
            sp_defense=80,
            speed=60,
            level=level
        )

class Venusaur(BaseMonster):
    def __init__(self, level: int = 1):
        self.movepool = {
            1: [Tackle, Growl],
            3: [VineWhip],
            7: [LeechSeed],
            9: [RazorLeaf],
            15: [SeedBomb],
            25: [Synthesis],
            31: [DoubleEdge],
            33: [SolarBeam]
        }

        super().__init__(
            name="Venusaur",
            type_primary="Grass",
            type_secondary="Poison",
            hp=80,
            attack=82,
            defense=83,
            sp_attack=100,
            sp_defense=100,
            speed=80,
            level=level
        )
