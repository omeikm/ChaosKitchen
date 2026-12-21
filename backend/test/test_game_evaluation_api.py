import unittest
from unittest.mock import AsyncMock, patch
from uuid import uuid4

from fastapi.testclient import TestClient

from api.routes.game import game_service
from main import app
from models.customer import CustomerRequest
from models.dish import Dish
from models.evaluation_output import EvaluationOutput
from models.game import GamePhase, GameSession


class TestGameEvaluationApi(unittest.TestCase):

    def setUp(self):
        self.client = TestClient(app)
        self.player_id = str(uuid4())
        self.session = GameSession(
            id="game_evaluation_api",
            customer_request=CustomerRequest(
                description="A moonlit pie.",
                required_ingredient_count=2,
            ),
            owner_id=self.player_id,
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
        game_service.sessions[self.session.id] = self.session
        self.addCleanup(game_service.sessions.pop, self.session.id, None)
        self.headers = {"X-Player-ID": self.player_id}

    def test_evaluate_endpoint_returns_finished_game(self):
        with patch(
            "api.routes.game.game_service.evaluate",
            new_callable=AsyncMock,
            return_value=self.session,
        ) as evaluate:
            response = self.client.post(
                "/games/game_evaluation_api/evaluate",
                headers=self.headers,
            )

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
            response = self.client.post(
                "/games/game_evaluation_api/evaluate",
                headers=self.headers,
            )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(
            response.json()["detail"],
            "Game is not in evaluation phase",
        )

    def test_other_player_cannot_evaluate_session(self):
        with patch(
            "api.routes.game.game_service.evaluate",
            new_callable=AsyncMock,
        ) as evaluate:
            response = self.client.post(
                "/games/game_evaluation_api/evaluate",
                headers={"X-Player-ID": str(uuid4())},
            )

        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.json()["detail"], "Game not found")
        evaluate.assert_not_awaited()


if __name__ == "__main__":
    unittest.main()
