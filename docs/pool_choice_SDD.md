# SDD: Simplified Pool Management

## Objective

Simplify ingredient management by reducing Pool capacity to 10 and allowing players to add discovered ingredients directly from Pedia.

## 1. Pool Rules

- Maximum capacity: 10 ingredients.
- Pool represents the player's currently available ingredient inventory.
- Initial Pool continues to receive 5 random ingredients from the existing ingredient library.
- Ingredients in Pool can be used by the existing game flow.
- Duplicate ingredients are not allowed.

## 2. Pedia Integration

Add an ingredient management action to every unlocked Pedia card.

States:
- Not in Pool: show "加入 Pool" button.
- Already in Pool: show "已在 Pool" status.
- Pool full: disable the add action and show a clear capacity message.

Locked Pedia entries must never expose ingredient details or allow adding ingredients.

## 3. Pool Management

- Preserve existing remove functionality.
- Removing an ingredient from Pool must not remove its Pedia discovery record.
- After removing an ingredient, the freed slot can be used immediately.
- Display current capacity, e.g. 7 / 10.
- Update Pool and Pedia UI immediately after successful add/remove operations.

## 4. Backend Logic

Inspect existing Pool and Pedia services and APIs before implementation.

Implement or reuse:
- Add discovered ingredient to Pool.
- Remove ingredient from Pool.
- Get current Pool contents and capacity.
- Get discovered Pedia entries and whether each ingredient is already in Pool.

Validation:
- Reject adding undiscovered ingredients.
- Reject duplicate additions.
- Reject additions when Pool contains 10 ingredients.
- Reject invalid ingredient IDs.
- Removing an ingredient must not remove its discovery record.

The backend must remain the source of truth for Pool membership and capacity.

## 5. Game Integration

- Preserve existing Draft and Exchange behavior.
- Draft must continue using the existing Pool-based ingredient source.
- Pool changes must not reset an active GameSession.
- Do not trigger ingredient generation or LLM calls when adding/removing ingredients.

## 6. UI

- Keep the existing dark fantasy visual theme.
- Pedia unlocked cards display an add-to-Pool action.
- Pool and Pedia should refresh their membership state after successful operations.
- Preserve existing ingredient images, rarity styling, and card grid layout.
- Handle API errors with clear feedback.

## 7. Verification

Test:
- Initial Pool contains 5 ingredients.
- Adding discovered ingredients increases Pool size.
- Pool cannot exceed 10 ingredients.
- Duplicate additions are rejected.
- Undiscovered ingredients cannot be added.
- Removing ingredients frees capacity.
- Removing from Pool does not lock Pedia entries.
- Existing game sessions remain intact after Pool changes.
