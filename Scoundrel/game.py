from numpy import random as rand
import textwrap

class Card:
	VALID_RANKS = ["2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K", "A"]

	def __init__(self, rank, suit):
		# Set rank first to trigger the setter and validation
		self.rank = str(rank).upper()
		self.suit = suit.lower()
		
		if not self.check_valid():
			raise ValueError(f"Invalid Card: {rank} of {suit}")
			
		self._value = Card.VALID_RANKS.index(self._rank) + 2
		self.used = False

	def suit_map(self):
		suit_map = {
			'c': '\u2663',
			'd': '\u2666',
			'h': '\u2665',
			's': '\u2660'
		}
		return suit_map[self.suit]

	def check_valid(self):
		if self._rank not in Card.VALID_RANKS:
			return False
		if self.suit not in ['c', 'd', 'h', 's']:
			return False
		return True

	@property
	def value(self):
		return int(self._value)
	
	@value.setter
	def value(self, val):
		# Recalculates value based on the current rank
		self._value = Card.VALID_RANKS.index(self._rank) + 2

	@property
	def suit_symbol(self):
		return self.suit_map()
	
	@property
	def rank(self):
		return self._rank
	
	@rank.setter
	def rank(self, value):
		val_str = str(value).upper()
		if val_str not in Card.VALID_RANKS:
			raise ValueError("Invalid rank")
		self._rank = val_str

	def display_large(self):
		# ANSI Color Codes
		RED = "\033[31m"
		BLUE = "\033[34m"
		RESET = "\033[0m"
		
		# Assign color based on suit (Red for Hearts/Diamonds, Blue for Spades/Clubs)
		if self.suit in ['h', 'd']:
			c = RED
		else:
			c = BLUE
		res = RESET

		# Large ASCII Art (Using raw strings r"" to avoid SyntaxWarnings)
		suit_art_map = {
			's': [r"    .    ", r"   / \   ", r"  (   )  ", r" (     ) ", r"  /__|__ "],
			'h': [r"  _   _  ", r" ( \ / ) ", r"  \ V /  ", r"   \ /   ", r"    v    "],
			'd': [r"    ^    ", r"   / \   ", r"  /   \  ", r"   \ /   ", r"    v    "],
			'c': [r"    _    ", r"   ( )   ", r"  (_+_)  ", r"    |    ", r"         "]
		}
		
		art = suit_art_map[self.suit]
		s = self.suit_symbol
		r = self.rank

		# Spacing logic to keep the right border pipe (|) aligned
		# Total internal width is 21 characters
		sp_r = " " * (21 - len(r))
		sp_s = " " * 20 

		# textwrap.dedent strips the leading tabs from the output
		card_layout = textwrap.dedent(f"""
			+-----------------------+
			| {c}{r}{sp_r}{res} |
			| {c}{s}{sp_s}{res} |
			|                       |
			|       {c}{art[0]}{res}       |
			|       {c}{art[1]}{res}       |
			|       {c}{art[2]}{res}       |
			|       {c}{art[3]}{res}       |
			|       {c}{art[4]}{res}       |
			|                       |
			| {c}{sp_s}{s}{res} |
			| {c}{sp_r}{r}{res} |
			+-----------------------+
		""").strip()
		
		print(card_layout)

	def __eq__(self, other):
		if not isinstance(other, Card):
			return False
		return self.rank == other.rank and self.suit == other.suit

	def __str__(self):
		return f"{self.rank:>2} {self.suit_symbol}"
	
	def __repr__(self):
		return str(self)

	def __format__(self, format_spec):
		text = str(self)                      # single source of truth
		formatted = format(text, format_spec)

		if self.suit in ['h', 'd']:
			return f"\033[31m{formatted}\033[0m"
		elif self.suit in ['s', 'c']:
			return f"\033[34m{formatted}\033[0m"

		return formatted


class Deck:
	RANKS = ["2","3","4","5","6","7","8","9","10",
			"J","Q","K","A"]
	SUITS = ['c', 'd', 'h', 's']
	
	def __init__(self, seed=69):
		self.rng = rand.default_rng(seed)
		self.cards = []
		for suit in self.SUITS:
			for rank in self.RANKS:
				self.cards.append(Card(rank, suit))
		return 

	def shuffle(self):
		return self.rng.shuffle(self.cards)

	def draw(self, n=1):
		return [self.cards.pop() for _ in range(n)]
	
	def replace(self, cards, shuffle=False):
		if shuffle:
			self.rng.shuffle(cards)
		self.cards = cards + self.cards
		return self.cards
	
	@property
	def remaining(self):
		return len(self.cards)
		
	def __len__(self):
		return len(self.cards)

	def remove(self, cards):
		print(self.cards[:3])
		for card in cards:
			if type(card) is str:
				card = Card(card[0], card[1])
			self.cards.remove(card)
		return self.cards
	

class Scoundrel:
	def __init__(self):
		self.deck = Deck()
		print(len(self.deck))
		self.deck.remove(['Jh','Qh','Kh','Ah','Jd','Qd','Kd','Ad'])
		self.deck.shuffle()
		self.valid_actions = [i+1 for i in range(5)]
		return

	def update_deck(self):
		new_cards = [card for card in self.table.values() if not card.used]
		new_cards += self.deck.draw(3)
		self.table = {i+1: card for i, card in enumerate(new_cards)}
		return

	def reset_valid_actions(self):
		self.valid_actions = [i+1 for i in range(5)]
		return
	
	def is_monster(self,card):
		return card.suit in ['c','s']
	
	def is_weapon(self,card):
		return card.suit == 'd'

	def is_healing(self,card):
		return card.suit == 'h'

	def is_dead(self):
		return self.health > 0
	
	def is_won(self):
		return self.health > 0 and (len(self.deck) + len(self.valid_actions)) < 4

	def has_weapon(self):
		if self.weapon > 0:
			return True
		return False
	
	def start_game(self):
		self.table = {i+1: card for i, card in enumerate(self.deck.draw(4))}
		self.can_skip = True
		self.can_heal = True
		self.disacrd_pile = []
		self.curr_discard = []

		self.health = 20
		self.weapon = 0
		self.weapon_life = 100
		return

	def print_state(self):
		print("Health: {0:>10} | Weapon: {1:>15} | Weapon Life: {2:>10}".format(self.health, self.weapon, self.weapon_life))
		print("Table : {0:>10s} | {1:>10s} | {2:>10s} | {3:>10s}".format(*self.table.values()))
		return
	
	def print_intro(self):
		print(textwrap.dedent(r"""
			_____                                                                                           _____ 
			( ___ )                                                                                         ( ___ )
			|   |~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~|   | 
			|   |  @@@@@@   @@@@@@@   @@@@@@   @@@  @@@  @@@  @@@  @@@@@@@   @@@@@@@   @@@@@@@@  @@@       |   | 
			|   | @@@@@@@   @@@@@@@@  @@@@@@@@  @@@  @@@  @@@@ @@@  @@@@@@@@  @@@@@@@@  @@@@@@@@  @@@       |   | 
			|   | !@@       !@@       @@!  @@@  @@!  @@@  @@!@!@@@  @@!  @@@  @@!  @@@  @@!       @@!       |   | 
			|   | !@!       !@!       !@!  @!@  !@!  @!@  !@!!@!@!  !@!  @!@  !@!  @!@  !@!       !@!       |   | 
			|   | !!@@!!    !@!       @!@  !@!  @!@  !@!  @!@ !!@!  @!@  !@!  @!@!!@!    @!!!:!    @!!       |   | 
			|   |  !!@!!!   !!!       !@!  !!!  !@!  !!!  !@!  !!!  !@!  !!!  !!@!@!     !!!!!:    !!!       |   | 
			|   |      !:!  :!!       !!:  !!!  !!:  !!!  !!:  !!!  !!:  !!!  !!: :!!    !!:       !!:       |   | 
			|   |     !:!   :!:        :!:  !:!  :!:  !:!  :!:  !:!  :!:  !:!  :!:  !:!  :!:        :!:      |   | 
			|   | :::: ::    ::: :::  ::::: ::  ::::: ::   ::   ::   :::: ::  ::   :::   :: ::::   :: ::::  |   | 
			|   | :: : :     :: :: :    : :  :    : :  :   ::    :   :: :  :    :   : :  : :: ::    : :: : :  |   | 
			|___|~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~|___| 
			(_____)                                                                                         (_____)
		""").strip())
		print("\n\n\n")
		return

	def you_win(self):
		print(textwrap.dedent(r"""
			▄██   ▄    ▄██████▄   ███    █▄         ▄█     █▄   ▄█  ███▄▄▄▄   
			███   ██▄ ███    ███ ███    ███       ███     ███ ███  ███▀▀▀██▄ 
			███▄▄▄███ ███    ███ ███    ███       ███     ███ ███▌ ███   ███ 
			▀▀▀▀▀▀███ ███    ███ ███    ███       ███     ███ ███▌ ███   ███ 
			▄██   ███ ███    ███ ███    ███       ███     ███ ███▌ ███   ███ 
			███   ███ ███    ███ ███    ███       ███     ███ ███  ███   ███ 
			███   ███ ███    ███ ███    ███       ███ ▄█▄ ███ ███  ███   ███ 
			▀█████▀   ▀██████▀  ████████▀         ▀███▀███▀  █▀    ▀█   █▀  
		""").strip())
		return

	def gameover(self):
		print(textwrap.dedent(r"""
								...
							;::::;
						;::::; :;
						;:::::'   :;
						;:::::;     ;.
					,:::::'       ;           OOO\
					::::::;       ;          OOOOO\
					;:::::;       ;         OOOOOOOO
					,;::::::;     ;'         / OOOOOOO
					;:::::::::`. ,,,;.        /  / DOOOOOO
				.';:::::::::::::::::;,     /  /     DOOOO
				,::::::;::::::;;;;::::;,   /  /        DOOO
				;`::::::`'::::::;;;::::: ,#/  /          DOOO
				:`:::::::`;::::::;;::: ;::#  /            DOOO
				::`:::::::`;:::::::: ;::::# /              DOO
				:`:::::::`;:::::: ;::::::#/                DOO
				:::`:::::::`;; ;:::::::::##                OO
				::::`:::::::`;::::::::;:::#                OO
				`:::::`::::::::::::;'`:;::#                O
				`:::::`::::::::;' /  / `:#
				::::::`:::::;'  /  /   `#

			▓██   ██▓ ▒█████   █    ██    ▓█████▄  ██▓▓█████ ▓█████▄ 
			▒██  ██▒▒██▒  ██▒ ██  ▓██▒   ▒██▀ ██▌▓██▒▓█   ▀ ▒██▀ ██▌
			▒██ ██░▒██░  ██▒▓██  ▒██░   ░██   █▌▒██▒▒███   ░██   █▌
			░ ▐██▓░▒██   ██░▓▓█  ░██░   ░▓█▄   ▌░██░▒▓█  ▄ ░▓█▄   ▌
			░ ██▒▓░░ ████▓▒░▒▒█████▓    ░▒████▓ ░██░░▒████▒░▒████▓ 
			██▒▒▒ ░ ▒░▒░▒░ ░▒▓▒ ▒ ▒     ▒▒▓  ▒ ░▓  ░░ ▒░ ░ ▒▒▓  ▒ 
			▓██ ░▒░   ░ ▒ ▒░ ░░▒░ ░ ░     ░ ▒  ▒  ▒ ░ ░ ░  ░ ░ ▒  ▒ 
			▒ ▒ ░░   ░ ░ ░ ▒   ░░░ ░ ░     ░ ░  ░  ▒ ░   ░    ░ ░  ░ 
			░ ░        ░ ░     ░           ░     ░     ░  ░   ░    
			░ ░                          ░           ░        ░      
		""").strip())
		return
	
	def actions_left(self):
		return len([card for card in self.table.values() if not card.used])

	def print_options(self):
		print("Options:")
		for n, card in self.table.items():
			if card.used:
				print(f"\033[2m{n}. {card}\033[0m")
			else:
				print(f"{n}. {card}")
		print()
		if 5 in self.valid_actions:
			print(f"{5}. Skip")
		else:
			print(f"\033[2m{5}. Skip\033[0m")
		return 
	
	def action(self, action):
		if not action.isnumeric() or int(action) not in self.valid_actions:
			print("Invalid input")
			return False
		action = int(action)
		
		self.valid_actions.remove(action)
		
		if action == 5:
			self.deck.replace(list(self.table.values()), shuffle=True)
			self.table = {i+1: card for i, card in enumerate(self.deck.draw(4))}
			self.valid_actions = [i+1 for i in range(len(self.table))]
			return
		if 5 in self.valid_actions:
			self.valid_actions.remove(5)
		self.table[action].used = True
		if self.is_monster(self.table[action]):
			if self.has_weapon() and self.weapon_life > self.table[action].value:
				return self.table[action].value
			else:
				self.health -= self.table[action].value
			return

		elif self.is_weapon(self.table[action]):
			self.weapon = self.table[action].value
			self.weapon_life = 100
			return

		elif self.is_healing(self.table[action]):
			if self.can_heal:
				self.can_heal = False
				self.health += self.table[action].value
				self.health = min(self.health, 20)
			return
		return

	def get_weapon_action(self, monster, inp):
		if inp not in ['h','','w']:
			print("Invalid input")
			return monster

		if inp in ['w', '']:
			self.health -= max(0, monster - self.weapon)
			self.weapon_life = monster
		else:
			self.health -= monster
		return

def main():
	game = Scoundrel()
	game.start_game()
	game.print_intro()
	print()
	input('Press ENTER to begin!!!')
	
	while len(game.deck) > 3:
		game.reset_valid_actions()
		print('######################################################')
		while game.actions_left() > 1:
			game.print_state()
			game.print_options()
			game.table[1].display_large()
			while True:
				action = input("What do you do?  :  ")
				flag = game.action(action)

				while flag is not None:
					if flag is False:
						action = input("What do you do?  :  ")
						flag = game.action(action)
					else:
						action = input("Do you want to use Weapon or take the hit? ([w]/h)  :  ")
						flag = game.get_weapon_action(flag, action)

				break

		if game.is_dead():
			game.gameover()
		else:
			if game.is_won():
				break
			game.update_deck()
	
	game.you_win()
	game.print_state()
	return

if __name__ == '__main__':
	main()
	