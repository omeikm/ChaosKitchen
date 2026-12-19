import unittest
from datetime import datetime, timezone
from unittest.mock import patch

from fastapi.testclient import TestClient

from api.routes.game import game_service
from main import app
from models.player import PediaEntry


class TestPoolPediaApi(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)

    def test_pedia_entries_report_pool_membership(self):
        ingredient = game_service.database.get_all()[0]
        entry = PediaEntry(
            ingredient_id=ingredient.id,
            discovered_at=datetime(2026, 1, 1, tzinfo=timezone.utc),
        )

        with (
            patch(
                "api.routes.pedia.game_service.player.pedia.get_all_discovered",
                return_value=[entry],
            ),
            patch(
                "api.routes.pedia.game_service.player.pool.contains",
                return_value=True,
            ),
        ):
            response = self.client.get("/api/pedia")

        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()["entries"][0]["in_pool"])

    def test_single_pedia_entry_reports_pool_membership(self):
        ingredient = game_service.database.get_all()[0]
        entry = PediaEntry(
            ingredient_id=ingredient.id,
            discovered_at=datetime(2026, 1, 1, tzinfo=timezone.utc),
        )
        pedia = game_service.player.pedia

        with (
            patch.object(pedia, "is_discovered", return_value=True),
            patch.dict(pedia.entries, {ingredient.id: entry}),
            patch(
                "api.routes.pedia.game_service.player.pool.contains",
                return_value=False,
            ),
        ):
            response = self.client.get(f"/api/pedia/{ingredient.id}")

        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.json()["in_pool"])

    def test_reset_pedia_clears_only_discovery_records(self):
        player = game_service.player
        pool_ids = [ingredient.id for ingredient in player.pool.get_all()]

        with patch.object(player, "reset_pedia") as reset:
            response = self.client.delete("/api/pedia")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["entries"], [])
        self.assertEqual(
            response.json()["total_count"],
            len(game_service.database.get_all()),
        )
        reset.assert_called_once_with()
        self.assertEqual(
            [ingredient.id for ingredient in player.pool.get_all()],
            pool_ids,
        )

    def test_add_pool_route_returns_current_pool(self):
        with patch.object(game_service.player, "add_to_pool") as add_to_pool:
            response = self.client.post(
                "/api/pool",
                json={"ingredient_id": "ingredient_test"},
            )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["capacity"], 10)
        add_to_pool.assert_called_once_with("ingredient_test")

    def test_add_pool_route_reports_validation_errors(self):
        with patch.object(
            game_service.player,
            "add_to_pool",
            side_effect=ValueError("Unknown ingredient"),
        ):
            response = self.client.post(
                "/api/pool",
                json={"ingredient_id": "invalid"},
            )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(
            response.json()["detail"],
            "Unknown ingredient",
        )


if __name__ == "__main__":
    unittest.main()
