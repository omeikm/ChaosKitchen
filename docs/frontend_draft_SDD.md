# Chaos Kitchen — Frontend Software Design Document

**Scope:** Frontend from game entry to completion of Ingredient Draft  
**Stack:** React + Vite  
**Backend:** FastAPI REST API  
**Language:** JavaScript / JSX  
**Design Theme:** Dark Fantasy — Witch's Cauldron

---

## 1. Project Objective

Build a playable frontend for Chaos Kitchen, a dark fantasy cooking game.

The player takes the role of a witch who receives unusual cooking requests and must gather ingredients to fulfill them.

The frontend must support the complete flow from entering a game to completing the Draft phase.

The backend already implements the game logic. The frontend must consume the existing REST API rather than duplicating game rules.

## 2. Scope

### In Scope

1. Game entry screen
2. Game creation and session initialization
3. Customer request display
4. Draft phase interface
5. Ingredient offer display
6. Take / Skip interactions
7. Selected ingredient collection
8. Draft progress display
9. Transition to Exchange phase
10. Loading, error, and empty states
11. Responsive layout

### Out of Scope

- Exchange interface
- Cooking interface
- Evaluation interface
- User authentication
- Persistent frontend storage
- Ingredient image generation
- Sound effects and animations beyond basic UI transitions
- Backend business logic modifications

Do not implement fake game logic or mock API responses in production code.

## 3. Technology and Project Structure

Use the existing React + Vite project.

Suggested structure:

```text
src/
├── api/
│   └── game.js
├── components/
│   ├── GameHeader.jsx
│   ├── CustomerRequest.jsx
│   ├── IngredientCard.jsx
│   ├── DraftProgress.jsx
│   ├── SelectedIngredients.jsx
│   └── LoadingOverlay.jsx
├── pages/
│   ├── HomePage.jsx
│   └── DraftPage.jsx
├── App.jsx
├── App.css
├── index.css
└── main.jsx
```

Components should be reusable and separated by responsibility.

Keep API requests in `src/api/game.js`. Do not write fetch calls directly inside presentation components.

## 4. Visual Design

### 4.1 Theme

Dark Fantasy Witch Kitchen.

The interface should resemble a mysterious witch's kitchen, with a magical cauldron as its visual centerpiece.

### 4.2 Color Palette

| Purpose | Color |
|---|---|
| Main background | #09070F |
| Secondary background | #191126 |
| Elevated surface | #241832 |
| Primary purple | #7136A5 |
| Magic highlight | #C18AFF |
| Gold accent | #D6A85F |
| Main text | #E9E1F2 |
| Secondary text | #A99CB8 |
| Border | #49345D |
| Error | #E36B83 |

Use purple as the dominant accent color. Gold should be reserved for important highlights.

Avoid a generic dashboard appearance.

### 4.3 Layout

Desktop layout:

- Header at the top, centered game title.
- Left sidebar containing customer request and selected ingredients.
- Main area containing Draft progress and current ingredient.
- Take and Skip buttons below the ingredient card.

Mobile layout:

- Stack the sidebar and main area vertically.
- Keep the current ingredient card prominent.
- Make action buttons easy to tap.

### 4.4 Visual Restrictions

- Do not display ingredient source (`ai` / `collection`).
- Do not display ingredient tags.
- Do not display internal ingredient IDs.
- Do not display internal implementation details.
- Do not display `is_fantasy` unless it becomes an explicit gameplay feature.
- Ingredient name and description must be visible.

Ingredient images are optional and should not block implementation.

## 5. Game Flow

```text
Home
  |
  v
Create Game Session
  |
  v
Display Customer Request
  |
  v
Start Draft
  |
  v
Display Current Ingredient
  |
  +------ Take ------+
  |                  |
  +------ Skip ------+
                     |
                     v
              Update Game State
                     |
          +----------+----------+
          |                     |
      More Drafts          Draft Complete
          |                     |
          v                     v
    Next Ingredient       Exchange Phase
```

The backend determines whether Take or Skip is valid and whether Draft is complete.

The frontend must always render the latest backend response.

## 6. API Integration

Base URL:

```javascript
const API_BASE_URL = "http://localhost:8000";
```

Use the following existing endpoints.

### 6.1 Create Game

`POST /games`

Previously confirmed request schema:

```json
{
  "customer_description": "A spicy red meat dish that gives me incredible strength.",
  "required_ingredient_count": 3
}
```

Important: The desired game design is for AI to generate the customer request and required ingredient count automatically. However, the currently confirmed backend schema still requires these two fields.

Do not silently invent a new backend contract. Check the actual API schema before implementing this part.

If the backend has already been updated to generate the request automatically, call the updated endpoint according to its actual contract.

### 6.2 Get Game

`GET /games/{game_id}`

Retrieves the latest game state.

### 6.3 Start Draft

`POST /games/{game_id}/draft/start`

Starts the Draft phase and returns the current game state.

### 6.4 Take Ingredient

`POST /games/{game_id}/draft/take`

Accepts the current ingredient and advances the game.

### 6.5 Skip Ingredient

`POST /games/{game_id}/draft/skip`

Skips the current ingredient and advances the game.

The backend may reject Skip when the current offer must be taken.

### 6.6 API Error Handling

- HTTP 400: Display the backend error message.
- HTTP 404: Display a game-not-found message.
- HTTP 500: Display a server error message.
- Network failure: Display a connection error.
- Disable action buttons while requests are pending.

Do not update the displayed game state optimistically. Update it only after receiving the API response.

## 7. Game Response Data Structure

The frontend should support the following response structure:

```json
{
  "id": "game_example",
  "customer_request": "A spicy red meat dish that gives me incredible strength.",
  "required_ingredient_count": 3,
  "phase": "draft",
  "selected_ingredients": [],
  "current_offer": {
    "ingredient": {
      "id": "ingredient_example",
      "name": "Crystalized Thunder Grain",
      "description": "Golden, crackling grains that deliver an instant energy boost.",
      "tags": [
        "appearance_golden",
        "effect_energy_boost"
      ],
      "is_fantasy": false
    },
    "source": "collection"
  },
  "draft_remaining": 10,
  "exchange_offers": [],
  "exchange_used": false,
  "dish": null,
  "evaluation": null
}
```

Important field mappings:

- `customer_request` is a string, not an object.
- `current_offer.ingredient` contains the ingredient currently being offered.
- `selected_ingredients` contains ingredients already accepted.
- `draft_remaining` is the remaining offer count.
- `required_ingredient_count` is the target number of selected ingredients.
- `phase` determines the current game phase.

Do not assume `customer_request.description` exists.

## 8. Component Requirements

### 8.1 HomePage

Responsibilities:

- Display Chaos Kitchen branding.
- Provide the entry point to the game.
- Start a new game session.
- Show loading and error states.

The player should not need to manually configure internal game parameters.

The intended design is that the AI generates the customer request and ingredient count.

### 8.2 CustomerRequest

Responsibilities:

- Display the customer's request.
- Display the required ingredient count.
- Use a visually distinct panel.

### 8.3 IngredientCard

Responsibilities:

- Display ingredient name.
- Display ingredient description.
- Provide an atmospheric presentation.

Must NOT display:

- Source
- Tags
- Ingredient ID
- Internal metadata

### 8.4 DraftProgress

Display:

- Selected ingredient count.
- Required ingredient count.
- Remaining offers.

Example:

```text
INGREDIENTS
2 / 3

REMAINING OFFERS
6 / 10
```

Progress should update from the backend response.

### 8.5 SelectedIngredients

Display all selected ingredients.

Each item should show:

- Ingredient name
- Optional short description

Show an appropriate empty state when no ingredients have been selected.

### 8.6 DraftPage

Responsibilities:

- Compose the Draft layout.
- Display customer request and progress.
- Display current ingredient.
- Handle Take and Skip actions.
- Render the transition when Draft is complete.

## 9. State Management

Use React `useState` unless a more complex state structure becomes necessary.

Recommended state:

```javascript
const [game, setGame] = useState(null);
const [loading, setLoading] = useState(false);
const [error, setError] = useState("");
```

The `game` object returned by the backend is the single source of truth.

After every successful action:

```javascript
const updatedGame = await takeOffer(game.id);
setGame(updatedGame);
```

Do not maintain duplicate local copies of selected ingredients, offer counts, or game phase.

## 10. Draft Interaction Rules

### Take

1. Disable both action buttons while loading.
2. Call the Take API.
3. Replace the local game state with the response.
4. Update the current ingredient and progress.

### Skip

1. Disable both action buttons while loading.
2. Call the Skip API.
3. Replace the local game state with the response.
4. Update the current ingredient and progress.

### Forced Take

The backend enforces the forced-Take rule.

If Skip returns HTTP 400, show the error message and preserve the previous game state.

Do not independently calculate whether Skip is allowed.

### Draft Completion

When the backend returns:

```json
{
  "phase": "exchange"
}
```

Display a Draft Complete state.

Do not continue showing Take / Skip controls.

The Exchange functionality itself is outside this SDD's scope.

## 11. Loading and Error States

The interface must handle:

- Creating a game
- Starting Draft
- Taking an ingredient
- Skipping an ingredient
- Network errors
- Invalid actions
- Empty selected ingredient list
- Draft completion

Prevent duplicate requests by disabling action buttons while an API call is pending.

Provide readable error messages rather than exposing raw stack traces.

## 12. Acceptance Criteria

The implementation is considered complete when all the following conditions are met.

### Game Initialization

- [ ] User can start a new game.
- [ ] Backend returns a valid GameResponse.
- [ ] Customer request is displayed correctly.
- [ ] Required ingredient count is displayed correctly.

### Draft

- [ ] User can start Draft.
- [ ] Current ingredient name is displayed.
- [ ] Current ingredient description is displayed.
- [ ] Source and tags are hidden.
- [ ] Selected ingredients are displayed.
- [ ] Selected ingredient count is correct.
- [ ] Remaining offer count is correct.
- [ ] Take works correctly.
- [ ] Skip works correctly.
- [ ] Forced-Take error is handled correctly.
- [ ] Buttons cannot be spammed during requests.
- [ ] Draft completion is detected from the backend response.
- [ ] UI transitions to the Draft Complete state.

### Visual Quality

- [ ] Dark fantasy theme is consistent.
- [ ] Black and purple are the dominant colors.
- [ ] Gold is used as a secondary accent.
- [ ] Layout works on desktop.
- [ ] Layout works on mobile.
- [ ] No default Vite starter UI remains.

## 13. Implementation Instructions

1. Inspect the existing frontend and backend API contract before making changes.
2. Preserve the existing backend implementation.
3. Reuse the existing API helper where possible.
4. Refactor the frontend into reusable components.
5. Implement the complete Home-to-Draft flow.
6. Test all Draft interactions against the actual backend.
7. Do not implement Exchange, Cooking, or Evaluation.
8. Do not add unnecessary dependencies.
9. Do not use mock data as a substitute for working API integration.
10. Prioritize a complete, stable, playable Draft experience over elaborate visual effects.

**Final Deliverable:** A working React frontend that allows a player to enter Chaos Kitchen, receive a customer request, start a Draft, select or skip ingredients, monitor progress, and reach the Exchange phase.