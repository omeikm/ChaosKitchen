
from uuid import uuid4

from models.customer import CustomerRequest
from models.game import GameSession, GamePhase
from services.ingredient_collection import IngredientCollection
from services.ingredient_generator import IngredientGenerator
from services.ingredient_provider import IngredientProvider
from services.dish_generator import DishGenerator
from services.dish_evaluator import DishEvaluator
from services.customer_request_generator import CustomerRequestGenerator

class GameService:
    DRAFT_OFFER_COUNT = 10

    def __init__(self):
        self.generator = IngredientGenerator()
        self.customer_request_generator = CustomerRequestGenerator()
        self.dish_generator = DishGenerator()
        self.dish_evaluator = DishEvaluator()

        self.sessions: dict[str, GameSession] = {}
        self.providers: dict[str, IngredientProvider] = {}

    async def create_session(self) -> GameSession:
        """Create a new game session and initialize collection."""

        customer_request = await self.customer_request_generator.generate()
        required_count = customer_request.required_ingredient_count

        if not 1 <= required_count <= 5:
            raise ValueError(
                f"Required ingredient count must be between "
                f"1 and 5"
            )

        # Initialize player's collection with 5 ingredients.
        collection = IngredientCollection()
        initial_ingredients = await self.generator.generate(
            count=collection.INITIAL_SIZE
        )
        collection.initialize(initial_ingredients)

        provider = IngredientProvider(
            collection=collection,
            generator=self.generator,
        )

        session = GameSession(
            id=f"game_{uuid4().hex}",
            customer_request=customer_request,
            draft_remaining=self.DRAFT_OFFER_COUNT,
        )

        self.sessions[session.id] = session

        # Keep the provider for this session.
        self.providers[session.id] = provider

        return session

    async def start_draft(self, session_id: str) -> GameSession:
        """Generate the first offer."""

        session = self._get_session(session_id)

        if session.phase != GamePhase.DRAFT:
            raise ValueError("Game is not in draft phase")

        if session.current_offer is not None:
            raise ValueError("An offer is already waiting for a decision")

        await self._advance_draft(session)

        return session

    async def take_offer(self, session_id: str) -> GameSession:
        """Take the current ingredient offer."""

        session = self._get_session(session_id)
        self._validate_current_offer(session)

        session.selected_ingredients.append(session.current_offer)
        session.current_offer = None
        session.draft_remaining -= 1

        await self._advance_draft(session)

        return session

    async def skip_offer(self, session_id: str) -> GameSession:
        """Skip the current ingredient offer."""

        session = self._get_session(session_id)
        self._validate_current_offer(session)

        if self.must_take(session):
            raise ValueError("This offer must be taken")

        session.current_offer = None
        session.draft_remaining -= 1

        await self._advance_draft(session)

        return session

    def must_take(self, session: GameSession) -> bool:
        """Check whether the current offer must be taken."""

        required = session.customer_request.required_ingredient_count
        selected = len(session.selected_ingredients)

        return (
            session.draft_remaining
            == required - selected
        )

    async def _advance_draft(self, session: GameSession) -> None:
        """Check draft conditions and generate the next offer."""

        required = session.customer_request.required_ingredient_count
        selected = len(session.selected_ingredients)

        # Player has selected enough ingredients.
        if selected == required:
            session.phase = GamePhase.EXCHANGE
            session.current_offer = None
            return

        # No offers remaining but requirements are not fulfilled.
        if session.draft_remaining <= 0:
            raise RuntimeError("Draft ended without enough ingredients")

        provider = self.providers[session.id]
        offer = await provider.provide()

        session.current_offer = offer
        session.seen_ingredients.append(offer.ingredient.id)

    def _get_session(self, session_id: str) -> GameSession:
        session = self.sessions.get(session_id)

        if session is None:
            raise ValueError(f"Session not found: {session_id}")

        return session

    def _validate_current_offer(self, session: GameSession) -> None:
        if session.phase != GamePhase.DRAFT:
            raise ValueError("Game is not in draft phase")

        if session.current_offer is None:
            raise ValueError("There is no current offer")

    async def start_exchange(self, session_id: str) -> GameSession:
        """Generate 5 ingredient offers for the exchange phase."""

        session = self._get_session(session_id)

        if session.phase != GamePhase.EXCHANGE:
            raise ValueError("Game is not in exchange phase")

        if session.exchange_offers:
            raise ValueError("Exchange offers have already been generated")

        provider = self.providers[session.id]

        offers = []
        for _ in range(5):
            offer = await provider.provide()
            offers.append(offer)

        session.exchange_offers = offers

        return session

    def exchange_ingredient(
        self,
        session_id: str,
        offer_index: int,
        selected_index: int,
    ) -> GameSession:
        """Replace one selected ingredient with an exchange offer."""

        session = self._get_session(session_id)

        if session.phase != GamePhase.EXCHANGE:
            raise ValueError("Game is not in exchange phase")

        if session.exchange_used:
            raise ValueError("Exchange has already been used")

        if not session.exchange_offers:
            raise ValueError("Exchange offers are not available")

        if not 0 <= offer_index < len(session.exchange_offers):
            raise ValueError("Invalid exchange offer index")

        if not 0 <= selected_index < len(session.selected_ingredients):
            raise ValueError("Invalid selected ingredient index")

        # Replace the selected ingredient.
        new_offer = session.exchange_offers[offer_index]
        session.selected_ingredients[selected_index] = new_offer

        session.exchange_used = True
        session.phase = GamePhase.COOKING

        return session

    def skip_exchange(self, session_id: str) -> GameSession:
        """Skip the exchange phase."""

        session = self._get_session(session_id)

        if session.phase != GamePhase.EXCHANGE:
            raise ValueError("Game is not in exchange phase")

        session.phase = GamePhase.COOKING

        return session

    async def cook(self, session_id: str) -> GameSession:
        """Generate a dish using the player's selected ingredients."""

        session = self._get_session(session_id)

        if session.phase != GamePhase.COOKING:
            raise ValueError("Game is not in cooking phase")

        if session.dish is not None:
            raise ValueError("Dish has already been generated")

        ingredients = [
            offer.ingredient
            for offer in session.selected_ingredients
        ]

        dish = await self.dish_generator.generate(
            customer_request=session.customer_request,
            ingredients=ingredients,
        )

        session.dish = dish
        session.phase = GamePhase.EVALUATION

        return session

    async def evaluate(self, session_id: str) -> GameSession:
        """Evaluate whether the generated dish satisfies the customer."""

        session = self._get_session(session_id)

        if session.phase != GamePhase.EVALUATION:
            raise ValueError("Game is not in evaluation phase")

        if session.dish is None:
            raise ValueError("Dish has not been generated")

        ingredients = [
            offer.ingredient
            for offer in session.selected_ingredients
        ]

        evaluation = await self.dish_evaluator.evaluate(
            customer_request=session.customer_request,
            dish=session.dish,
            ingredients=ingredients,
        )

        session.evaluation = evaluation
        session.phase = GamePhase.FINISHED

        return session
