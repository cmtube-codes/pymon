from Attacks.BaseAttack import BaseAttack, StatusEffect

Scratch: BaseAttack = BaseAttack(
    name = "Scratch",
    power = 40,
    accuracy = 100,
    typing = "Normal",
    category = "physical"   
)

Tackle = BaseAttack(
    name = "Tackle",
    power = 50,
    accuracy = 100,
    typing = "Normal",
    category = "physical"
)

TailWhip = BaseAttack(
    name = "Tail Whip",
    power = 0,
    accuracy = 100,
    typing = "Normal",
    category = "status",
    status_effects = [StatusEffect.LWR_ENEMY_DEFENSE]
)

Growl = BaseAttack(
    name = "Growl",
    power = 0,
    accuracy = 100,
    typing = "Normal",
    category = "status",
    status_effects = [StatusEffect.LWR_ENEMY_ATTACK]
)