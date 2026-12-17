import unittest
from unittest.mock import AsyncMock, patch

from fastapi.testclient import TestClient

from main import app
from models.customer import CustomerRequest
from models.dish import Dish
from models.game import GamePhase, GameSession


class TestGameCookingApi(unittest.TestCase):

    def setUp(self):
        self.client = TestClient(app)
        self.session = GameSession(
            id="game_cooking_api",
            customer_request=CustomerRequest(
                description="A moonlit mushroom pie.",
                required_ingredient_count=2,
            ),
            phase=GamePhase.EVALUATION,
            dish=Dish(
                name="Moonlit Pie",
                description="A shimmering savory pie.",
                cooking_steps=["Prepare the filling.", "Bake until glowing."],
                image_path="/assets/dishes/moonlit-pie.png",
            ),
        )

    def test_cook_endpoint_returns_generated_dish_and_phase(self):
        with patch(
            "api.routes.game.game_service.cook",
            new_callable=AsyncMock,
            return_value=self.session,
        ) as cook:
            response = self.client.post("/games/game_cooking_api/cook")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["phase"], "evaluation")
        self.assertEqual(response.json()["dish"]["name"], "Moonlit Pie")
        self.assertEqual(
            response.json()["dish"]["image_path"],
            "/assets/dishes/moonlit-pie.png",
        )
        cook.assert_awaited_once_with("game_cooking_api")

    def test_invalid_cooking_phase_returns_bad_request(self):
        with patch(
            "api.routes.game.game_service.cook",
            new_callable=AsyncMock,
            side_effect=ValueError("Game is not in cooking phase"),
        ):
            response = self.client.post("/games/game_cooking_api/cook")

        self.assertEqual(response.status_code, 400)
        self.assertEqual(
            response.json()["detail"],
            "Game is not in cooking phase",
        )


if __name__ == "__main__":
    unittest.main()
