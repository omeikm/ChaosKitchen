import unittest
from unittest.mock import AsyncMock, patch

from fastapi.testclient import TestClient

from main import app
from models.customer import CustomerRequest
from models.dish import Dish
from models.evaluation_output import EvaluationOutput
from models.game import GamePhase, GameSession


class TestGameEvaluationApi(unittest.TestCase):

    def setUp(self):
        self.client = TestClient(app)
        self.session = GameSession(
            id="game_evaluation_api",
            customer_request=CustomerRequest(
                description="A moonlit mushroom pie.",
                required_ingredient_count=2,
            ),
            phase=GamePhase.FINISHED,
            dish=Dish(
                name="Moonlit Pie",
                description="A shimmering savory pie.",
                cooking_steps=["Prepare the filling.", "Bake until glowing."],
            ),
            evaluation=EvaluationOutput(
                satisfied=True,
                score=92,
                reason="The dish fulfills the request.",
                feedback="This tastes like a dream under the stars!",
            ),
        )

    def test_evaluate_endpoint_returns_finished_game(self):
        with patch(
            "api.routes.game.game_service.evaluate",
            new_callable=AsyncMock,
            return_value=self.session,
        ) as evaluate:
            response = self.client.post("/games/game_evaluation_api/evaluate")

        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertEqual(payload["phase"], "finished")
        self.assertEqual(payload["evaluation"]["score"], 92)
        self.assertTrue(payload["evaluation"]["satisfied"])
        evaluate.assert_awaited_once_with("game_evaluation_api")

    def test_invalid_evaluation_phase_returns_bad_request(self):
        with patch(
            "api.routes.game.game_service.evaluate",
            new_callable=AsyncMock,
            side_effect=ValueError("Game is not in evaluation phase"),
        ):
            response = self.client.post("/games/game_evaluation_api/evaluate")

        self.assertEqual(response.status_code, 400)
        self.assertEqual(
            response.json()["detail"],
            "Game is not in evaluation phase",
        )


if __name__ == "__main__":
    unittest.main()
