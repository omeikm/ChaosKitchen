# SDD — Chaos Kitchen: Player Pool & Pedia UI Integration

## 1. Objective

Implement frontend access to Player Pool and Pedia, allowing players to manage owned ingredients and browse discovered ingredients.

The backend APIs and services are already implemented.

Before coding, inspect the existing frontend project structure, API routes, response schemas, components, and styling conventions. Reuse existing implementations wherever possible.

Do not ask the user to manually provide project structure or API specifications.

## 2. Design Direction

Maintain the existing Chaos Kitchen visual identity:

- Dark Fantasy
- Witch's Culinary Lab
- Black / dark purple / gold color palette
- Existing typography, panel styles, borders, and visual effects

The new pages should feel like part of the existing game, not a separate application.

Use Traditional Chinese for all player-facing text.

## 3. Navigation

Add an accessible entry point to Pool and Pedia from the existing game interface.

Suggested entry:

- 「食材收藏」
- 「食材管理」
- Or an existing navigation pattern that fits the current UI.

The player should be able to:

- Open Player Pool.
- Switch between Player Pool and Pedia.
- Return to the game without losing the current GameSession state.

Do not unnecessarily replace or redesign the existing game navigation.

## 4. Player Pool UI

Display the player's currently owned ingredients.

### Required Information

- Ingredient name.
- Ingredient description.
- Rarity appearance.
- Current Pool capacity, e.g. `5 / 20`.

### Interactions

- Remove an ingredient from Pool.
- Refresh the displayed Pool after a successful removal.
- Provide clear feedback for successful or failed operations.
- Do not allow the player to remove an ingredient through an accidental click. Use a confirmation step if consistent with the existing UI.

Removing an ingredient from Pool must not remove its Pedia entry.

### Empty State

If Pool is empty, show an appropriate empty state and explain that the player currently has no owned ingredients.

## 5. Pedia UI

Display all ingredients discovered by the player.

### Required Information

- Ingredient name.
- Ingredient description.
- Rarity appearance.
- Discovered ingredient count, if supported by the API.

### Interactions

- Browse discovered ingredients.
- Switch back to Pool.
- Return to the game.

Pedia is a permanent discovery record. It must not be filtered by current Pool ownership.

### Empty State

If no ingredients have been discovered, show an appropriate empty state.

## 6. Rare Ingredient Visual Design

Ingredients with `is_rare = true` must have a distinct visual treatment across both Pool and Pedia.

This is an important requirement, not an optional decoration.

### Common Ingredients

- Use the normal ingredient card style.
- Maintain the existing game's dark fantasy aesthetic.

### Rare Ingredients

Give rare ingredients a visually distinct appearance.

Suggested visual treatment:

- Gold or warm amber border.
- Subtle glow or shadow.
- A distinctive rarity badge, such as 「稀有」.
- Optional small star, gem, or magical ornament.
- Slightly richer background treatment than Common cards.

The rare appearance should be recognizable even without reading the badge.

### Visual Constraints

- Do not make every rare card excessively bright.
- Keep ingredient names and descriptions readable.
- Do not let glow effects interfere with text contrast.
- Use the same rarity visual language in both Pool and Pedia.
- Avoid relying on color alone; always include a textual 「稀有」 indicator or equivalent accessible label.

### Important

Rarity must be determined exclusively by the backend `is_rare` field.

Do not infer rarity from:

- Ingredient tags.
- Ingredient names.
- Fantasy appearance.
- Special effects.

Common ingredients must not accidentally receive rare styling.

## 7. Ingredient Card Design

Create or reuse a shared ingredient card component if appropriate.

The component should support:

- Ingredient name.
- Description.
- `is_rare`.
- Optional context-specific actions.

Pool cards may include a remove action.

Pedia cards should focus on browsing and viewing information.

Keep the visual design consistent between both pages.

## 8. API Integration

Inspect the existing backend API definitions and frontend API client before implementation.

Use the actual existing endpoints and response formats.

Requirements:

- Reuse existing API client utilities.
- Do not hardcode guessed endpoint paths.
- Do not create duplicate backend APIs.
- Handle loading states.
- Handle empty states.
- Handle API errors.
- Refresh local data after successful mutations.

Do not modify backend logic unless a genuine frontend integration incompatibility is discovered. If an incompatibility exists, explain it before making backend changes.

## 9. Game State Preservation

Opening and closing Pool or Pedia must not:

- Reset the current GameSession.
- Start a new game.
- Lose the current Draft selection.
- Lose Exchange state.
- Trigger new ingredient generation.
- Trigger unnecessary LLM calls.

Use the existing frontend navigation/state architecture to preserve the current game state.

## 10. Implementation Constraints

1. Inspect the existing frontend structure before implementation.
2. Reuse existing components and styling conventions.
3. Keep the current game interface functional.
4. Do not redesign unrelated screens.
5. Do not change game mechanics.
6. Do not add unnecessary dependencies.
7. Do not introduce runtime ingredient generation.
8. Do not expose internal ingredient IDs, tags, or source metadata to players unless an existing feature requires them.
9. Keep player-facing text in Traditional Chinese.
10. Use backend `is_rare` as the single source of truth for rarity styling.

## 11. Definition of Done

- [ ] Player can access Pool from the game interface.
- [ ] Player can access Pedia from the game interface.
- [ ] Player can switch between Pool and Pedia.
- [ ] Player can return to the game.
- [ ] Current GameSession state is preserved during navigation.
- [ ] Pool displays ingredient name and description.
- [ ] Pool displays current capacity.
- [ ] Pool removal works and refreshes the UI.
- [ ] Removing a Pool ingredient does not remove it from Pedia.
- [ ] Pedia displays all discovered ingredients.
- [ ] Common ingredients use normal styling.
- [ ] Rare ingredients have distinct gold/amber styling and a visible rarity label.
- [ ] Rare styling is consistent across Pool and Pedia.
- [ ] Loading, empty, and error states are handled.
- [ ] Existing game flow remains functional.

## 12. Final Verification

After implementation:

1. Run the frontend build.
2. Verify Pool and Pedia navigation.
3. Verify Pool removal and data refresh.
4. Verify Pedia persistence after Pool removal.
5. Verify at least one Common and one Rare ingredient visually.
6. Verify that navigating away from and back to the game preserves the active GameSession.

At the end, summarize changed files, implemented features, and any remaining issues.