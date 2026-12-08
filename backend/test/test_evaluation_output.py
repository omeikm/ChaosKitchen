
import unittest
from pydantic import ValidationError

from models.evaluation_output import EvaluationOutput


class TestEvaluationOutput(unittest.TestCase):

    def test_valid_output(self):
        result = EvaluationOutput(
            satisfied=True,
            score=95,
            reason="The dish fulfills the customer's request.",
            feedback="Absolutely wonderful!",
        )

        self.assertTrue(result.satisfied)
        self.assertEqual(result.score, 95)

    def test_score_below_range(self):
        with self.assertRaises(ValidationError):
            EvaluationOutput(
                satisfied=False,
                score=-1,
                reason="Not good enough.",
                feedback="I am disappointed.",
            )

    def test_score_above_range(self):
        with self.assertRaises(ValidationError):
            EvaluationOutput(
                satisfied=True,
                score=101,
                reason="Excellent dish.",
                feedback="Wonderful!",
            )

    def test_empty_text(self):
        with self.assertRaises(ValidationError):
            EvaluationOutput(
                satisfied=True,
                score=90,
                reason="   ",
                feedback="Great!",
            )

    def test_extra_field(self):
        with self.assertRaises(ValidationError):
            EvaluationOutput(
                satisfied=True,
                score=90,
                reason="Good dish.",
                feedback="Nice!",
                extra="unexpected",
            )


if __name__ == "__main__":
    unittest.main()
