from models.customer import CustomerRequest
from services.groq_client import generate_completion


class CustomerRequestGenerator:

    async def generate(self) -> CustomerRequest:
        messages = [
            {
                "role": "system",
                "content": self._build_system_prompt(),
            },
            {
                "role": "user",
                "content": """
You are a customer visiting Chaos Kitchen, a fantasy restaurant
where magical and extraordinary ingredients can be used in cooking.

Generate one unique food order as if you were a real customer
speaking directly to the chef.

Speak naturally in the first person. Describe what you are craving
and what kind of dining experience you hope to have.

Your request should:
- Sound like a genuine customer order, not a recipe or game objective.
- Include a clear dish idea or food concept.
- Describe a few desired flavors, textures, appearances, or aromas.
- Optionally mention a magical effect, special occasion, or fantasy setting.
- Be imaginative, specific, and enjoyable to read.
- Be achievable using fantastical ingredients from this game world.

Avoid:
- Listing ingredients that the chef must use.
- Giving cooking instructions or step-by-step recipes.
- Writing like a formal specification or evaluation rubric.
- Using overly generic requests.

Also decide how many special ingredients the chef should use.
Choose an integer between 1 and 5 based on the complexity of the order.

The description must explicitly mention the exact number of
special ingredients requested, in a natural way.

Return only the required structured output.
""",
            },
        ]

        response = await generate_completion(
            messages=messages,
            response_format={
                "type": "json_schema",
                "json_schema": {
                    "name": "customer_request",
                    "strict": True,
                    "schema": CustomerRequest.model_json_schema(),
                },
            },
        )

        customer_request = CustomerRequest.model_validate_json(response)
        return customer_request

    def _build_system_prompt(self) -> str:
        return """
You are the customer request designer for Chaos Kitchen.

Create natural, concrete, and imaginative dish requests.

Rules:
1. The description must be a complete customer request in natural language.
2. Include a dish style or concept and meaningful flavor, texture, effect,
   ingredient type, origin, or special situation.
3. The request must be challenging but achievable with edible fantasy ingredients.
4. required_ingredient_count must be an integer from 1 to 5.
5. Vary cuisine, atmosphere, effects, presentation, and customer motivations.
6. Do not mention internal game rules, APIs, IDs, tags, or generation instructions.
7. Do not reuse a generic request such as "a spicy red meat dish".

Return only a valid CustomerRequest object.
"""
