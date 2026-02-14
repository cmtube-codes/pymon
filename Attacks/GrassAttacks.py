from Attacks.BaseAttack import BaseAttack, StatusEffect


VineWhip = BaseAttack(
    name="Vine Whip",
    power=45,
    accuracy=100,
    typing="Grass",
    category="physical"
)

LeechSeed = BaseAttack(
    name="Leech Seed",
    power=0,
    accuracy=90,
    typing="Grass",
    category="status",
    status_effects=[StatusEffect.LEECH_SEED]
)

RazorLeaf = BaseAttack(
    name="Razor Leaf",
    power=55,
    accuracy=95,
    typing="Grass",
    category="physical"
)

SleepPowder = BaseAttack(
    name="Sleep Powder",
    power=0,
    accuracy=75,
    typing="Grass",
    category="status",
    status_effects=[StatusEffect.SLEEP]
)

SeedBomb = BaseAttack(
    name="Seed Bomb",
    power=80,
    accuracy=100,
    typing="Grass",
    category="physical"
)

TakeDown = BaseAttack(
    name="Take Down",
    power=90,
    accuracy=85,
    typing="Normal",
    category="physical"
)

SweetScent = BaseAttack(
    name="Sweet Scent",
    power=0,
    accuracy=100,
    typing="Normal",
    category="status"
)

Synthesis = BaseAttack(
    name="Synthesis",
    power=0,
    accuracy=100,
    typing="Grass",
    category="status"
)

WorrySeed = BaseAttack(
    name="Worry Seed",
    power=0,
    accuracy=100,
    typing="Grass",
    category="status"
)

DoubleEdge = BaseAttack(
    name="Double-Edge",
    power=120,
    accuracy=100,
    typing="Normal",
    category="physical"
)

SolarBeam = BaseAttack(
    name="SolarBeam",
    power=120,
    accuracy=100,
    typing="Grass",
    category="special"
)
