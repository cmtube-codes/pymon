from Monsters.BasMon import BaseMonster 
from Attacks import *


class Squirtle(BaseMonster):
    def __init__(self, level: int = 1):
        self.movepool = {
            1: [Tackle, TailWhip],
            7: [WaterGun],
            # 10: [Withdraw],
            # 16: [Bubble],
            # 19: [Bite],
            # 25: [WaterPulse],
            # 28: [RapidSpin],
            # 34: [Protect],
            # 37: [RainDance],
            # 43: [HydroPump]
        }
        self.evolves_to = Wartortle
        self.evolution_level = 16
        super().__init__(
            name="Squirtle",
            type_primary="Water",
            hp=44,
            attack=48,
            defense=65,
            sp_attack=50,
            sp_defense=64,
            speed=43, 
            level=level
        )


class Wartortle(BaseMonster):
    def __init__(self, level: int = 1):
        self.movepool = {
            1: [Tackle, TailWhip],
            7: [WaterGun],
            # 10: [Withdraw],
            16: [Bubble],
            # 19: [Bite],
            # 25: [WaterPulse],
            # 28: [RapidSpin],
            # 34: [Protect],
            # 37: [RainDance],
            # 43: [HydroPump]
        }
        self.evolves_to = Blastoise
        self.evolution_level = 36
        super().__init__(
            name="Wartortle",
            type_primary="Water",
            hp=59,
            attack=63,
            defense=80,
            sp_attack=65,
            sp_defense=80,
            speed=58,
            level=level
        )





class Blastoise(BaseMonster):
    def __init__(self, level: int = 1):
        self.movepool = {
            1: [Tackle, TailWhip],
            7: [WaterGun],
            16: [Bubble],
            25: [WaterTail],
            43: [Squirt]
        }

        super().__init__(
            name="Blastoise",
            type_primary="Water",
            hp=79,
            attack=83,
            defense=100,
            sp_attack=85,
            sp_defense=105,
            speed=78,
            level=level
        )
