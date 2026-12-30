"""Numbers you can change to make the game easier, harder or sillier."""

COLUMNS = 16            # how wide the shared board is (10 to 18)
COLUMNS_FOR_3 = 21      # the same, with three players (COLUMNS to 21)
ROWS_PER_LEVEL = 6      # clear this many rows to go up a level

START_FALL = 0.80       # seconds for a piece to fall one square on level 1
FASTER = 0.86           # each level multiplies the time by this
FASTEST_FALL = 0.10     # it never gets quicker than this

DOWN_FALL = 0.04        # seconds for each square while down is held

# Each player picks one of these. A bigger number falls slower.
SPEEDS = [("Slow", 1.8), ("Normal", 1.0), ("Fast", 0.6)]

ROW_POINTS = [0, 100, 300, 500, 800]    # for 0, 1, 2, 3 or 4 rows at once
TEAM_BONUS = 50         # extra for each row that two or more players helped fill

# Compete: each player has a board, and the last one still stacking wins.
COMPETE_COLUMNS = 10            # how wide each board is (6 to 10)
COMPETE_LEVEL_SECONDS = 20      # both boards speed up this often
COMPETE_FASTEST_FALL = 0.04     # quicker than the team game, so it always ends

# Most pieces are plain blocks. Now and then one is a cryptid, and does its own thing.
CRYPTID_ONE_IN = 5      # one of every 5 pieces (1 is all of them, 0 is none)
MOTHMAN_SEEN = 0.9      # seconds the Mothman can be seen...
MOTHMAN_GONE = 0.7      # ...and can't
BIGFOOT_WAIT = 2.5      # seconds to aim before Bigfoot drops
YETI_SLIDE = 0.09       # seconds for each square the Yeti slides
DEVIL_FLAP = 0.8        # seconds between the Jersey Devil's flaps
BITES = 3               # blocks the Chupacabra eats
