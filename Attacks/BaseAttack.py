from enum import Enum

class StatusEffect(Enum):
    NONE = 0 
    BURN = 1 # Applies burn status, which damages the target at the end of each turn and halves their physical attack power
    FREEZE = 2 # Applies freeze status, which prevents the target from acting
    PARALYZE = 3 # Applies paralyze status, which may prevent the target from acting and halves their speed
    POISON = 4 # Applies poison status, which damages the target at the end of each turn
    TOXIC = 5 # Applies toxic status, which damages the target at the end of each turn and increases in damage each turn
    SLEEP = 6 # Applies sleep status, which prevents the target from acting for a few turns
    CONFUSION = 7 # Applies confusion status, which may cause the target to hurt itself in confusion instead of attacking
    LEECH_SEED = 8 # Applies leech seed status, which damages the target at the end of each turn and heals the user



    LWR_ENEMY_DEFENSE = 20 # Lowers the target's defense by 1 stage
    LWR_ENEMY_ATTACK = 21 # Lowers the target's attack by 1 stage
    LWR_ENEMY_SPEED = 22 # Lowers the target's speed by 1 stage
    LWR_ENEMY_SP_ATTACK = 23 # Lowers the target's special attack by 1 stage
    LWR_ENEMY_SP_DEFENSE = 24 # Lowers the target's special defense by 1 stage
    BST_OWN_DEFENSE = 25  # Boosts the target's defense by 1 stage
    BST_OWN_ATTACK = 26 # Boosts the target's attack by 1 stage
    BST_OWN_SPEED = 27 # Boosts the target's speed by 1 stage
    BST_OWN_SP_ATTACK = 28 # Boosts the target's special attack by 1 stage
    BST_OWN_SP_DEFENSE = 29 # Boosts the target's special defense by 1 stage




class  BaseAttack:
    name: str
    power: int
    accuracy: int
    typing: str
    category: str  # "physical" or "special" or "status"    
    status_effects: list[StatusEffect] = []

    def __init__(self, name: str, power: int, accuracy: int, typing: str, category: str, status_effects: list[StatusEffect] | None = None) -> None:
        self.name = name
        self.power = power
        self.accuracy = accuracy
        self.typing = typing
        self.category = category
        self.status_effects = status_effects if status_effects is not None else []

    def is_physical(self) -> bool:
        return self.category == "physical"
    
    def is_special(self) -> bool:
        return self.category == "special"
    
    def is_status(self) -> bool:
        return self.category == "status"
    