"""The rules of Cryptid Stack. No drawing or buttons here, so tests can run it."""
import random

import settings

ROWS = 20
LOCK_TIME = 0.5         # how long a landed piece can still slide
LOCK_TIME_FAST = 0.1    # the same, while down is held
LOCK_RESETS = 12        # moving restarts that time, but only this often
CLEAR_TIME = 0.35       # full rows flash this long
CRYPTIDS = ("Bigfoot", "Mothman", "Chupacabra", "Jersey Devil", "Kraken", "Yeti", "Lake Monster")

# Each piece fits in a square box: its size, and the squares it fills.
SHAPES = {
    "I": (4, [(0, 1), (1, 1), (2, 1), (3, 1)]),
    "O": (2, [(0, 0), (1, 0), (0, 1), (1, 1)]),
    "T": (3, [(1, 0), (0, 1), (1, 1), (2, 1)]),
    "S": (3, [(1, 0), (2, 0), (0, 1), (1, 1)]),
    "Z": (3, [(0, 0), (1, 0), (1, 1), (2, 1)]),
    "J": (3, [(0, 0), (0, 1), (1, 1), (2, 1)]),
    "L": (3, [(2, 0), (0, 1), (1, 1), (2, 1)]),
}
# When a turn doesn't fit, try these small moves.
KICKS = [(0, 0), (-1, 0), (1, 0), (0, -1), (-1, -1), (1, -1), (-2, 0), (2, 0), (0, -2)]


class Piece:
    def __init__(self, kind, x, y, cryptid=None):
        self.kind, self.x, self.y = kind, x, y
        self.cryptid = cryptid      # None for a plain block
        self.age = 0.0              # seconds since it came
        self.slide = 0              # which way the Yeti is sliding
        self.trick_time = 0.0       # until the next slide or flap
        self.size, self.shape = SHAPES[kind]

    @property
    def look(self):
        return self.cryptid or self.kind

    @property
    def seen(self):
        """The Mothman flashes in and out."""
        both = settings.MOTHMAN_SEEN + settings.MOTHMAN_GONE
        return self.cryptid != "Mothman" or self.age % both < settings.MOTHMAN_SEEN

    def cells(self, dx=0, dy=0, shape=None):
        return [(self.x + dx + x, self.y + dy + y) for x, y in shape or self.shape]

    def turned(self, way):
        n = self.size - 1
        return [(n - y, x) if way > 0 else (y, n - x) for x, y in self.shape]


class Stacker:
    """One player: their falling piece, their next one and their speed."""

    def __init__(self, number, speed):
        self.number, self.speed = number, speed
        self.bag, self.cryptids, self.turns = [], [], []
        self.piece = None
        self.next = self.draw()
        self.fall = self.landed = 0.0
        self.resets = 0
        self.down_ready = False     # down has to be let go before it works on a new piece

    def draw(self):
        """Returns a shape and a cryptid or None. Each comes once before any comes again."""
        if not self.bag:
            self.bag = random.sample(list(SHAPES), len(SHAPES))
        cryptid, every = None, settings.CRYPTID_ONE_IN
        if every:
            if not self.turns:      # one of the next few, so both players get as many
                self.turns = random.sample([True] + [False] * (every - 1), every)
            if self.turns.pop():
                if not self.cryptids:
                    self.cryptids = random.sample(CRYPTIDS, len(CRYPTIDS))
                cryptid = self.cryptids.pop()
        return self.bag.pop(), cryptid


class Game:
    def __init__(self, compete=False):
        self.compete = compete      # a board for one player, that speeds up with time
        self.columns = settings.COMPETE_COLUMNS if compete else settings.COLUMNS
        self.wide = False           # set once a third player has joined
        self.time = 0.0
        self.grid = [[None] * self.columns for _ in range(ROWS)]    # None or (look, player)
        self.players = {}
        self.score = self.rows = self.team_rows = 0
        self.level = 1
        self.over = False
        self.clearing = []      # full rows that are flashing
        self.clear_left = 0.0
        self.spawn_after = None     # who gets a new piece after the flash
        self.version = 0        # goes up whenever the grid changes
        self.events = []        # what happened, for sounds and messages

    def join(self, number, speed):
        if number == 2:
            self.widen(settings.COLUMNS_FOR_3)
        self.players[number] = Stacker(number, speed)
        self.spawn(self.players[number])

    def widen(self, columns):
        """Make room for a third player. It stays this wide, even if someone leaves."""
        self.wide = True
        for row in self.grid:
            row.extend([None] * (columns - self.columns))
        self.columns = max(columns, self.columns)
        self.version += 1

    def leave(self, number):
        self.players.pop(number, None)

    def spawn(self, player):
        (kind, cryptid), player.next = player.next, player.draw()
        size = SHAPES[kind][0]
        if self.compete or player.number == 2:
            middle = self.columns // 2
        elif self.wide:
            middle = self.columns // 6 if player.number == 0 else self.columns - self.columns // 6
        else:
            middle = self.columns // 4 if player.number == 0 else self.columns - self.columns // 4
        player.piece = Piece(kind, middle - (size + 1) // 2, -1 if kind == "I" else 0, cryptid)
        player.fall = player.landed = 0.0
        player.resets = 0
        player.down_ready = False
        if not self.fits(player.piece.cells()):
            self.end()

    def end(self):
        if not self.over:
            self.over = True
            self.events.append(("over", None))

    def fits(self, cells):
        """Only walls, the floor and landed blocks are solid, not the other piece."""
        return all(0 <= x < self.columns and y < ROWS and (y < 0 or self.grid[y][x] is None)
                   for x, y in cells)

    def moved(self, player):
        if player.landed and player.resets < LOCK_RESETS:
            player.landed = 0.0
            player.resets += 1

    def move(self, number, dx):
        player = self.players[number]
        piece = player.piece
        if self.clearing or self.over:
            return False
        if piece.cryptid == "Yeti":         # keeps going, until pushed back
            if piece.slide == -dx:
                piece.slide = 0
                return False
            piece.slide, piece.trick_time = dx, 0.0
        if not self.fits(piece.cells(dx)):
            return False
        piece.x += dx
        self.moved(player)
        return True

    def rotate(self, number, way=1):
        player = self.players[number]
        if self.clearing or self.over:
            return False
        shape = player.piece.turned(way)
        for dx, dy in KICKS:
            if self.fits(player.piece.cells(dx, dy, shape)):
                player.piece.shape = shape
                player.piece.x += dx
                player.piece.y += dy
                self.moved(player)
                return True
        return False

    def shadow(self, piece):
        """How far down the piece would land."""
        if piece.cryptid == "Lake Monster":     # it dives under blocks, as deep as it fits
            return max((dy for dy in range(ROWS - piece.y) if self.fits(piece.cells(0, dy))), default=0)
        dy = 0
        while self.fits(piece.cells(0, dy + 1)):
            dy += 1
        return dy

    def fall_time(self, player):
        time = settings.START_FALL * settings.FASTER ** (self.level - 1)
        fastest = settings.COMPETE_FASTEST_FALL if self.compete else settings.FASTEST_FALL
        return max(fastest, time * settings.SPEEDS[player.speed][1])

    def update(self, dt, down_held=()):
        """Move time on. down_held has the numbers of the players holding down."""
        if self.over:
            return
        self.time += dt
        if self.compete:
            self.reach_level(1 + int(self.time / settings.COMPETE_LEVEL_SECONDS))
        for player in self.players.values():
            if player.number not in down_held:
                player.down_ready = True
        if self.clearing:
            self.clear_left -= dt
            if self.clear_left <= 0:
                self.remove_rows()
            return
        for player in list(self.players.values()):
            fast = player.number in down_held and player.down_ready
            if not self.falling_trick(player, dt, fast):
                self.drop(player, dt, fast)
            if self.over or self.clearing:
                return

    def drop(self, player, dt, fast):
        piece = player.piece
        if not self.fits(piece.cells(0, 1)):
            player.fall = 0.0
            player.landed += dt
            if player.landed >= (LOCK_TIME_FAST if fast else LOCK_TIME):
                self.lock(player)
            return
        normal = self.fall_time(player)
        time = min(normal, settings.DOWN_FALL) if fast else normal
        player.fall = min(player.fall, time) + dt
        while player.fall >= time and self.fits(piece.cells(0, 1)):
            player.fall -= time
            piece.y += 1
            player.landed = 0.0
            if fast:
                self.score += 1

    def lock(self, player):
        piece = player.piece
        if piece.cryptid == "Lake Monster":
            piece.y += self.shadow(piece)
        cells = piece.cells()
        for x, y in cells:
            if y >= 0:
                self.grid[y][x] = (piece.look, player.number)
        self.landing_trick(piece.cryptid, [(x, y) for x, y in cells if y >= 0])
        self.version += 1
        self.events.append(("land", piece.cryptid))
        full = [y for y in range(ROWS) if all(self.grid[y])]
        if full:
            self.start_clear(full)
        elif any(y < 0 for _, y in cells):
            self.end()
            return
        if full:
            self.spawn_after = player       # the new piece comes when the rows are gone
            return
        self.make_room(player)
        self.spawn(player)

    def start_clear(self, full):
        team = sum(len({owner for _, owner in self.grid[y]}) > 1 for y in full)
        points = settings.ROW_POINTS[min(len(full), len(settings.ROW_POINTS) - 1)]
        self.score += (points + team * settings.TEAM_BONUS) * self.level
        self.rows += len(full)
        self.team_rows += team
        self.clearing, self.clear_left = full, CLEAR_TIME
        self.events.append(("rows", (len(full), team)))

    def remove_rows(self):
        kept = [row for y, row in enumerate(self.grid) if y not in self.clearing]
        self.grid = [[None] * self.columns for _ in self.clearing] + kept
        self.clearing = []
        self.version += 1
        if not self.compete:
            self.reach_level(1 + self.rows // settings.ROWS_PER_LEVEL)
        self.make_room(self.spawn_after)
        if self.spawn_after.number in self.players:
            self.spawn(self.spawn_after)

    def reach_level(self, level):
        if level > self.level:
            self.level = level
            self.events.append(("level", level))

    def falling_trick(self, player, dt, fast):
        """What some cryptids do on the way down. Returns True if the piece has landed."""
        piece = player.piece
        piece.age += dt
        piece.trick_time += dt
        if piece.cryptid == "Bigfoot" and (fast or piece.age >= settings.BIGFOOT_WAIT):
            piece.y += self.shadow(piece)
            self.lock(player)
            return True
        if piece.cryptid == "Yeti" and piece.slide:
            while piece.trick_time >= settings.YETI_SLIDE:
                piece.trick_time -= settings.YETI_SLIDE
                if self.fits(piece.cells(piece.slide)):
                    piece.x += piece.slide
        if piece.cryptid == "Jersey Devil" and piece.trick_time >= settings.DEVIL_FLAP:
            piece.trick_time = 0.0
            way = random.choice((-1, 1))
            if not player.landed and self.fits(piece.cells(way)):
                piece.x += way
        return False

    def landing_trick(self, cryptid, cells):
        """What some cryptids do to the blocks when they land."""
        if cryptid == "Bigfoot":            # squashes the gaps out of his columns
            for x in {x for x, _ in cells}:
                blocks = [row[x] for row in self.grid if row[x]]
                blocks = [None] * (ROWS - len(blocks)) + blocks
                for row, block in zip(self.grid, blocks):
                    row[x] = block
        elif cryptid == "Chupacabra":       # eats blocks it touches, but not from full rows
            near = {(x + dx, y + dy) for x, y in cells for dx, dy in ((-1, 0), (1, 0), (0, 1))}
            food = [(x, y) for x, y in sorted(near - set(cells))
                    if 0 <= x < self.columns and y < ROWS and self.grid[y][x] and not all(self.grid[y])]
            for x, y in random.sample(food, min(settings.BITES, len(food))):
                self.grid[y][x] = None
        elif cryptid == "Kraken":           # its waves slide the rows it lands in
            for y in {y for _, y in cells}:
                way = random.choice((-2, -1, 1, 2))
                self.grid[y] = self.grid[y][way:] + self.grid[y][:way]

    def make_room(self, landed):
        """Blocks can land where the other piece is falling. Lift that piece on top."""
        for player in self.players.values():
            while player is not landed and not self.fits(player.piece.cells()):
                player.piece.y -= 1
