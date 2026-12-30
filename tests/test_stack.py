"""python3 -m unittest discover -s tests   (from the game's folder)"""
import random
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
import settings  # noqa: E402
from stack import CRYPTIDS, ROWS, Game, Piece, Stacker  # noqa: E402


def two_players():
    game = Game()
    game.join(0, 1)
    game.join(1, 1)
    return game


class Rules(unittest.TestCase):
    def test_both_reach_the_whole_board(self):
        game = two_players()
        for number, step in ((0, 1), (1, -1)):
            game.players[number].piece = Piece("O", 7, 5)
            while game.move(number, step):
                pass
        self.assertEqual(game.players[0].piece.x, game.columns - 2)
        self.assertEqual(game.players[1].piece.x, 0)

    def test_falling_pieces_pass_through_each_other(self):
        game = two_players()
        game.players[0].piece = Piece("O", 5, 5)
        game.players[1].piece = Piece("O", 6, 5)
        self.assertTrue(game.move(0, 1))

    def test_other_piece_ends_up_on_top(self):
        game = two_players()
        game.players[0].piece = Piece("O", 5, ROWS - 2)
        game.players[1].piece = Piece("O", 5, ROWS - 2)
        game.lock(game.players[0])
        self.assertEqual(game.players[1].piece.y, ROWS - 4)

    def test_third_player_can_join_late(self):
        game = two_players()
        game.grid[-1] = [("T", 0)] * (game.columns - 1) + [None]
        game.join(2, 1)
        self.assertEqual({len(row) for row in game.grid}, {settings.COLUMNS_FOR_3})
        self.assertEqual(game.grid[-1][0], ("T", 0))
        game.leave(2)
        game.join(2, 1)
        self.assertEqual({len(row) for row in game.grid}, {settings.COLUMNS_FOR_3})

    def test_three_start_apart(self):
        for _ in range(50):
            game = Game()
            for number in (2, 0, 1):
                game.join(number, 1)
            for number in (0, 1):       # who joined before the board grew
                game.spawn(game.players[number])
            cells = [set(game.players[n].piece.cells()) for n in range(3)]
            self.assertEqual(len(set.union(*cells)), 12)

    def test_team_row(self):
        game = two_players()
        game.grid[-1] = [None] * 2 + [("T", 1)] * (game.columns - 2)
        game.grid[-3][9] = ("I", 1)
        game.players[0].piece = Piece("O", 0, ROWS - 2)
        game.lock(game.players[0])
        self.assertEqual((game.rows, game.team_rows), (1, 1))
        self.assertEqual(game.score, settings.ROW_POINTS[1] + settings.TEAM_BONUS)
        game.update(1)
        self.assertEqual(game.grid[-2][9], ("I", 1))
        self.assertEqual(game.grid[-1][:3], [("O", 0), ("O", 0), None])

    def test_down_is_faster_but_waits_for_a_new_press(self):
        game = two_players()
        for number, x in ((0, 3), (1, 10)):     # plain ones, because Bigfoot drops at once
            game.players[number].piece = Piece("T", x, 0)
        for _ in range(12):
            game.update(1 / 60, {0})
        self.assertLessEqual(game.players[0].piece.y, 0)    # down was never let go
        game.update(1 / 60)
        for _ in range(12):
            game.update(1 / 60, {0})
        self.assertGreaterEqual(game.players[0].piece.y, 3)
        self.assertLessEqual(game.players[1].piece.y, 0)

    def test_compete_speeds_up_with_time(self):
        game = Game(compete=True)
        game.join(1, 1)
        self.assertEqual(game.players[1].piece.x, game.columns // 2 - (game.players[1].piece.size + 1) // 2)
        slow = game.fall_time(game.players[1])
        game.time = settings.COMPETE_LEVEL_SECONDS
        game.update(0.01)
        self.assertEqual(game.level, 2)
        self.assertLess(game.fall_time(game.players[1]), slow)

    def test_compete_ends_when_nobody_moves(self):
        game = Game(compete=True)
        game.join(0, 1)
        for _ in range(60 * 600):
            game.update(1 / 60)
        self.assertTrue(game.over)
        self.assertLess(game.time, 300)

    def test_one_in_five_is_a_cryptid(self):
        player = Stacker(0, 1)
        player.turns, player.cryptids = [], []      # forget the first piece
        drawn = [player.draw()[1] for _ in range(35)]
        self.assertEqual(sorted(filter(None, drawn)), sorted(CRYPTIDS))

    def test_mothman_flashes(self):
        piece = Piece("T", 0, 0, "Mothman")
        seen = []
        for _ in range(30):
            piece.age += 0.1
            seen.append(piece.seen)
        self.assertIn(True, seen)
        self.assertIn(False, seen)

    def test_bigfoot_drops_and_squashes(self):
        game = Game()
        game.join(0, 1)
        game.grid[-3][4] = game.grid[-3][5] = ("T", 1)
        game.players[0].piece = Piece("O", 4, 0, "Bigfoot")
        game.update(settings.BIGFOOT_WAIT - 0.1)
        self.assertIsNone(game.grid[-1][4])
        game.update(0.2)
        self.assertEqual([game.grid[y][4] and game.grid[y][4][0] for y in (-1, -2, -3, -4)],
                         ["T", "Bigfoot", "Bigfoot", None])

    def test_down_makes_bigfoot_drop_at_once(self):
        game = Game()
        game.join(0, 1)
        game.players[0].piece = Piece("O", 4, 0, "Bigfoot")
        game.update(0.01)
        game.update(0.01, {0})
        self.assertEqual(game.grid[-1][4], ("Bigfoot", 0))

    def test_yeti_slides_until_pushed_back(self):
        game = Game()
        game.join(0, 1)
        game.players[0].piece = piece = Piece("O", 2, 0, "Yeti")
        game.move(0, 1)
        for _ in range(20):
            game.update(1 / 60)
        slid = piece.x
        self.assertGreater(slid, 4)
        game.move(0, -1)
        for _ in range(20):
            game.update(1 / 60)
        self.assertEqual(piece.x, slid)

    def test_lake_monster_dives_where_its_shadow_is(self):
        game = Game()
        game.join(0, 1)
        for x in range(3, 9):
            game.grid[-3][x] = ("T", 1)
        game.players[0].piece = piece = Piece("O", 4, ROWS - 5, "Lake Monster")
        self.assertEqual(game.shadow(piece), 3)
        game.lock(game.players[0])
        self.assertEqual(game.grid[-1][4], ("Lake Monster", 0))
        self.assertEqual(game.grid[-3][4], ("T", 1))

    def test_chupacabra_eats_and_kraken_keeps_every_block(self):
        for cryptid, eaten in (("Chupacabra", settings.BITES), ("Kraken", 0)):
            game = Game()
            game.join(0, 1)
            for x in range(3, 9):
                game.grid[-1][x] = game.grid[-2][x] = ("T", 1)
            game.players[0].piece = Piece("I", 4, ROWS - 4, cryptid)
            game.lock(game.players[0])
            self.assertEqual(sum(map(bool, sum(game.grid, []))), 12 + 4 - eaten)

    def test_random_games(self):
        for seed in range(60):
            random.seed(seed)
            game = two_players()
            if seed % 2:
                game.join(2, 1)
            for _ in range(40000):
                if game.over:
                    break
                number = random.choice(list(game.players))
                random.choice([lambda: game.move(number, 1), lambda: game.move(number, -1),
                               lambda: game.rotate(number), lambda: None])()
                game.update(1 / 30, {n for n in game.players if random.random() < 0.8})
                if not game.clearing and not game.over:
                    for player in game.players.values():
                        self.assertTrue(game.fits(player.piece.cells()))
            self.assertTrue(game.over)


if __name__ == "__main__":
    unittest.main()
