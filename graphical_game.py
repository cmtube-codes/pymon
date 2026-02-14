from __future__ import annotations
import json
import random
from dataclasses import dataclass

try:
	import pygame
except ModuleNotFoundError:
	print("Pygame ist nicht installiert. Bitte installiere es mit: pip install pygame")
	raise SystemExit(1)

from Attacks.BaseAttack import BaseAttack, StatusEffect
from Monsters.FireTypes import Charizard
from Monsters.GrassTypes import Venusaur
from Monsters.WaterTypes import Blastoise
from Monsters.BasMon import BaseMonster


WIDTH = 1920
HEIGHT = 1080
FPS = 60

BG_COLOR = (34, 47, 52)
PANEL_COLOR = (22, 30, 34)
CARD_COLOR = (40, 56, 62)
TEXT_COLOR = (245, 247, 250)
MUTED_TEXT = (190, 205, 214)
HP_GREEN = (72, 199, 116)
HP_YELLOW = (241, 196, 15)
HP_RED = (231, 76, 60)
ACCENT = (52, 152, 219)
BUTTON_BG = (56, 78, 88)
BUTTON_HOVER = (73, 101, 115)
BUTTON_DISABLED = (80, 80, 80)


@dataclass
class UIButton:
	rect: pygame.Rect
	label: str
	action: str
	data: int | None = None
	enabled: bool = True


class BattleGame:
	def __init__(self) -> None:
		pygame.init()
		pygame.display.set_caption("Pymon - Graphical Battle MVP")
		self.screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.FULLSCREEN)
		self.clock = pygame.time.Clock()

		self.font = pygame.font.SysFont("arial", 22)
		self.font_small = pygame.font.SysFont("arial", 18)
		self.font_big = pygame.font.SysFont("arial", 30, bold=True)

		self.player_team: list[BaseMonster] = [Venusaur(level=50), Charizard(level=50), Blastoise(level=50)]
		self.enemy_team: list[BaseMonster] = [Charizard(level=50), Blastoise(level=50), Venusaur(level=50)]
		random.shuffle(self.enemy_team)

		self.player_active_idx = self._first_alive_index(self.player_team)
		self.enemy_active_idx = self._first_alive_index(self.enemy_team)

		self.state = "action_menu"
		self.turn_message = "Ein wildes Trainer-Duell beginnt!"
		self.log_lines: list[str] = []
		self.buttons: list[UIButton] = []
		self.hovered_button: int | None = None
		self.running = True
		self.winner: str | None = None

		self.toxic_counter: dict[int, int] = {}
		self._build_buttons()
		self._log("Willkommen bei Pymon Battle (Grafik-MVP).")
		self._log(f"Du schickst {self.player_active.name} ins Feld!")
		self._log(f"Gegner schickt {self.enemy_active.name} ins Feld!")

	@property
	def player_active(self) -> BaseMonster:
		return self.player_team[self.player_active_idx]

	@property
	def enemy_active(self) -> BaseMonster:
		return self.enemy_team[self.enemy_active_idx]

	def _log(self, message: str) -> None:
		self.turn_message = message
		self.log_lines.append(message)
		if len(self.log_lines) > 9:
			self.log_lines.pop(0)

	def _first_alive_index(self, team: list[BaseMonster]) -> int:
		for idx, mon in enumerate(team):
			if mon.is_alive():
				return idx
		return 0

	def _team_defeated(self, team: list[BaseMonster]) -> bool:
		return all(not mon.is_alive() for mon in team)

	def _hp_color(self, ratio: float) -> tuple[int, int, int]:
		if ratio > 0.5:
			return HP_GREEN
		if ratio > 0.2:
			return HP_YELLOW
		return HP_RED

	def _build_buttons(self) -> None:
		config = None
		with open("configurations/battle_button_sizes.json", "r") as f:
			config = json.load(f)
		sizes = config.get(f"{HEIGHT}p")
		atk_menu = sizes.get("attack_menu")
		base_x = atk_menu["base_x"]
		base_y = atk_menu["base_y"]
		btn_w = atk_menu["btn_w"]
		btn_h = atk_menu["btn_h"]
		gap = atk_menu["gap"]

		self.buttons.clear()
		# base_x = WIDTH - 380
		# base_y = HEIGHT - 250
		# btn_w = 340
		# btn_h = 52
		# gap = 10

		if self.state == "action_menu":
			labels = [
				("Angriff", "open_attack", None),
				("Wechseln", "open_swap", None),
				("Fliehen", "flee", None),
			]
			labels.reverse()
			for i, (label, action, data) in enumerate(labels):
				rect = pygame.Rect(base_x, base_y - i * (btn_h + gap), btn_w, btn_h)
				self.buttons.append(UIButton(rect, label, action, data, enabled=True))

		elif self.state == "attack_menu":
			
			for i in range(len(self.player_active.attacks)):
				rect = pygame.Rect(base_x, base_y - i * (btn_h + gap), btn_w, btn_h)
				if i < len(self.player_active.attacks):
					attack = self.player_active.attacks[i]
					label = f"{attack.name} ({attack.typing}, {attack.accuracy}%)"
					self.buttons.append(UIButton(rect, label, "attack", i, enabled=True))
				else:
					self.buttons.append(UIButton(rect, "-", "noop", None, enabled=False))
			back_rect = pygame.Rect(60, HEIGHT - 92, 220, 44)
			self.buttons.append(UIButton(back_rect, "Zurück", "back_action", None, enabled=True))

		elif self.state == "swap_menu":
			shown = 0
			for idx, mon in enumerate(self.player_team):
				if idx == self.player_active_idx:
					continue
				rect = pygame.Rect(base_x, base_y + shown * (btn_h + gap), btn_w, btn_h)
				label = f"{mon.name} Lv.{mon.level} HP {mon.current_hp}/{mon.max_hp}"
				enabled = mon.is_alive()
				self.buttons.append(UIButton(rect, label, "swap", idx, enabled=enabled))
				shown += 1
				if shown == 4:
					break
			back_rect = pygame.Rect(60, HEIGHT - 92, 220, 44)
			self.buttons.append(UIButton(back_rect, "Zurück", "back_action", None, enabled=True))

		elif self.state == "battle_over":
			quit_rect = pygame.Rect(WIDTH // 2 - 110, HEIGHT - 108, 220, 56)
			self.buttons.append(UIButton(quit_rect, "Beenden", "quit", None, enabled=True))

	def _draw_text(self, text: str, x: int, y: int, *, color: tuple[int, int, int] = TEXT_COLOR, big: bool = False) -> None:
		font = self.font_big if big else self.font
		surface = font.render(text, True, color)
		self.screen.blit(surface, (x, y))

	def _draw_hp_bar(self, x: int, y: int, width: int, height: int, current: int, maximum: int) -> None:
		ratio = 0.0 if maximum <= 0 else max(0.0, min(1.0, current / maximum))
		pygame.draw.rect(self.screen, (15, 15, 15), (x, y, width, height), border_radius=6)
		pygame.draw.rect(self.screen, (80, 80, 80), (x + 2, y + 2, width - 4, height - 4), border_radius=6)
		fill_w = int((width - 4) * ratio)
		if fill_w > 0:
			pygame.draw.rect(self.screen, self._hp_color(ratio), (x + 2, y + 2, fill_w, height - 4), border_radius=6)

	def _draw_monster_panel(self, monster: BaseMonster, x: int, y: int, title: str) -> None:
		card = pygame.Rect(x, y, 420, 180)
		pygame.draw.rect(self.screen, CARD_COLOR, card, border_radius=14)
		pygame.draw.rect(self.screen, (70, 95, 106), card, 2, border_radius=14)

		self._draw_text(title, x + 16, y + 12, color=MUTED_TEXT)
		self._draw_text(f"{monster.name}  Lv.{monster.level}", x + 16, y + 44)
		self._draw_text(f"Typ: {monster.type_primary}/{monster.type_secondary}", x + 16, y + 74, color=MUTED_TEXT)

		self._draw_hp_bar(x + 16, y + 112, 280, 24, monster.current_hp, monster.max_hp)
		self._draw_text(f"HP: {monster.current_hp}/{monster.max_hp}", x + 308, y + 110, color=MUTED_TEXT)

		status = monster.status_effect.name if monster.status_effect != StatusEffect.NONE else "OK"
		self._draw_text(f"Status: {status}", x + 16, y + 146, color=MUTED_TEXT)

	def _draw_log(self) -> None:
		log_rect = pygame.Rect(20, HEIGHT - 220, 640, 200)
		pygame.draw.rect(self.screen, PANEL_COLOR, log_rect, border_radius=12)
		pygame.draw.rect(self.screen, (65, 90, 100), log_rect, 2, border_radius=12)

		self._draw_text("Kampf-Log", log_rect.x + 16, log_rect.y + 12, color=ACCENT)
		for i, line in enumerate(self.log_lines[-7:]):
			txt = self.font_small.render(f"- {line}", True, TEXT_COLOR)
			self.screen.blit(txt, (log_rect.x + 16, log_rect.y + 42 + i * 22))

	def _draw_buttons(self) -> None:
		mouse_pos = pygame.mouse.get_pos()
		self.hovered_button = None

		for idx, button in enumerate(self.buttons):
			hovered = button.rect.collidepoint(mouse_pos) and button.enabled
			if hovered:
				self.hovered_button = idx

			color = BUTTON_DISABLED
			if button.enabled:
				color = BUTTON_HOVER if hovered else BUTTON_BG

			pygame.draw.rect(self.screen, color, button.rect, border_radius=10)
			pygame.draw.rect(self.screen, (24, 33, 37), button.rect, 2, border_radius=10)
			label_surface = self.font.render(button.label, True, TEXT_COLOR)
			self.screen.blit(label_surface, (button.rect.x + 12, button.rect.y + 14))

	def _status_can_act(self, monster: BaseMonster, opponent: BaseMonster) -> bool:
		if monster.status_effect == StatusEffect.FREEZE:
			if random.random() < 0.25:
				monster.status_effect = StatusEffect.NONE
				self._log(f"{monster.name} taut auf und kann wieder handeln!")
				return True
			self._log(f"{monster.name} ist eingefroren und kann nicht handeln.")
			return False

		if monster.status_effect == StatusEffect.SLEEP:
			if random.random() < 0.25:
				monster.status_effect = StatusEffect.NONE
				self._log(f"{monster.name} wacht auf!")
				return True
			self._log(f"{monster.name} schläft tief und fest.")
			return False

		if monster.status_effect == StatusEffect.PARALYZE and random.random() < 0.25:
			self._log(f"{monster.name} ist paralysiert und setzt aus.")
			return False

		if monster.status_effect == StatusEffect.CONFUSION:
			if random.random() < 0.25:
				monster.status_effect = StatusEffect.NONE
				self._log(f"{monster.name} ist nicht mehr verwirrt.")
				return True
			if random.random() < 0.5:
				self_damage = max(1, int(monster.max_hp * 0.12))
				monster.take_damage(self_damage)
				self._log(f"{monster.name} verletzt sich selbst in Verwirrung ({self_damage} Schaden).")
				if not monster.is_alive():
					self._log(f"{monster.name} ist kampfunfähig!")
				return False

		return True

	def _apply_end_of_turn_status(self, monster: BaseMonster, opponent: BaseMonster) -> None:
		if not monster.is_alive():
			return

		if monster.status_effect in {StatusEffect.BURN, StatusEffect.POISON}:
			dmg = max(1, int(monster.max_hp * 0.1))
			monster.take_damage(dmg)
			self._log(f"{monster.name} leidet unter {monster.status_effect.name.lower()} ({dmg} Schaden).")

		elif monster.status_effect == StatusEffect.TOXIC:
			key = id(monster)
			self.toxic_counter[key] = self.toxic_counter.get(key, 0) + 1
			stage = self.toxic_counter[key]
			dmg = max(1, int(monster.max_hp * 0.05 * stage))
			monster.take_damage(dmg)
			self._log(f"{monster.name} erleidet toxischen Schaden ({dmg}).")

		elif monster.status_effect == StatusEffect.LEECH_SEED:
			dmg = max(1, int(monster.max_hp * 0.12))
			monster.take_damage(dmg)
			opponent.heal(dmg)
			self._log(f"{monster.name} wird von Egelsamen getroffen ({dmg}); {opponent.name} heilt sich.")

		if not monster.is_alive():
			self._log(f"{monster.name} ist kampfunfähig!")

	def _apply_attack(self, attacker: BaseMonster, defender: BaseMonster, move: BaseAttack) -> None:
		self._log(f"{attacker.name} setzt {move.name} ein!")

		if random.randint(1, 100) > move.accuracy:
			self._log("Der Angriff geht daneben!")
			return

		before_hp = defender.current_hp
		if move.category == "status":
			attacker.attack_status(move, defender)
			self._log(f"Status-Aktion {move.name} trifft.")
		else:
			attacker.attack_enemy(move, defender)
			dmg = max(0, before_hp - defender.current_hp)
			self._log(f"{defender.name} verliert {dmg} HP.")

		if not defender.is_alive():
			self._log(f"{defender.name} ist kampfunfähig!")

	def _next_alive_index(self, team: list[BaseMonster]) -> int | None:
		for idx, mon in enumerate(team):
			if mon.is_alive():
				return idx
		return None

	def _ensure_active_alive(self) -> None:
		if not self.player_active.is_alive():
			nxt = self._next_alive_index(self.player_team)
			if nxt is not None:
				self.player_active_idx = nxt
				self._log(f"Du sendest {self.player_active.name} ein!")

		if not self.enemy_active.is_alive():
			nxt = self._next_alive_index(self.enemy_team)
			if nxt is not None:
				self.enemy_active_idx = nxt
				self._log(f"Gegner sendet {self.enemy_active.name} ein!")

	def _finish_if_battle_over(self) -> bool:
		if self._team_defeated(self.enemy_team):
			self.state = "battle_over"
			self.winner = "player"
			self._log("Sieg! Du hast den gegnerischen Trainer besiegt.")
			self._build_buttons()
			return True
		if self._team_defeated(self.player_team):
			self.state = "battle_over"
			self.winner = "enemy"
			self._log("Niederlage! Dein Team ist kampfunfähig.")
			self._build_buttons()
			return True
		return False

	def _enemy_turn(self) -> None:
		if self._finish_if_battle_over():
			return

		if not self._status_can_act(self.enemy_active, self.player_active):
			return

		if not self.enemy_active.attacks:
			self._log(f"{self.enemy_active.name} hat keine Angriffe.")
			return

		move = random.choice(self.enemy_active.attacks)
		self._apply_attack(self.enemy_active, self.player_active, move)
		self._ensure_active_alive()

	def _resolve_round_attack(self, player_move_idx: int) -> None:
		if player_move_idx >= len(self.player_active.attacks):
			self._log("Ungültige Attacke.")
			return

		player_move = self.player_active.attacks[player_move_idx]
		player_first = self.player_active.speed >= self.enemy_active.speed

		if player_first:
			if self._status_can_act(self.player_active, self.enemy_active):
				self._apply_attack(self.player_active, self.enemy_active, player_move)
			self._ensure_active_alive()
			if self._finish_if_battle_over():
				return
			if self.enemy_active.is_alive():
				self._enemy_turn()
		else:
			self._enemy_turn()
			if self._finish_if_battle_over() or not self.player_active.is_alive():
				return
			if self._status_can_act(self.player_active, self.enemy_active):
				self._apply_attack(self.player_active, self.enemy_active, player_move)

		self._ensure_active_alive()
		if self._finish_if_battle_over():
			return

		self._apply_end_of_turn_status(self.player_active, self.enemy_active)
		self._apply_end_of_turn_status(self.enemy_active, self.player_active)
		self._ensure_active_alive()
		self._finish_if_battle_over()

	def _resolve_swap(self, team_idx: int) -> None:
		if team_idx == self.player_active_idx:
			self._log("Dieses Monster ist bereits aktiv.")
			return
		if not self.player_team[team_idx].is_alive():
			self._log("Kampfunfähige Monster können nicht eingewechselt werden.")
			return

		self.player_active_idx = team_idx
		self._log(f"Du wechselst zu {self.player_active.name}!")

		self._enemy_turn()
		self._apply_end_of_turn_status(self.player_active, self.enemy_active)
		self._apply_end_of_turn_status(self.enemy_active, self.player_active)
		self._ensure_active_alive()
		self._finish_if_battle_over()

	def _handle_action(self, action: str, data: int | None) -> None:
		if self.state == "battle_over":
			if action == "quit":
				self.running = False
			return

		if action == "open_attack":
			self.state = "attack_menu"
		elif action == "open_swap":
			self.state = "swap_menu"
		elif action == "back_action":
			self.state = "action_menu"
		elif action == "flee":
			self.state = "battle_over"
			self.winner = "enemy"
			self._log("Du bist geflohen.")
		elif action == "attack" and data is not None:
			self._resolve_round_attack(data)
			if self.state != "battle_over":
				self.state = "action_menu"
		elif action == "swap" and data is not None:
			self._resolve_swap(data)
			if self.state != "battle_over":
				self.state = "action_menu"

		self._build_buttons()

	def _handle_events(self) -> None:
		for event in pygame.event.get():
			if event.type == pygame.QUIT:
				self.running = False
			elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
				self.running = False
			elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
				for button in self.buttons:
					if button.enabled and button.rect.collidepoint(event.pos):
						self._handle_action(button.action, button.data)
						break

	def _draw(self) -> None:
		self.screen.fill(BG_COLOR)

		title = "Pymon Battle"
		if self.state == "battle_over":
			title = "Sieg!" if self.winner == "player" else "Battle Over"
		self._draw_text(title, 24, 18, big=True)
		self._draw_text(self.turn_message, 24, 58, color=MUTED_TEXT)

		self._draw_monster_panel(self.enemy_active, 40, 120, "Gegner")
		self._draw_monster_panel(self.player_active, 40, 330, "Du")

		self._draw_log()
		self._draw_buttons()

		pygame.display.flip()

	def run(self) -> None:
		while self.running:
			self.clock.tick(FPS)
			self._handle_events()
			self._draw()

		pygame.quit()


def main() -> None:
	game = BattleGame()
	game.run()


if __name__ == "__main__":
	main()
