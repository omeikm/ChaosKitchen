import unittest
from unittest.mock import AsyncMock, patch
from uuid import uuid4

from fastapi.testclient import TestClient

from api.routes.game import game_service
from main import app
from models.customer import CustomerRequest
from models.dish import Dish
from models.game import GamePhase, GameSession


class TestGameCookingApi(unittest.TestCase):

    def setUp(self):
        self.client = TestClient(app)
        self.player_id = str(uuid4())
        self.session = GameSession(
            id="game_cooking_api",
            customer_request=CustomerRequest(
                description="A moonlit pie.",
                required_ingredient_count=2,
            ),
            owner_id=self.player_id,
            phase=GamePhase.EVALUATION,
            dish=Dish(
                name="Moonlit Pie",
                description="A shimmering savory pie.",
                cooking_steps=["Prepare the filling.", "Bake until glowing."],
                image_path="/assets/dishes/moonlit-pie.png",
            ),
        )
        game_service.sessions[self.session.id] = self.session
        self.addCleanup(game_service.sessions.pop, self.session.id, None)
        self.headers = {"X-Player-ID": self.player_id}

    def test_cook_endpoint_returns_generated_dish_and_phase(self):
        with patch(
            "api.routes.game.game_service.cook",
            new_callable=AsyncMock,
            return_value=self.session,
        ) as cook:
            response = self.client.post(
                "/games/game_cooking_api/cook",
                headers=self.headers,
            )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["phase"], "evaluation")
        self.assertEqual(response.json()["dish"]["name"], "Moonlit Pie")
        self.assertEqual(
            response.json()["dish"]["image_path"],
            "/assets/dishes/moonlit-pie.png",
        )
        cook.assert_awaited_once_with("game_cooking_api")

    def test_create_game_uses_player_id_header(self):
        with patch(
            "api.routes.game.game_service.create_session",
            new_callable=AsyncMock,
            return_value=self.session,
        ) as create_session:
            response = self.client.post(
                "/games",
                headers=self.headers,
            )

        self.assertEqual(response.status_code, 201)
        create_session.assert_awaited_once_with(self.player_id)

    def test_invalid_cooking_phase_returns_bad_request(self):
        with patch(
            "api.routes.game.game_service.cook",
            new_callable=AsyncMock,
            side_effect=ValueError("Game is not in cooking phase"),
        ):
            response = self.client.post(
                "/games/game_cooking_api/cook",
                headers=self.headers,
            )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(
            response.json()["detail"],
            "Game is not in cooking phase",
        )

    def test_other_player_cannot_cook_session(self):
        with patch(
            "api.routes.game.game_service.cook",
            new_callable=AsyncMock,
        ) as cook:
            response = self.client.post(
                "/games/game_cooking_api/cook",
                headers={"X-Player-ID": str(uuid4())},
            )

        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.json()["detail"], "Game not found")
        cook.assert_not_awaited()


if __name__ == "__main__":
    unittest.main()
