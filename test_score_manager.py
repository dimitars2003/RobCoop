import os
import tempfile
import unittest

from main import ScoreManager


class TestScoreManager(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_directory = tempfile.TemporaryDirectory()
        self.manager = ScoreManager()
        self.manager.scores_file = os.path.join(
            self.temp_directory.name, "scores.txt")

    def tearDown(self) -> None:
        self.temp_directory.cleanup()

    def test_save_score_and_get_best_scores(self) -> None:
        self.manager.save_score(100, 4.0, 1, 0)
        self.manager.save_score(300, 3.0, 2, 1)
        self.manager.save_score(200, 2.0, 0, 1)

        scores = self.manager.get_best_scores(limit=2)

        self.assertEqual(2, len(scores))
        self.assertIn("Score: 300", scores[0])
        self.assertIn("Score: 200", scores[1])

    def test_get_best_scores_ignores_invalid_lines(self) -> None:
        with open(self.manager.scores_file, "w", encoding="utf-8") as file:
            file.write("not a score\n")
            file.write("2026-01-01 | Score: 150 | Time: 1.00s\n")

        scores = self.manager.get_best_scores()

        self.assertEqual(1, len(scores))
        self.assertIn("Score: 150", scores[0])


if __name__ == "__main__":
    unittest.main()
