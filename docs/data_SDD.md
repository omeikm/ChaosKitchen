# SDD — Chaos Kitchen: Ingredient Database, Player Pool & Pedia Integration

## 1. Objective

Integrate the pre-generated ingredient catalog into the existing Chaos Kitchen game system.

The current ingredient generation system relies on runtime LLM calls. This design replaces runtime ingredient generation with a persistent, pre-generated ingredient database.

The refactor introduces three independent concepts:

1. **Global Ingredient Database**: The complete catalog of ingredients available in the game world.
2. **Player Pool**: Ingredients currently owned by the player and available for gameplay.
3. **Pedia**: The player's discovered ingredient encyclopedia.

The existing game loop and gameplay mechanics must remain functional.

### Goals

- Load ingredients from `backend/data/ingredients.json`.
- Eliminate runtime LLM ingredient generation.
- Introduce an `IngredientDatabase` service.
- Implement persistent Player Pool management.
- Implement persistent Pedia discovery records.
- Initialize new players with 5 random ingredients.
- Ensure initial Pool ingredients are automatically registered in Pedia.
- Preserve existing Draft, Exchange, Cooking, and Evaluation behavior.

### Non-Goals

- Do not redesign the game loop.
- Do not change customer request generation.
- Do not change DishGenerator or DishEvaluator behavior unless required for compatibility.
- Do not add new gameplay mechanics.
- Do not introduce a database server or external persistence service.
- Do not redesign the frontend UI in this task.

---

## 2. Architecture

### 2.1 Ingredient Data Sources

The system has three separate ingredient-related data layers.

#### Global Ingredient Database

- Contains all predefined ingredients in the game world.
- Loaded from `backend/data/ingredients.json`.
- Read-only during normal gameplay.
- Used as the source for initial Pool initialization and AI ingredient offers.
- Does not represent player ownership or discovery.

#### Player Pool

- Contains ingredients currently owned by the player.
- Maximum capacity: 20 ingredients.
- Initial capacity usage: 5 randomly selected unique ingredients.
- Used as one of the sources for Draft offers.
- Can be modified through Pool management.

#### Pedia

- Contains ingredients the player has discovered.
- Discovery is permanent.
- Removing an ingredient from Player Pool must not remove it from Pedia.
- An ingredient can exist in Pedia without being owned in Player Pool.

### 2.2 Data Relationship

```text
Global Ingredient Database
          |
          | Random selection
          |
          +--------------------+
          |                    |
          v                    v
     Player Pool          AI Draft Source
          |
          | Initial ingredients
          v
        Pedia

Player Pool and Pedia are independent after initialization.
```

### 2.3 Suggested Backend Structure

Adapt the existing project structure instead of unnecessarily moving existing files.

```text
backend/
├── data/
│   └── ingredients.json
├── models/
│   ├── ingredient.py
│   ├── game.py
│   └── player.py
├── services/
│   ├── ingredient_database.py
│   ├── ingredient_provider.py
│   ├── ingredient_pool.py
│   ├── pedia_service.py
│   └── game_service.py
├── api/
│   ├── routes/
│   │   ├── game.py
│   │   ├── pool.py
│   │   └── pedia.py
│   └── schemas/
│       ├── game.py
│       ├── pool.py
│       └── pedia.py
└── test/
    ├── test_ingredient_database.py
    ├── test_ingredient_pool.py
    ├── test_pedia.py
    └── ...
```

These filenames are suggestions. Preserve existing modules where possible and avoid duplicating services that already exist.

---

## 3. Ingredient Model

The Ingredient model should contain:

- `id: str`
- `name: str`
- `description: str`
- `tags: list[str]`
- `is_rare: bool`

Example:

```json
{
  "id": "ingredient_example",
  "name": "時間苔根",
  "description": "A strange ingredient...",
  "tags": [
    "origin_fantasy",
    "effect_time_manipulation"
  ],
  "is_rare": true
}
```

### Rules

- `id` must be unique.
- `name` must not be empty.
- `description` must not be empty.
- `tags` must contain 1–2 valid tag IDs.
- `is_rare` must be a boolean.
- Remove the obsolete `is_fantasy` field.
- Do not infer rarity from tags.
- Do not infer rarity from whether an ingredient is magical or fantastical.

`is_rare` represents acquisition rarity only.

---

## 4. IngredientDatabase Service

Create an `IngredientDatabase` service responsible for loading and accessing the global ingredient catalog.

### Responsibilities

- Load `ingredients.json`.
- Validate ingredient records.
- Ensure ingredient IDs are unique.
- Provide random ingredient selection.
- Provide lookup by ingredient ID.
- Expose the complete catalog when needed.

### Required Operations

Suggested interface:

```python
class IngredientDatabase:
    def __init__(self, file_path: str):
        ...

    def get_all(self) -> list[Ingredient]:
        ...

    def get_by_id(self, ingredient_id: str) -> Ingredient | None:
        ...

    def get_random(
        self,
        count: int,
        exclude_ids: set[str] | None = None
    ) -> list[Ingredient]:
        ...

    def get_random_one(
        self,
        exclude_ids: set[str] | None = None
    ) -> Ingredient:
        ...
```

### Error Handling

- Missing file: raise a clear initialization error.
- Invalid JSON: raise a clear data loading error.
- Invalid ingredient record: report which record failed validation.
- Duplicate IDs: reject the catalog.
- Insufficient available ingredients: raise a clear selection error.

Do not silently fall back to runtime LLM generation.

The database should be loaded once during application initialization rather than re-reading the JSON file for every request.

---

## 5. Player Pool

### 5.1 Data Model

The Player Pool stores the ingredients currently owned by the player.

Suggested model:

```python
class IngredientPool:
    MAX_CAPACITY = 20

    def __init__(self, ingredients: list[Ingredient] | None = None):
        self.ingredients = ingredients or []
```

Adapt this to the existing player/session persistence model.

### 5.2 Initialization

When a new player is created:

1. Select 5 unique ingredients randomly from Global Ingredient Database.
2. Add them to Player Pool.
3. Register all 5 ingredients in Pedia.
4. Persist the initialized player data.

Initialization must happen only once.

Do not reset or overwrite an existing player's Pool when initializing a game session.

### 5.3 Pool Rules

- Maximum capacity is 20.
- Ingredients in Pool must have unique IDs.
- Only ingredients in Pool are eligible for the Player Pool Draft source.
- Removing an ingredient from Pool does not remove its Pedia record.
- Do not allow adding an ingredient that is already owned.
- Do not allow adding ingredients beyond the capacity limit.

### 5.4 Pool Operations

Suggested operations:

```python
add(ingredient: Ingredient)
remove(ingredient_id: str)
contains(ingredient_id: str) -> bool
get_all() -> list[Ingredient]
get_random(count: int) -> list[Ingredient]
```

Adding and removing ingredients should return clear success/failure results or raise appropriate domain exceptions.

---

## 6. Pedia Service

### 6.1 Purpose

Pedia tracks all ingredients discovered by the player.

It is independent of Player Pool ownership.

### 6.2 Data Model

Suggested structure:

```python
class PediaEntry:
    ingredient_id: str
    discovered_at: datetime
```

The Pedia should reference the canonical ingredient record in Global Ingredient Database rather than maintaining separate copies of ingredient descriptions and tags.

If an ingredient is registered in Pedia, its details can be retrieved from IngredientDatabase.

### 6.3 Rules

- An ingredient is registered when the player first discovers or receives it.
- Initial Pool ingredients must automatically be registered.
- An ingredient already registered must not create duplicate entries.
- Removing an ingredient from Pool must not remove its Pedia entry.
- Pedia records should persist between game sessions.

### 6.4 Pedia Operations

Suggested operations:

```python
discover(ingredient_id: str)
is_discovered(ingredient_id: str) -> bool
get_all_discovered() -> list[PediaEntry]
```

Discovery should be idempotent.

---

## 7. IngredientProvider Refactor

Refactor the existing `IngredientProvider` to use the new `IngredientDatabase` and Player Pool.

### Responsibilities

Provide ingredients from two sources:

1. Player Pool.
2. Global Ingredient Database.

The original source distribution remains:

- 50% chance: Player Pool.
- 50% chance: Global Ingredient Database.

The provider must no longer call `IngredientGenerator`.

### Selection Rules

- When the Player Pool source is selected, randomly select an ingredient from the Pool.
- When the Global Database source is selected, randomly select an ingredient from the complete catalog.
- The global source may offer ingredients that the player does not currently own.
- The provider should expose source information internally if needed, but the frontend should not display source metadata.
- Do not guarantee that the selected ingredient is new to the player.
- Do not add an ingredient to Player Pool merely because it appeared as an offer.

If the selected source cannot provide an ingredient, use a reasonable fallback to the other available source.

If neither source can provide an ingredient, raise a clear error.

---

## 8. Game Flow Integration

Preserve the current game phases:

```text
DRAFT
  |
  v
EXCHANGE
  |
  v
COOKING
  |
  v
EVALUATION
  |
  v
FINISHED
```

### 8.1 Draft

Preserve all existing Draft mechanics.

- 10 offers per Draft phase.
- Offers are presented one at a time.
- Each offer comes from the refactored IngredientProvider.
- Player can Take or Skip.
- Prevent duplicate ingredient IDs within the same Draft offer sequence.
- If the selected ingredient count reaches the required count, end Draft immediately.
- If the remaining offers exactly equal the remaining required ingredients, the player must Take.
- If an ingredient is taken from the Global Database source, register it in Pedia.
- Do not automatically add it to Player Pool.
- If an ingredient is taken from Player Pool, it remains in Pool unless the existing game design explicitly removes it.

The existing `seen_ingredients` mechanism may be reused to prevent duplicate offers.

### 8.2 Exchange

Preserve the current Exchange mechanics.

- Generate 5 random candidates.
- Allow one exchange per game.
- Candidates come from the Global Ingredient Database.
- Candidates may duplicate ingredients already selected for the current dish.
- Do not apply Draft's duplicate-prevention rules to Exchange.
- Skipping Exchange proceeds directly to Cooking.
- If an ingredient is accepted from Exchange, register it in Pedia.
- Do not automatically add it to Player Pool.

### 8.3 Cooking

No gameplay redesign.

Continue using the existing DishGenerator.

Input:

- Customer request.
- Final selected ingredients.

Output:

- Generated dish name.
- Dish description.
- Other existing dish fields.

### 8.4 Evaluation

No gameplay redesign.

Continue using the existing DishEvaluator.

The evaluation result must remain compatible with the current frontend and game state.

---

## 9. Persistence

Player Pool and Pedia must persist independently of an individual GameSession.

Use the project's existing persistence mechanism if one already exists.

If the current implementation uses local JSON files, keep that approach for this refactor.

Suggested conceptual player data:

```json
{
  "player_id": "player_example",
  "pool": [
    "ingredient_id_1",
    "ingredient_id_2"
  ],
  "pedia": [
    {
      "ingredient_id": "ingredient_id_1",
      "discovered_at": "2026-12-16T12:00:00Z"
    }
  ]
}
```

Store ingredient IDs rather than duplicating complete ingredient objects.

### Persistence Requirements

- Player Pool changes must be saved.
- Pedia discoveries must be saved.
- GameSession state must not overwrite Player Pool or Pedia.
- Restarting the backend must not reset player data.
- New-player initialization must not run again for an existing player.

If the current project does not yet have a player identity system, use a single-player profile abstraction rather than introducing unnecessary authentication.

---

## 10. API Integration

Preserve all existing game endpoints and response formats unless a change is necessary.

Add endpoints for Pool and Pedia only if equivalent endpoints do not already exist.

Suggested endpoints:

### Player Pool

```text
GET    /api/pool
POST   /api/pool
DELETE /api/pool/{ingredient_id}
```

- `GET`: Return current Pool and capacity information.
- `POST`: Add a discovered ingredient to Pool.
- `DELETE`: Remove an ingredient from Pool.

The POST operation should reject undiscovered ingredients unless the existing design explicitly supports direct acquisition.

### Pedia

```text
GET /api/pedia
GET /api/pedia/{ingredient_id}
```

- `GET`: Return discovered ingredients and their details.
- `GET by ID`: Return a discovered ingredient's details.
- Undiscovered ingredients should not be exposed through the Pedia detail endpoint.

### Response Design

Use the existing API schema conventions.

Frontend-facing ingredient information should include:

- `id`
- `name`
- `description`
- `is_rare` where needed for Pedia

Do not expose internal source metadata or tags unless an existing frontend feature requires them.

---

## 11. Frontend Compatibility

This task focuses on backend game logic and data integration.

Do not redesign the current UI.

Ensure the following remain compatible:

- Draft offer display.
- Take / Skip actions.
- Exchange candidate display.
- Cooking result display.
- Evaluation result display.

Pool and Pedia endpoints should provide data in a form that can be integrated into the existing frontend later.

The frontend should not need to know whether an ingredient came from Player Pool or Global Ingredient Database during ordinary gameplay.

---

## 12. Testing Requirements

Add or update tests for the following cases.

### IngredientDatabase

- Loads valid JSON.
- Rejects missing files.
- Rejects malformed JSON.
- Rejects duplicate IDs.
- Rejects invalid ingredient records.
- Random selection respects excluded IDs.
- Random selection handles insufficient available ingredients.

### Player Pool

- New player receives exactly 5 unique ingredients.
- Pool does not exceed capacity 20.
- Duplicate ingredients cannot be added.
- Existing Pool is not reset during initialization.
- Removing an ingredient updates Pool.
- Removing an ingredient does not affect Pedia.

### Pedia

- Initial Pool ingredients are registered.
- Discovery is idempotent.
- Newly discovered ingredients are registered.
- Removing an ingredient from Pool does not remove its Pedia entry.
- Pedia persists after backend restart.

### IngredientProvider

- Uses Player Pool source.
- Uses Global Ingredient Database source.
- Does not invoke IngredientGenerator.
- Handles empty source with fallback.
- Does not return duplicate Draft offers when exclusions are provided.

### Game Flow Regression

Run all existing tests and verify:

- Draft still works.
- Draft forced-Take rule still works.
- Draft duplicate prevention still works.
- Exchange still works.
- Exchange allows duplicate candidates.
- Exchange can only be used once.
- Cooking still works.
- Evaluation still works.
- Full game flow still works.

Use the existing test command convention:

```bash
python -m unittest discover -s test -v
```

---

## 13. Implementation Constraints

1. Do not use LLM calls to generate ingredients during gameplay.
2. Do not delete existing gameplay behavior that is unrelated to this refactor.
3. Do not mix Player Pool ownership with Pedia discovery.
4. Do not treat Global Ingredient Database as the player's inventory.
5. Do not automatically add every Draft or Exchange ingredient to Player Pool.
6. Do not remove Pedia entries when Pool items are removed.
7. Do not reset player data when creating a new GameSession.
8. Do not introduce unnecessary abstractions, dependencies, or database infrastructure.
9. Reuse existing models, services, schemas, and tests whenever possible.
10. Keep internal identifiers and code in English; all player-facing content remains Traditional Chinese.

---

## 14. Definition of Done

The refactor is complete when:

- [ ] The 80 pre-generated ingredients load successfully from JSON.
- [ ] IngredientDatabase is the only global catalog source.
- [ ] Runtime IngredientGenerator is no longer used by gameplay.
- [ ] New players receive 5 random unique ingredients.
- [ ] Initial Pool ingredients are registered in Pedia.
- [ ] Player Pool has a maximum capacity of 20.
- [ ] Pool ownership and Pedia discovery are independent.
- [ ] Draft uses the new IngredientProvider without changing its mechanics.
- [ ] Exchange uses the new database without changing its mechanics.
- [ ] Cooking and Evaluation remain functional.
- [ ] Player data persists across backend restarts.
- [ ] All existing and new tests pass.

## 15. Recommended Implementation Order

Implement in small, testable steps:

1. Update Ingredient model and JSON validation.
2. Implement IngredientDatabase.
3. Implement Player Pool model and service.
4. Implement Pedia model and service.
5. Implement new-player initialization.
6. Refactor IngredientProvider.
7. Integrate Provider into GameService.
8. Verify Draft and Exchange regression tests.
9. Add Pool and Pedia API routes.
10. Verify persistence and run the full test suite.

Do not implement everything in one large rewrite. Keep each step independently testable and preserve the existing working game flow.