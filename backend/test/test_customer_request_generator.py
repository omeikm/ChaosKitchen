import unittest
from unittest.mock import patch

from pydantic import ValidationError

from services.customer_request_generator import CustomerRequestGenerator


class TestCustomerRequestGenerator(unittest.IsolatedAsyncioTestCase):

    async def test_generates_customer_request_with_structured_output(self):
        response = """
        {
          "description": "今晚想喝點安心的熱湯。",
          "required_ingredient_count": 4
        }
        """

        with patch(
            "services.customer_request_generator.generate_completion",
            return_value=response,
        ) as generate:
            request = await CustomerRequestGenerator().generate()

        self.assertEqual(
            request.description,
            "今晚想喝點安心的熱湯。",
        )
        self.assertLessEqual(len(request.description), 20)
        self.assertEqual(request.required_ingredient_count, 4)
        generate.assert_awaited_once()

    async def test_retries_when_description_exceeds_twenty_characters(self):
        long_response = """
        {"description": "今晚我真的很想喝一碗能安撫心情的溫暖熱湯。",
         "required_ingredient_count": 2}
        """
        short_response = """
        {"description": "想喝點暖心的熱湯。",
         "required_ingredient_count": 2}
        """

        with patch(
            "services.customer_request_generator.generate_completion",
            side_effect=[long_response, short_response],
        ) as generate:
            request = await CustomerRequestGenerator().generate()

        self.assertEqual(request.description, "想喝點暖心的熱湯。")
        self.assertLessEqual(len(request.description), 20)
        self.assertEqual(generate.await_count, 2)

    async def test_retries_when_description_names_a_known_ingredient(self):
        named_response = """
        {"description": "想喝暖暖的星砂蘑濃湯。",
         "required_ingredient_count": 2}
        """
        abstract_response = """
        {"description": "想喝一碗暖心濃湯。",
         "required_ingredient_count": 2}
        """

        with patch(
            "services.customer_request_generator.generate_completion",
            side_effect=[named_response, abstract_response],
        ) as generate:
            request = await CustomerRequestGenerator(
                ingredient_names=["星砂蘑"]
            ).generate()

        self.assertNotIn("星砂蘑", request.description)
        self.assertEqual(generate.await_count, 2)

    async def test_rejects_required_count_outside_supported_range(self):
        response = """
        {
          "description": "想吃點溫暖的甜點。",
          "required_ingredient_count": 6
        }
        """

        with patch(
            "services.customer_request_generator.generate_completion",
            return_value=response,
        ):
            with self.assertRaises(ValidationError):
                await CustomerRequestGenerator().generate()


if __name__ == "__main__":
    unittest.main()
