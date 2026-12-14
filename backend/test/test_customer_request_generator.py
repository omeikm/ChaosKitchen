import unittest
from unittest.mock import patch

from pydantic import ValidationError

from services.customer_request_generator import CustomerRequestGenerator


class TestCustomerRequestGenerator(unittest.IsolatedAsyncioTestCase):

    async def test_generates_customer_request_with_structured_output(self):
        response = """
        {
          "description": "Prepare a moonlit seafood broth that restores memories.",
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
            "Prepare a moonlit seafood broth that restores memories.",
        )
        self.assertEqual(request.required_ingredient_count, 4)
        generate.assert_awaited_once()

    async def test_rejects_required_count_outside_supported_range(self):
        response = """
        {
          "description": "Create a dessert for the winter court.",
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
