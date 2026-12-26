"""Numbers you can change to make the game easier, harder or sillier."""

COLUMNS = 16            # how wide the shared board is (10 to 18)
ROWS_PER_LEVEL = 6      # clear this many rows to go up a level

START_FALL = 0.80       # seconds for a piece to fall one square on level 1
FASTER = 0.86           # each level multiplies the time by this
FASTEST_FALL = 0.10     # it never gets quicker than this

DOWN_FALL = 0.04           # seconds for each square while down is held

# Each player picks one of these. A bigger number falls slower.
SPEEDS = [("Slow", 1.8), ("Normal", 1.0), ("Fast", 0.6)]

ROW_POINTS = [0, 100, 300, 500, 800]    # for 0, 1, 2, 3 or 4 rows at once
TEAM_BONUS = 50         # extra for each row that both players helped fill

# Compete: each player has a board, and the last one still stacking wins.
COMPETE_COLUMNS = 10            # how wide each board is (6 to 10)
COMPETE_LEVEL_SECONDS = 20      # both boards speed up this often
COMPETE_FASTEST_FALL = 0.04     # quicker than the team game, so it always ends

# Cryptids drop by to mess things up.
VISITS = True                   # False for a quiet forest
VISIT_EVERY = (25, 40)          # seconds between visits, at least and at most
VISIT_WARNING = 2.5             # seconds of warning first
DARK_SECONDS = 7                # Mothman turns the lights out
WIND_SECONDS = 5                # the Jersey Devil's wings blow pieces sideways
BITES = 4                       # squares the Chupacabra eats
