
import asyncio
from uuid import uuid4
from pathlib import Path
from threading import Lock

from models.customer import CustomerRequest
from models.game import GameSession, GamePhase
from models.ingredient_offer import IngredientOffer, IngredientSource
from services.ingredient_collection import IngredientCollection
from services.ingredient_database import IngredientDatabase
from services.ingredient_provider import IngredientProvider
from services.player_service import PlayerService
from services.dish_generator import DishGenerator
from services.dish_image_generator import DishImageGenerator
from services.dish_evaluator import DishEvaluator
from services.customer_request_generator import CustomerRequestGenerator
from services.gai_log import GAILog

class GameService:
    DRAFT_OFFER_COUNT = 10

    def __init__(self, data_directory: Path | None = None):
        backend_dir = Path(__file__).resolve().parent.parent
        self.data_directory = data_directory or backend_dir / "data"
        self.gai_log = GAILog(self.data_directory / "gai.log")
        self.database = IngredientDatabase(
            str(backend_dir / "data" / "ingredients.json")
        )
        self.players: dict[str, PlayerService] = {}
        self._players_lock = Lock()
        self.generator = type(
            "_GameplayGeneratorDisabled",
            (),
            {
                "generate": staticmethod(
                    lambda *args, **kwargs: (
                        (_ for _ in ()).throw(
                            RuntimeError(
                                "Runtime ingredient generation is disabled"
                            )
                        )
                    )
                )
            },
        )()
        self.customer_request_generator = CustomerRequestGenerator(
            ingredient_names=[
                ingredient.name
                for ingredient in self.database.get_all()
            ]
        )
        self.dish_generator = DishGenerator()
        self.dish_image_generator = DishImageGenerator()
        self.dish_evaluator = DishEvaluator()

        self.sessions: dict[str, GameSession] = {}
        self.providers: dict[str, IngredientProvider] = {}
        self._session_locks: dict[str, asyncio.Lock] = {}

    def get_player_service(self, player_id: str) -> PlayerService:
        with self._players_lock:
            player = self.players.get(player_id)
            if player is None:
                if player_id == "single_player":
                    profile_path = self.data_directory / "player.json"
                else:
                    profile_path = (
                        self.data_directory
                        / "player_profiles"
                        / f"{player_id}.json"
                    )
                player = PlayerService(
                    self.database,
                    str(profile_path),
                    player_id=player_id,
                )
                self.players[player_id] = player
            return player

    async def create_session(
        self,
        player_id: str = "single_player",
    ) -> GameSession:
        """Create a new game session and initialize collection."""

        player = self.get_player_service(player_id)
        customer_request = await self.customer_request_generator.generate()
        customer_request.description = self.gai_log.record(
            "顧客需求",
            customer_request.description,
        )
        required_count = customer_request.required_ingredient_count

        if not 1 <= required_count <= 5:
            raise ValueError(
                f"Required ingredient count must be between "
                f"1 and 5"
            )

        # Snapshot this player's Pool for the lifetime of the game.
        collection = IngredientCollection()
        collection.initialize(player.get_pool())

        provider = IngredientProvider(
            collection=collection,
            database=self.database,
        )

        session = GameSession(
            id=f"game_{uuid4().hex}",
            customer_request=customer_request,
            owner_id=player_id,
            draft_remaining=self.DRAFT_OFFER_COUNT,
        )

        self.sessions[session.id] = session
        self._session_locks[session.id] = asyncio.Lock()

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
        offer = await provider.provide(
            exclude_ids=set(session.seen_ingredients)
        )

        session.current_offer = offer
        session.seen_ingredients.append(offer.ingredient.id)

    def _get_session(self, session_id: str) -> GameSession:
        session = self.sessions.get(session_id)

        if session is None:
            raise ValueError(f"Session not found: {session_id}")

        return session

    def get_owned_session(
        self,
        session_id: str,
        player_id: str,
    ) -> GameSession:
        session = self.sessions.get(session_id)
        if session is None or session.owner_id != player_id:
            raise ValueError(f"Session not found: {session_id}")
        return session

    def _get_session_lock(self, session_id: str) -> asyncio.Lock:
        self._get_session(session_id)
        return self._session_locks[session_id]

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

        offers = []
        for _ in range(5):
            ingredient = self.database.get_random_one()
            offers.append(
                IngredientOffer(
                    ingredient=ingredient,
                    source=IngredientSource.DATABASE,
                )
            )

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

        async with self._get_session_lock(session_id):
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
            dish.image_path = await self.dish_image_generator.generate(
                dish=dish,
                ingredients=ingredients,
            )
            dish.cooking_steps = self.gai_log.record_many(
                [("料理方法", step) for step in dish.cooking_steps]
            )

            player = self.get_player_service(session.owner_id)
            for ingredient in ingredients:
                if self.database.get_by_id(ingredient.id) is not None:
                    player.discover(ingredient.id)

            session.dish = dish
            session.phase = GamePhase.EVALUATION

            return session

    async def evaluate(self, session_id: str) -> GameSession:
        """Evaluate whether the generated dish satisfies the customer."""

        async with self._get_session_lock(session_id):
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
            evaluation.reason, evaluation.feedback = self.gai_log.record_many(
                [
                    ("評分理由", evaluation.reason),
                    ("顧客回饋", evaluation.feedback),
                ]
            )

            session.evaluation = evaluation
            session.phase = GamePhase.FINISHED

            return session
