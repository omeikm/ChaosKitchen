import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import patch
from uuid import uuid4

from fastapi.testclient import TestClient

from api.routes.game import game_service
from main import app
from models.player import PediaEntry


class TestPoolPediaApi(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)
        original_data_directory = game_service.data_directory
        self.addCleanup(
            setattr,
            game_service,
            "data_directory",
            original_data_directory,
        )
        self.data_directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.data_directory.cleanup)
        game_service.data_directory = Path(self.data_directory.name)
        self.player_id = str(uuid4())
        self.player = game_service.get_player_service(self.player_id)
        self.addCleanup(game_service.players.pop, self.player_id, None)
        self.headers = {"X-Player-ID": self.player_id}

    def test_pedia_entries_report_pool_membership(self):
        ingredient = game_service.database.get_all()[0]
        entry = PediaEntry(
            ingredient_id=ingredient.id,
            discovered_at=datetime(2026, 1, 1, tzinfo=timezone.utc),
        )

        with (
            patch.object(
                self.player,
                "get_pedia",
                return_value=[entry],
            ),
            patch.object(self.player, "is_in_pool", return_value=True),
        ):
            response = self.client.get(
                "/api/pedia",
                headers=self.headers,
            )

        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()["entries"][0]["in_pool"])

    def test_single_pedia_entry_reports_pool_membership(self):
        ingredient = game_service.database.get_all()[0]
        entry = PediaEntry(
            ingredient_id=ingredient.id,
            discovered_at=datetime(2026, 1, 1, tzinfo=timezone.utc),
        )

        with (
            patch.object(
                self.player,
                "get_pedia_entry",
                return_value=entry,
            ),
            patch.object(self.player, "is_in_pool", return_value=False),
        ):
            response = self.client.get(
                f"/api/pedia/{ingredient.id}",
                headers=self.headers,
            )

        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.json()["in_pool"])

    def test_reset_pedia_clears_only_discovery_records(self):
        pool_ids = [ingredient.id for ingredient in self.player.get_pool()]

        with patch.object(self.player, "reset_pedia") as reset:
            response = self.client.delete(
                "/api/pedia",
                headers=self.headers,
            )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["entries"], [])
        self.assertEqual(
            response.json()["total_count"],
            len(game_service.database.get_all()),
        )
        reset.assert_called_once_with()
        self.assertEqual(
            [ingredient.id for ingredient in self.player.get_pool()],
            pool_ids,
        )

    def test_add_pool_route_returns_current_pool(self):
        with patch.object(self.player, "add_to_pool") as add_to_pool:
            response = self.client.post(
                "/api/pool",
                json={"ingredient_id": "ingredient_test"},
                headers=self.headers,
            )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["capacity"], 10)
        add_to_pool.assert_called_once_with("ingredient_test")

    def test_add_pool_route_reports_validation_errors(self):
        with patch.object(
            self.player,
            "add_to_pool",
            side_effect=ValueError("Unknown ingredient"),
        ):
            response = self.client.post(
                "/api/pool",
                json={"ingredient_id": "invalid"},
                headers=self.headers,
            )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(
            response.json()["detail"],
            "Unknown ingredient",
        )

    def test_pool_and_pedia_are_isolated_between_players(self):
        player_b_id = str(uuid4())
        player_b = game_service.get_player_service(player_b_id)
        self.addCleanup(game_service.players.pop, player_b_id, None)
        ingredient = next(
            item
            for item in game_service.database.get_all()
            if not self.player.pool.contains(item.id)
            and not player_b.pool.contains(item.id)
        )

        player_b.discover(ingredient.id)
        player_b.add_to_pool(ingredient.id)

        response_a = self.client.get("/api/pool", headers=self.headers)
        response_b = self.client.get(
            "/api/pool",
            headers={"X-Player-ID": player_b_id},
        )
        pedia_a = self.client.get("/api/pedia", headers=self.headers)
        pedia_b = self.client.get(
            "/api/pedia",
            headers={"X-Player-ID": player_b_id},
        )

        self.assertEqual(response_a.status_code, 200)
        self.assertEqual(response_b.status_code, 200)
        self.assertNotIn(
            ingredient.id,
            [item["id"] for item in response_a.json()["ingredients"]],
        )
        self.assertIn(
            ingredient.id,
            [item["id"] for item in response_b.json()["ingredients"]],
        )
        self.assertNotIn(
            ingredient.id,
            [item["ingredient"]["id"] for item in pedia_a.json()["entries"]],
        )
        self.assertIn(
            ingredient.id,
            [item["ingredient"]["id"] for item in pedia_b.json()["entries"]],
        )

    def test_player_id_header_is_required(self):
        response = self.client.get("/api/pool")

        self.assertEqual(response.status_code, 422)

    def test_player_id_header_must_be_a_uuid(self):
        response = self.client.get(
            "/api/pool",
            headers={"X-Player-ID": "not-a-uuid"},
        )

        self.assertEqual(response.status_code, 422)


if __name__ == "__main__":
    unittest.main()
