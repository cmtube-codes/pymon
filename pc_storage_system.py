from Monsters.BasMon import BaseMonster
from Monsters import *
from Attacks.BaseAttack import BaseAttack

# class parameters
initialize_box_count = 10
max_box_capacity = 30


class PCBox:
    def __init__(self, number: int, name: str | None = None):
        self.box_number: int = number
        self.box_name = name if name is not None else f"Box {self.box_number}"
        self.storage: list[BaseMonster] = []

    def list_monsters(self):
        if len(self.storage) != 0:
            print(f"Monsters in {self.box_name}:")
            for idx, monster in enumerate(self.storage):
                print(f"{idx + 1}. {monster.name} (Level {monster.level})")

    def add_monster(self, monster: BaseMonster) -> bool:
        if len(self.storage) < max_box_capacity:
            self.storage.append(monster)
            return True
        else:
            print(f"{self.box_name} is full! Cannot add more monsters.")
            return False

    def take_monster(self, index: int) -> BaseMonster | None:
        if 0 <= index < len(self.storage):
            tmp_monster = self.storage[index]
            self.storage.pop(index)
            return tmp_monster
        else:
            print(f"Invalid index. Please provide a number between 0 and {len(self.storage) - 1}.")
            return None

    def swap_monsters(self, party_monster: BaseMonster, box_monster: BaseMonster):
        if box_monster in self.storage:


            self.storage.remove(box_monster)
            self.storage.append(party_monster)
            print(f"Swapped {party_monster.name} with {box_monster.name} in {self.box_name}.")


class PCStorageSystem:
    def __init__(self):
        self.boxes: list[PCBox] = [PCBox(i + 1) for i in range(initialize_box_count)]
        self.last_accessed_box: PCBox = self.boxes[0]

    def get_box(self, box_number: int) -> PCBox | None:
        if 1 <= box_number <= len(self.boxes):
            self.last_accessed_box = self.boxes[box_number - 1]
            return self.boxes[box_number - 1]
        else:
            print(f"Box number {box_number} is out of range.")
            return None
        
    def add_box(self, name: str | None = None):
        new_box_number = len(self.boxes) + 1
        new_box = PCBox(new_box_number, name)
        self.boxes.append(new_box)
        print(f"Added new box: {new_box.box_name} (Box {new_box.box_number}).")

        
    def add_to_selected_box(self, monster: BaseMonster):
        if self.last_accessed_box.add_monster(monster):
            print(f"{monster.name} has been added to {self.last_accessed_box.box_name}.")
        else:
            if not self.last_accessed_box.box_number == len(self.boxes):
                self.get_box(self.last_accessed_box.box_number + 1)
                self.add_to_selected_box(monster)
            else:
                self.add_box()
                self.get_box(len(self.boxes))
                self.add_to_selected_box(monster)
            

if __name__ == "__main__":
    pc_system = PCStorageSystem()

    # Example usage
    bulbasaur = Bulbasaur()
    charmander = Charmander()
    squirtle = Squirtle()
    ivysaur = Ivysaur()
    wartortle = Wartortle()
    charmeleon = Charmeleon()
    venusaur = Venusaur()
    blastoise = Blastoise()
    charizard = Charizard()

    pc_system.add_to_selected_box(bulbasaur)
    pc_system.add_to_selected_box(charmander)
    pc_system.add_to_selected_box(squirtle)
    pc_system.add_to_selected_box(ivysaur)
    pc_system.add_to_selected_box(wartortle)
    pc_system.add_to_selected_box(charmeleon)
    pc_system.add_to_selected_box(venusaur)
    pc_system.add_to_selected_box(blastoise)
    pc_system.add_to_selected_box(charizard)
