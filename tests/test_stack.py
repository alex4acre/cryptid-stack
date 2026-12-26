"""python3 -m unittest discover -s tests   (from the game's folder)"""
import random
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
import settings  # noqa: E402
from stack import ROWS, VISITORS, Game, Piece, Visits  # noqa: E402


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

    def test_visits_leave_the_game_playable(self):
        for seed in range(300):
            random.seed(seed)
            game = two_players()
            high = random.randint(2, ROWS - 7)
            for y in range(ROWS - high, ROWS):
                game.grid[y] = [("T", 0) if random.random() < 0.6 else None for _ in range(game.columns)]
                game.grid[y][0], game.grid[y][5] = ("T", 1), None
            for player in game.players.values():
                player.piece.y = ROWS - high - 3
            for visitor in VISITORS:
                before = sum(map(bool, sum(game.grid, [])))
                if game.welcomes(visitor):
                    game.visit(visitor)
                after = sum(map(bool, sum(game.grid, [])))
                if visitor == "Chupacabra":
                    self.assertEqual(after, before - settings.BITES)
                elif visitor != "Bigfoot":
                    self.assertEqual(after, before)
                self.assertFalse(any(all(row) for row in game.grid))
                for player in game.players.values():
                    self.assertTrue(game.fits(player.piece.cells()))

    def test_same_visitor_for_both_after_a_warning(self):
        games = [Game(True), Game(True)]
        visits, news = Visits(), []
        for _ in range(60 * 45):
            what = visits.update(1 / 60, games)
            if what:
                news.append(what)
        (first, warned), (then, came) = news[:2]
        self.assertEqual((first, then), ("warning", "visit"))
        self.assertEqual(warned, came)
        self.assertEqual(games[0].visits, [came])
        self.assertEqual(games[0].visits, games[1].visits)

    def test_random_games(self):
        for seed in range(60):
            random.seed(seed)
            game = two_players()
            visits = Visits()
            for _ in range(40000):
                if game.over:
                    break
                number = random.randrange(2)
                random.choice([lambda: game.move(number, 1), lambda: game.move(number, -1),
                               lambda: game.rotate(number), lambda: None])()
                visits.update(1 / 30, [game])
                game.update(1 / 30, {n for n in (0, 1) if random.random() < 0.8})
                if not game.clearing and not game.over:
                    for player in game.players.values():
                        self.assertTrue(game.fits(player.piece.cells()))
            self.assertTrue(game.over)


if __name__ == "__main__":
    unittest.main()
