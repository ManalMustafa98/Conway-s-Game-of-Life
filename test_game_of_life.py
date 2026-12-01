import unittest

from logic.game_logic import next_generation


class NextGenerationTests(unittest.TestCase):
    def test_underpopulation(self):
        board = [
            [True, False, False],
            [False, False, False],
            [False, False, False],
        ]
        self.assertFalse(next_generation(board)[0][0])

    def test_survival_and_overpopulation(self):
        board = [
            [True, True, True],
            [True, True, False],
            [False, False, False],
        ]
        result = next_generation(board)
        self.assertFalse(result[0][1])
        self.assertFalse(result[1][1])

    def test_dead_cell_becomes_alive_with_three_neighbors(self):
        board = [
            [True, True, False],
            [True, False, False],
            [False, False, False],
        ]
        self.assertTrue(next_generation(board)[1][1])

    def test_blinker_oscillator(self):
        board = [
            [False, False, False, False, False],
            [False, False, True, False, False],
            [False, False, True, False, False],
            [False, False, True, False, False],
            [False, False, False, False, False],
        ]
        horizontal = [
            [False, False, False, False, False],
            [False, False, False, False, False],
            [False, True, True, True, False],
            [False, False, False, False, False],
            [False, False, False, False, False],
        ]
        self.assertEqual(next_generation(board), horizontal)
        self.assertEqual(next_generation(horizontal), board)


if __name__ == "__main__":
    unittest.main()
