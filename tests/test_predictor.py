"""Unit tests for data loading and fantasy point projections."""

import unittest
from src.data_loader import load_stats, get_player_stats
from src.predictor import calculate_player_projection, compare_players


class TestFantasyPredictor(unittest.TestCase):
    """Test core MVP functionality using the local offline CSV dataset."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.df = load_stats("data/nfl_stats.csv", use_online=False)

    def test_case_insensitive_lookup(self) -> None:
        rows = get_player_stats(self.df, "  josh allen ")
        self.assertEqual(len(rows), 4)

    def test_unknown_player_raises_value_error(self) -> None:
        with self.assertRaises(ValueError):
            calculate_player_projection(self.df, "Nonexistent Player")

    def test_projection_average(self) -> None:
        proj = calculate_player_projection(self.df, "Josh Allen")
        self.assertEqual(proj["games_played"], 4)
        self.assertAlmostEqual(proj["projected_points"], 20.3, places=2)

    def test_compare_players_recommends_higher_average(self) -> None:
        result = compare_players(self.df, "Josh Allen", "Dak Prescott")
        self.assertEqual(result["recommended"], "Josh Allen")
        self.assertAlmostEqual(result["point_difference"], 3.2, places=2)


if __name__ == "__main__":
    unittest.main()
