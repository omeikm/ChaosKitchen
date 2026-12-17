
import unittest

from models.customer import CustomerRequest
from models.dish import Dish
from models.evaluation_output import EvaluationOutput
from models.game import GamePhase, GameSession
from models.ingredient import Ingredient
from models.ingredient_offer import IngredientOffer, IngredientSource

from api.schemas.game import to_game_response


class TestGameSchema(unittest.TestCase):

    def setUp(self):
        ingredient = Ingredient(
            id="ingredient_1",
            name="Glowing Cinderfish",
            description="A glowing fish.",
            tags=["origin_seafood"],
            is_rare=False,
            image_path="/assets/ingredients/glowing-cinderfish.png",
        )

        self.offer = IngredientOffer(
            ingredient=ingredient,
            source=IngredientSource.AI,
        )

        self.session = GameSession(
            id="game_123",
            customer_request=CustomerRequest(
                description="A black seafood dish.",
                required_ingredient_count=3,
            ),
            phase=GamePhase.FINISHED,
            selected_ingredients=[self.offer],
            current_offer=None,
            seen_ingredients=[],
            draft_remaining=0,
            exchange_offers=[],
            exchange_used=True,
            dish=Dish(
                name="Chaos Soup",
                description="A strange soup.",
                cooking_steps=["Prepare.", "Cook."],
                image_path="/assets/dishes/chaos-soup.png",
            ),
            evaluation=EvaluationOutput(
                satisfied=True,
                score=95,
                reason="The dish meets the request.",
                feedback="Wonderful!",
            ),
        )

    def test_to_game_response(self):
        response = to_game_response(self.session)

        self.assertEqual(response.id, "game_123")
        self.assertEqual(response.customer_request, "A black seafood dish.")
        self.assertEqual(response.required_ingredient_count, 3)
        self.assertEqual(response.phase, GamePhase.FINISHED)

        self.assertEqual(
            response.selected_ingredients[0].ingredient.name,
            "Glowing Cinderfish",
        )

        self.assertEqual(
            response.selected_ingredients[0].source,
            IngredientSource.AI,
        )
        self.assertEqual(
            response.selected_ingredients[0].ingredient.image_path,
            "/assets/ingredients/glowing-cinderfish.png",
        )

        self.assertEqual(response.dish.name, "Chaos Soup")
        self.assertEqual(
            response.dish.image_path,
            "/assets/dishes/chaos-soup.png",
        )
        self.assertEqual(response.evaluation.score, 95)

    def test_optional_fields(self):
        self.session.dish = None
        self.session.evaluation = None

        response = to_game_response(self.session)

        self.assertIsNone(response.dish)
        self.assertIsNone(response.evaluation)


if __name__ == "__main__":
    unittest.main()
