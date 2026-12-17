# Ingredient Image Integration

## Objective

Integrate generated ingredient images into all four game interfaces:

1. Draft
2. Exchange
3. Pool
4. Pedia

Use the `image_path` field from the existing ingredient data. Do not create a separate image mapping system.

## 1. Image Loading

- Read `image_path` directly from Ingredient data.
- Use the existing frontend asset/static-file loading mechanism.
- Do not hardcode individual ingredient image filenames.
- Do not construct image paths from ingredient IDs.
- If `image_path` is missing or the image fails to load, display a consistent fallback placeholder.
- Preserve the existing API response and game logic.

## 2. Draft

- Display the current offered ingredient image prominently.
- Place the image above or beside the ingredient name and description.
- Keep Take / Skip buttons clearly accessible.
- Maintain the existing Draft layout and interaction flow.
- Do not reveal hidden tags or internal source information.

## 3. Exchange

- Display images for all five exchange candidates.
- Each candidate should have its own image.
- Keep ingredient name and description readable.
- Preserve the existing selection and exchange confirmation behavior.
- Clearly distinguish selected and unselected candidates.

## 4. Pool

- Use a responsive CSS card grid.
- Display each ingredient image prominently within its card.
- Show ingredient name and rarity.
- Rare ingredients should retain their special visual treatment:
  - Gold/amber border.
  - Subtle glow.
  - Rare indicator.
- Preserve existing remove ingredient functionality.
- Ensure images do not distort: use object-fit: contain.

## 5. Pedia

- Use the same card grid visual language as Pool.
- Unlocked ingredients:
  - Display their image.
  - Display name and rarity.
  - Show description when appropriate.
- Locked ingredients:
  - Keep the existing dark mystery-card appearance.
  - Display a large '?' instead of an image.
  - Do not reveal ingredient name, description, rarity, ID, or image path.
- Never expose locked ingredient information through hidden DOM elements or tooltips.

## 6. Visual Consistency

- Maintain the existing dark fantasy witch-kitchen theme.
- Use consistent image aspect ratios across all interfaces.
- Use rounded image containers and subtle borders.
- Preserve purple ambient lighting and gold accents.
- Avoid excessive card decorations that compete with ingredient artwork.
- Ensure responsive layouts for desktop and smaller screens.

## 7. Technical Requirements

- Inspect existing frontend components and API response schemas before editing.
- Reuse existing Ingredient types/interfaces.
- Add `image_path` to the frontend Ingredient type if missing.
- Do not modify backend game logic or regenerate images.
- Do not break existing API calls, game state, or navigation.
- Ensure missing images never break component rendering.

## 8. Verification

Test all four interfaces:

- Draft displays the correct offered ingredient image.
- Exchange displays the correct image for each candidate.
- Pool displays images for all owned ingredients.
- Pedia displays images for unlocked ingredients.
- Locked Pedia cards remain hidden behind '?'.
- Rare styling is preserved.
- Missing image paths fall back gracefully.
- Existing gameplay interactions continue working.